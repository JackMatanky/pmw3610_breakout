"""Net area of a board: the area inside the outer Edge.Cuts loop minus every closed Edge.Cuts loop inside it (the sensor slot).

Reads gr_line, gr_arc, gr_rect, gr_circle (board level) and fp_line, fp_arc, fp_rect, fp_circle (inside footprints, moved by the
footprint position and rotation) on the Edge.Cuts layer. Non-plated mounting holes are pads, not Edge.Cuts, and are not subtracted.

Usage: python3 -I cad/net_area.py BOARD.kicad_pcb [--json]
Prints the net area, the outline area, the slot area and the box area in mm2. Exit code 1 if no closed outline is found.
"""

import json
import math
import re
import sys

STEPS = 720  # chords per full circle when flattening arcs


def tok(block, key):
    m = re.search(r"\(%s ([-\d.e]+) ([-\d.e]+)\)" % key, block)
    return (float(m.group(1)), float(m.group(2))) if m else None


def block_at(text, start):
    depth, i = 0, start
    while True:
        c = text[i]
        depth += c == "("
        depth -= c == ")"
        if depth == 0:
            return text[start : i + 1]
        i += 1


def items(text):
    """Yield (kind, block, footprint transform) for every Edge.Cuts graphic."""
    for m in re.finditer(
        r"\n\t\((gr_line|gr_arc|gr_rect|gr_circle|footprint)\b", text
    ):
        top = block_at(text, text.index("(", m.start()))
        if m.group(1) != "footprint":
            if '(layer "Edge.Cuts")' in top:
                yield m.group(1), top, None
            continue
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", top)
        if at is None:
            continue
        xf = (float(at.group(1)), float(at.group(2)), float(at.group(3) or 0))
        for g in re.finditer(
            r"\n\t\t\((fp_line|fp_arc|fp_rect|fp_circle)\b", top
        ):
            blk = block_at(top, top.index("(", g.start()))
            if '(layer "Edge.Cuts")' in blk:
                yield g.group(1), blk, xf


def move(p, xf):
    if xf is None:
        return p
    x0, y0, rot = xf
    r = math.radians(
        rot
    )  # KiCad angles are counter-clockwise on screen, Y down
    c, s = math.cos(r), math.sin(r)
    return (x0 + p[0] * c + p[1] * s, y0 - p[0] * s + p[1] * c)


def arc_points(start, mid, end):
    ax, ay = start
    bx, by = mid
    cx, cy = end
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = (
        (ax**2 + ay**2) * (by - cy)
        + (bx**2 + by**2) * (cy - ay)
        + (cx**2 + cy**2) * (ay - by)
    ) / d
    uy = (
        (ax**2 + ay**2) * (cx - bx)
        + (bx**2 + by**2) * (ax - cx)
        + (cx**2 + cy**2) * (bx - ax)
    ) / d
    r = math.hypot(ax - ux, ay - uy)
    a0, am, a1 = (math.atan2(p[1] - uy, p[0] - ux) for p in (start, mid, end))
    two_pi = 2 * math.pi

    def ccw(a, b):
        return (b - a) % two_pi

    sweep = ccw(a0, a1) if ccw(a0, am) < ccw(a0, a1) else -ccw(a1, a0)
    n = max(2, int(abs(sweep) / two_pi * STEPS))
    return [
        (
            ux + r * math.cos(a0 + sweep * i / n),
            uy + r * math.sin(a0 + sweep * i / n),
        )
        for i in range(n + 1)
    ]


def segments(text):
    """Return a list of polylines (lists of points) and closed loops (circles)."""
    lines, loops = [], []
    for kind, b, xf in items(text):
        if kind.endswith("line"):
            lines.append([move(tok(b, "start"), xf), move(tok(b, "end"), xf)])
        elif kind.endswith("arc"):
            pts = arc_points(tok(b, "start"), tok(b, "mid"), tok(b, "end"))
            lines.append([move(p, xf) for p in pts])
        elif kind.endswith("rect"):
            (x0, y0), (x1, y1) = tok(b, "start"), tok(b, "end")
            loops.append(
                [move(p, xf) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            )
        elif kind.endswith("circle"):
            (cx, cy), (ex, ey) = tok(b, "center"), tok(b, "end")
            r = math.hypot(ex - cx, ey - cy)
            loops.append(
                [
                    move((cx + r * math.cos(t), cy + r * math.sin(t)), xf)
                    for t in (2 * math.pi * i / STEPS for i in range(STEPS))
                ]
            )
    return lines, loops


def chain(lines, tol=1e-3):
    """Join polylines end to end into closed loops."""
    left = [list(p) for p in lines]
    out = []
    while left:
        cur = left.pop()
        grew = True
        while grew and math.dist(cur[0], cur[-1]) > tol:
            grew = False
            for i, p in enumerate(left):
                for q in (p, p[::-1]):
                    if math.dist(cur[-1], q[0]) <= tol:
                        cur += q[1:]
                        left.pop(i)
                        grew = True
                        break
                if grew:
                    break
        if math.dist(cur[0], cur[-1]) > tol:
            raise SystemExit("open Edge.Cuts loop near %s" % (cur[0],))
        out.append(cur[:-1])
    return out


def area(poly):
    return (
        abs(
            sum(
                poly[i][0] * poly[(i + 1) % len(poly)][1]
                - poly[(i + 1) % len(poly)][0] * poly[i][1]
                for i in range(len(poly))
            )
        )
        / 2
    )


def inside(pt, poly):
    x, y = pt
    hit = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def net_area(path):
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as err:
        raise SystemExit(f"cannot read {path}: {err}")
    lines, loops = segments(text)
    loops += chain(lines)
    if not loops:
        raise SystemExit("no closed Edge.Cuts outline in " + path)
    loops.sort(key=area, reverse=True)
    outline, rest = loops[0], loops[1:]
    holes = [h for h in rest if inside(h[0], outline)]
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    return {
        "outline_mm2": round(area(outline), 3),
        "slot_and_cutout_mm2": round(sum(area(h) for h in holes), 3),
        "net_mm2": round(area(outline) - sum(area(h) for h in holes), 1),
        "box_mm2": round((max(xs) - min(xs)) * (max(ys) - min(ys)), 1),
        "box_size_mm": [
            round(max(xs) - min(xs), 3),
            round(max(ys) - min(ys), 3),
        ],
        "cutouts": len(holes),
    }


if __name__ == "__main__":
    r = net_area(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(r))
    else:
        print(
            f"net area {r['net_mm2']} mm2 (outline {r['outline_mm2']} - cutouts {r['slot_and_cutout_mm2']}, "
            f"{r['cutouts']} cutout(s); box {r['box_size_mm'][0]} x {r['box_size_mm'][1]} = {r['box_mm2']} mm2)"
        )
