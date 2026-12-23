"""Task-16: replace the 16 outer Edge.Cuts lines of pod.kicad_pcb with a cleaned polygon (no jogs under 0.25 mm).

Usage: python3 -I cad/clean_outline.py <in.kicad_pcb> <out.kicad_pcb> <variant>
Variants are KiCad-frame polygons (x right, y down, mm). The slot (gr_rect/gr_poly) is not touched.
"""
import re
import sys
import uuid

VARIANTS = {
    # shrink: top edge at -11.825 and left edge at -9.025 above the bottom-left lobe
    "shrink": [(-9.025, -11.825), (1.275, -11.825), (1.275, -6.925), (9.925, -6.925), (9.925, 5.875), (8.325, 5.875),
               (8.325, 11.525), (-9.425, 11.525), (-9.425, 5.875), (-9.025, 5.875)],
    # expand only: one top edge at -11.925, one left edge at -9.175 above the lobe
    "expand": [(-9.175, -11.925), (1.275, -11.925), (1.275, -6.925), (9.925, -6.925), (9.925, 5.875), (8.325, 5.875),
               (8.325, 11.525), (-9.425, 11.525), (-9.425, 5.875), (-9.175, 5.875)],
    # expand to one straight left edge
    "straight": [(-9.425, -11.925), (1.275, -11.925), (1.275, -6.925), (9.925, -6.925), (9.925, 5.875), (8.325, 5.875),
                 (8.325, 11.525), (-9.425, 11.525)],
}


def line(a, b):
    return (f'\t(gr_line\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type default)\n\t\t)\n'
            f'\t\t(layer "Edge.Cuts")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')


src, dst, variant = sys.argv[1:4]
s = open(src).read()
pat = re.compile(r'\t\(gr_line\n\t\t\(start [-\d.]+ [-\d.]+\)\n\t\t\(end [-\d.]+ [-\d.]+\)\n\t\t\(stroke\n\t\t\t\(width [\d.]+\)\n\t\t\t\(type default\)\n\t\t\)\n\t\t\(layer "Edge.Cuts"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')
found = pat.findall(s)
assert len(found) == 16, len(found)
first = pat.search(s).start()
s = pat.sub("", s)
pts = VARIANTS[variant]
new = "".join(line(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))
s = s[:first] + new + s[first:]
open(dst, "w").write(s)
