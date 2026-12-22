"""Compare lib/PMW3610_pod.kicad_mod with the datasheet Fig. 5 values and cad/cad-measurements.json.
Footprint Y = -CAD Y. Prints a markdown table; exits 1 if any diff > 0.05 mm.
Run: python3 -I cad/verify_footprint.py
"""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
fp = (root / "lib/PMW3610_pod.kicad_mod").read_text()
cad = json.loads((root / "cad/cad-measurements.json").read_text())
TOL = 0.05

pads = {int(n): (float(x), float(y), float(d)) for n, x, y, d in re.findall(
    r'\(pad "(\d+)" thru_hole \w+\s+\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s+\(size [\d. ]+\)\s+\(drill ([\d.]+)\)', fp)}
m = re.search(r'\(fp_rect\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)[\s\S]*?\(layer "Edge.Cuts"\)', fp)
slot = [float(v) for v in m.groups()]  # x0 y0 x1 y1

# Datasheet Fig. 5 in pin-1 frame (pin1 = 0,0; x right, y down toward row 2), origin shift to footprint frame
P1 = (6.168, -5.35)
ds_pad = {}
for i in range(8):
    ds_pad[1 + i] = (P1[0] - 1.78 * i, P1[1])
    ds_pad[16 - i] = (P1[0] - 0.89 - 1.78 * i, P1[1] + 10.70)
ds_slot = [P1[0] - 14.18, P1[1] + 1.05, P1[0] + 2.78, P1[1] + 9.65]

rows, worst = [], 0.0
def add(name, ds, cadv, fpv):
    global worst
    d = max(abs(fpv - cadv), abs(fpv - ds) if ds is not None else 0)
    worst = max(worst, d)
    rows.append(f"| {name} | {'' if ds is None else f'{ds:.3f}'} | {cadv:.3f} | {fpv:.3f} | {d:.3f} |")

xs, ys = slot[0], slot[1]
cs = cad["slots"][0]  # xmin xmax ymin ymax (CAD Y up)
add("slot x min", ds_slot[0], cs[0], slot[0])
add("slot x max", ds_slot[2], cs[1], slot[2])
add("slot y min (KiCad)", ds_slot[1], -cs[3], slot[1])
add("slot y max (KiCad)", ds_slot[3], -cs[2], slot[3])
add("slot width", 16.96, cs[1] - cs[0], slot[2] - slot[0])
add("slot height", 8.60, cs[3] - cs[2], slot[3] - slot[1])
holes = cad["holes_xy_diam"]
for n in range(1, 17):
    px, py, dr = pads[n]
    # nearest CAD hole
    hx, hy, hd = min(holes, key=lambda h: (h[0] - px) ** 2 + (-h[1] - py) ** 2)
    add(f"pad {n} x", ds_pad[n][0], hx, px)
    add(f"pad {n} y (KiCad)", ds_pad[n][1], -hy, py)
print("| item | datasheet Fig. 5 (mm) | CAD (mm) | footprint (mm) | max diff |")
print("|---|---|---|---|---|")
print("\n".join(rows))
print(f"\nPads found: {len(pads)}; worst diff {worst:.3f} mm (limit {TOL})")
print(f"Pad drills: {sorted(set(p[2] for p in pads.values()))} (datasheet hole 0.70; SideraKB 0.75 kept for hand-soldering)")
sys.exit(0 if worst <= TOL and len(pads) == 16 else 1)
