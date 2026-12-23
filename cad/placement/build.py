"""Placement study runner: python3 -E -s build.py [candidate ...]

Builds each candidate PCB from cands.py, routes it with the grid router, writes
<name>/<name>.kicad_pcb, runs DRC, measures the Edge.Cuts area and writes results.json.
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from pcbgen import Board, Part, outline_polygon, pcb_text, WIDTH, DEFAULT_WIDTH
import cands

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SLOT = (-8.012, -4.30, 8.948, 4.30)
MAX_ATTEMPTS = 8
ORDER = ["CP", "CN", "VCP", "nCS", "SDIO", "SCLK", "MOTION", "nRESET", "VCSEL_N", "+1V8", "VIN", "VCSEL", "Net-JP2B"]
TIGHT_COURT = (-9.0, -6.2, 9.25, 6.2)  # study override of the U1 courtyard (original +-6.5)

NETNAME = {"Net-(U1-+VCSEL)": "VCSEL", "Net-(U1--VCSEL)": "VCSEL_N", "Net-(U1-VCP)": "VCP",
           "Net-(U1-CP)": "CP", "Net-(U1-CN)": "CN", "Net-(JP2-B)": "Net-JP2B", "Net-(U2-NC)": "Net-U2NC"}


def read_netlist():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "n.net"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(out), str(ROOT / "pod.kicad_sch")],
                       check=True, capture_output=True)
        t = out.read_text()
    i = t.index("(nets")
    pins = {}
    for m in re.finditer(r'\(net\s+\(code "\d+"\)\s+\(name "([^"]*)"\)(.*?)\n\t\t\)', t[i:], re.S):
        name = NETNAME.get(m.group(1), m.group(1))
        if name.startswith("unconnected-"):
            continue
        for r, p in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', m.group(2)):
            pins[(r, p)] = name
    return pins


def apply_features(pins, feat):
    """feat: set of kept optional features: 'header','jp1','jp2','tp','c10'. Others are removed/merged."""
    out = {}
    for (r, p), n in pins.items():
        if r == "J1" and "header" not in feat:
            continue
        if r == "JP1" and "jp1" not in feat:
            continue
        if r == "JP2" and "jp2" not in feat:
            continue
        if r.startswith("TP") and "tp" not in feat:
            continue
        if r == "C10" and "c10" not in feat:
            continue
        if r.startswith("H"):
            continue
        out[(r, p)] = n
    ren = {}
    if "jp1" not in feat:
        ren["VDDIO"] = "VIN"
    if "jp2" not in feat:
        ren["Net-JP2B"] = "nRESET"
    return {k: ren.get(v, v) for k, v in out.items()}


def area_from_file(path):
    """Measure the Edge.Cuts area (mm2) from the written file: outer gr_line loop minus footprint Edge.Cuts rects."""
    t = Path(path).read_text()
    segs = []
    for m in re.finditer(r'\(gr_line\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)[\s\S]*?\(layer "Edge.Cuts"\)', t):
        a = tuple(map(float, m.groups()))
        segs.append(((a[0], a[1]), (a[2], a[3])))
    pts = [s[0] for s in segs]
    outer = 0.5 * sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts)))
    outer = abs(outer)
    slots = 0.0
    for fm in re.finditer(r'\(footprint "pod:PMW3610_pod"[\s\S]*?\(at ([-\d.]+) ([-\d.]+)\)', t):
        pass
    for m in re.finditer(r'\(fp_rect\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(layer)[\s\S])*?\(layer "Edge.Cuts"\)', t):
        x0, y0, x1, y1 = map(float, m.groups())
        slots += abs((x1 - x0) * (y1 - y0))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return outer, slots, outer - slots, (max(xs) - min(xs), max(ys) - min(ys))


def run_drc(pcb):
    rpt = Path(pcb).with_suffix(".drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--refill-zones", "--severity-all", "--format", "json", "-o", str(rpt), str(pcb)],
                   capture_output=True)
    d = json.loads(rpt.read_text())
    cnt = {}
    for v in d.get("violations", []):
        cnt[(v["type"], v["severity"])] = cnt.get((v["type"], v["severity"]), 0) + 1
    unconnected = len(d.get("unconnected_items", []))
    return cnt, unconnected, d


def write_pro(dirpath, name):
    pro = {"meta": {"filename": f"{name}.kicad_pro", "version": 3},
           "board": {"design_settings": {"rules": {"min_clearance": 0.15, "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.25,
                                                   "min_hole_to_hole": 0.25, "min_through_hole_diameter": 0.3, "min_track_width": 0.15,
                                                   "min_via_annular_width": 0.1, "min_via_diameter": 0.5, "min_connection_width": 0.2},
                                         "rule_severities": {"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore",
                                                             "text_height": "ignore", "text_thickness": "ignore", "lib_footprint_issues": "ignore",
                                                             "lib_footprint_mismatch": "ignore", "footprint_type_mismatch": "ignore",
                                                             "solder_mask_bridge": "warning"}}},
           "net_settings": {"classes": [{"name": "Default", "clearance": 0.15, "track_width": 0.2, "via_diameter": 0.6, "via_drill": 0.3}],
                            "meta": {"version": 3}}}
    (dirpath / f"{name}.kicad_pro").write_text(json.dumps(pro, indent=2))


def keepout_rect(part):
    """Cable tail keep-out of a Hirose part: width 5.1 (G 4.5 + 0.3 each side), 2.5 mm out from the housing front (local y -2.0)."""
    from pcbgen import rot_pt
    pts = [rot_pt(a, b, part.rot) for a in (-2.55, 2.55) for b in (-2.0, -4.5)]
    xs = [part.x + p[0] for p in pts]
    ys = [part.y + p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def inter(a, b, m=0.0):
    return a[0] < b[2] - m and a[2] > b[0] + m and a[1] < b[3] - m and a[3] > b[1] + m


def build(name, feat=frozenset(), outdir=None, route=True, m=cands.M, rects=None):
    cand = cands.CANDS[name]
    spec = cand(feat, m)
    if rects is not None:
        spec['rects'] = rects
    parts = [Part(r, k, x, y, rot, v, TIGHT_COURT if k == "PMW" else None) for (r, k, x, y, rot, v) in spec["parts"]]
    pins = apply_features(read_netlist(), feat | {"x"})
    present = {p.ref for p in parts}
    pins = {k: v for k, v in pins.items() if k[0] in present}
    # connector tail keep-out and courtyard overlaps
    ko = [keepout_rect(p) for p in parts if p.key == "HIROSE"]
    issues = []
    for p in parts:
        for q in parts:
            if p.ref < q.ref and inter(p.court(), q.court(), 1e-6):
                issues.append(f"courtyard overlap {p.ref}/{q.ref}")
        for k in ko:
            if p.key != "HIROSE" and inter(p.court(), k):
                issues.append(f"{p.ref} inside cable keep-out")
    nets = {}
    for (r, p), n in pins.items():
        nets.setdefault(n, []).append((r, p))
    base = list(ORDER)
    order = [n for n in base if n in nets] + [n for n in nets if n not in base and n != "GND"]
    gp = [k for k, v in pins.items() if v == "GND"]
    padxy = {(p.ref, q["num"]): (q["wx"], q["wy"]) for p in parts for q in p.pads}
    best = None
    for attempt in range(MAX_ATTEMPTS if route else 1):
        board = Board(parts, spec["rects"], SLOT, pins)
        fails, routed, failed_nets = 0, {}, []
        if route:
            top = spec.get("bridge") or min([k for k in gp if k != ("U1", "11") and not (k[0] == "J2" and k[1] == "1")], key=lambda k: padxy[k][1])
            board.bcu_cost = 0.5
            board.route_net("GND", [top, ("U1", "11")], 0.3, force_tracks=True)
            board.bcu_cost = 1.6
            for n in order + ["GND"]:
                if n not in nets or (len(nets[n]) < 2 and n != "GND"):
                    continue
                f = board.route_net(n, nets[n], WIDTH.get(n, DEFAULT_WIDTH))
                routed[n] = (len(nets[n]) - 1 - f, len(nets[n]) - 1)
                fails += f
                if f and n != "GND":
                    failed_nets.append(n)
        print(f'  attempt {attempt}: fails={fails} failures={board.failures}')
        if best is None or fails < best[0]:
            best = (fails, board, routed, attempt)
        if fails == 0:
            break
        # promote failed nets and retry
        order = failed_nets + [n for n in order if n not in failed_nets]
    fails, board, routed, attempt = best
    outline = outline_polygon(board)
    d = Path(outdir or HERE / name)
    d.mkdir(parents=True, exist_ok=True)
    write_pro(d, name)
    pcb = d / f"{name}.kicad_pcb"
    pcb.write_text(pcb_text(board, pins, outline, ko))
    area = area_from_file(pcb)
    cnt, unc, _ = run_drc(pcb)
    res = dict(name=name, margin=m, rects=[list(map(lambda v: round(v, 3), r)) for r in spec['rects']], features=sorted(feat), parts=len(parts), area_mm2=round(area[2], 2), outline_mm2=round(area[0], 2), slot_mm2=round(area[1], 2),
               bbox=[round(v, 2) for v in area[3]], route_fail=fails, attempts=attempt + 1, routed=routed, tracks=len(board.tracks), vias=len(board.vias),
               drc={f"{k[0]}:{k[1]}": v for k, v in cnt.items()}, unconnected=unc, issues=issues,
               drc_errors=sum(v for k, v in cnt.items() if k[1] == "error"))
    (d / "result.json").write_text(json.dumps(res, indent=1))
    return res


def valid(r):
    return r["route_fail"] == 0 and r["drc_errors"] == 0 and r["unconnected"] == 0 and not r["issues"]


def best(name, feat=frozenset(), margins=(0.15, 0.3, 0.5, 0.8, 1.2), outdir=None):
    """Smallest band margin that gives a fully routed, DRC-clean board; returns (result, all results)."""
    allr = []
    for m in margins:
        r = build(name, feat, outdir=outdir, m=m)
        allr.append(r)
        print(f"  {name} margin {m}: area {r['area_mm2']} fail {r['route_fail']} drc_err {r['drc_errors']} unconn {r['unconnected']} issues {r['issues']}")
        if valid(r):
            return r, allr
    return None, allr


if __name__ == "__main__":
    names = sys.argv[1:] or list(cands.CANDS)
    for n in names:
        r, allr = best(n)
        print(n, "->", None if r is None else (r["margin"], r["area_mm2"], r["bbox"]))
