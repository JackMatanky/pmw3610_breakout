"""Read back the Gerber and drill files in a fab folder: layers, outline and slot size, drill counts.

Usage: python3 -I cad/gerber_check.py <gerber dir>
Edge.Cuts arcs are bounded by their end points, including arcs of any angle (axis extremes inside the sweep).
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path


def arc_extent(s, e, c, cw):
    """Bounding box of an arc from s to e around c, including axis extremes inside the sweep."""
    r = math.hypot(s[0] - c[0], s[1] - c[1])
    a0, a1 = (math.atan2(q[1] - c[1], q[0] - c[0]) for q in (s, e))
    sweep = (a0 - a1) % (2 * math.pi) if cw else (a1 - a0) % (2 * math.pi)
    if sweep < 1e-9:
        sweep = 2 * math.pi  # start == end: full circle
    pts = [s, e]
    for k in range(4):
        ang = k * math.pi / 2
        d = (a0 - ang) % (2 * math.pi) if cw else (ang - a0) % (2 * math.pi)
        if d <= sweep:
            pts.append((c[0] + r * math.cos(ang), c[1] + r * math.sin(ang)))
    return pts


def loops(path):
    """Group the Edge.Cuts draws into closed loops; return (width, height) per loop, largest first."""
    segs, pos, cw = [], None, False
    for line in path.read_text().splitlines():
        if line.startswith("G02"):
            cw = True
        elif line.startswith("G03"):
            cw = False
        m = re.match(r"X(-?\d+)Y(-?\d+)(?:I(-?\d+)J(-?\d+))?D0([12])\*", line)
        if not m:
            continue
        p = (int(m[1]) / 1e6, int(m[2]) / 1e6)
        if m[5] == "2":
            pos = p
        elif pos is not None:
            if m[3] is None:
                pts = [pos, p]
            else:
                pts = arc_extent(pos, p, (pos[0] + int(m[3]) / 1e6, pos[1] + int(m[4]) / 1e6), cw)
            segs.append((round(pos[0], 3), round(pos[1], 3), round(p[0], 3), round(p[1], 3), pts))
            pos = p
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for x0, y0, x1, y1, _ in segs:
        parent[find((x0, y0))] = find((x1, y1))
    groups = {}
    for x0, y0, x1, y1, pts in segs:
        groups.setdefault(find((x0, y0)), []).extend(pts)
    out = []
    for pts in groups.values():
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        out.append((max(xs) - min(xs), max(ys) - min(ys)))
    return sorted(out, reverse=True)


def drills(path):
    """Return ({diameter: plated/round hit count}, {diameter: G85 slot count}). Fails on unknown tools or non-metric units."""
    text = path.read_text()
    if "METRIC" not in text:
        sys.exit(f"FAIL {path.name}: drill file is not METRIC")
    tools, cur, hits, slots = {}, None, Counter(), Counter()
    for line in text.splitlines():
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[m[1]] = float(m[2])
        elif re.fullmatch(r"T\d+", line):
            cur = line[1:]
            if cur not in tools and cur != "0":
                sys.exit(f"FAIL {path.name}: tool T{cur} is not defined")
        elif cur and "G85" in line:
            slots[tools[cur]] += 1
        elif cur and re.match(r"X-?[\d.]+Y-?[\d.]+", line):
            hits[tools[cur]] += 1
    return dict(hits), dict(slots)


# Expected read-back per file prefix (docs/assembly.md): (outline w, h, plated 0.3 mm vias)
EXPECT = {
    "pmw3610_breakout": (18.75, 20.78, 9),
    "reduced": (20.55, 19.53, 12),
    "ref-values": (21.20, 19.53, 20),
}


def main(d):
    d = Path(d)
    bad = []
    cu = sorted(p.name for p in d.glob("*_Cu.*"))
    print("copper layers:", len(cu), cu)
    if len(cu) != 2:
        bad.append("copper layers != 2")
    edge = next(d.glob("*Edge_Cuts.gm1"))
    prefix = edge.name.rsplit("-Edge_Cuts", 1)[0]
    ls = loops(edge)
    for i, (w, h) in enumerate(ls):
        print(f"edge loop {i} ({'outline' if i == 0 else 'cutout'}): {w:.2f} x {h:.2f} mm")
    if len(ls) != 2:
        bad.append(f"expected 2 edge loops, got {len(ls)}")
    elif min(ls[1]) < 1.0:
        bad.append("slot narrower than 1.0 mm")
    exp = EXPECT.get(prefix)
    if exp and len(ls) >= 1 and (abs(ls[0][0] - exp[0]) > 0.01 or abs(ls[0][1] - exp[1]) > 0.01):
        bad.append(f"outline {ls[0][0]:.2f} x {ls[0][1]:.2f} != {exp[0]} x {exp[1]}")
    if len(ls) == 2 and (abs(ls[1][0] - 16.96) > 0.01 or abs(ls[1][1] - 8.60) > 0.01):
        bad.append("slot is not 16.96 x 8.60")
    res = {}
    for name in ("PTH", "NPTH"):
        f = next(d.glob(f"*-{name}.drl"))
        res[name] = drills(f)
        print(f"{name} drills (mm: count):", res[name][0], "slots:", res[name][1])
    if any(t < 0.15 for t in res["PTH"][0]) or any(t < 0.15 for t in res["PTH"][1]):
        bad.append("drill below 0.15 mm")
    if any(t < 0.5 for t in res["NPTH"][0]):
        bad.append("non-plated hole below 0.50 mm")
    if res["NPTH"][0].get(2.2) != 2:
        bad.append("expected 2 x 2.2 mm non-plated holes")
    if res["PTH"][0].get(0.7) != 16:
        bad.append("expected 16 x 0.70 mm plated holes")
    if exp and res["PTH"][0].get(0.3) != exp[2]:
        bad.append(f"expected {exp[2]} x 0.30 mm vias, got {res['PTH'][0].get(0.3)}")
    if bad:
        sys.exit("FAIL: " + "; ".join(bad))
    print("OK")


if __name__ == "__main__":
    main(sys.argv[1])
