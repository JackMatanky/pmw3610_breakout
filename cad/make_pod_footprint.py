"""Build lib/PMW3610_pod.kicad_mod from the SideraKB footprint.

Pads, silk, fab, courtyard come from lib/pmw3610/SideraKB_PMW3610DM-SUDU.kicad_mod.
The Edge.Cuts rectangle is replaced by the PMW3610 datasheet Fig. 5 slot
(pin-1 frame x -14.18..+2.78, y 1.05..9.65 below the pin-1 row), and the
LM18-LSI lens outline is added on Dwgs.User. Footprint origin = SideraKB origin:
pin 1 at (6.168, -5.35), KiCad Y down. Run: python3 -I cad/make_pod_footprint.py
"""
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = (root / "lib/pmw3610/SideraKB_PMW3610DM-SUDU.kicad_mod").read_text()

PIN1_X, PIN1_Y = 6.168, -5.35
slot = (PIN1_X - 14.18, PIN1_X + 2.78, PIN1_Y + 1.05, PIN1_Y + 9.65)  # x0,x1,y0,y1
lens = (-4.622, 8.278, -4.125, 4.125)  # from cad/cad-measurements.json (CAD Y symmetric)

def rect(r, layer, w):
    return (f'\t(fp_rect\n\t\t(start {r[0]:.3f} {r[2]:.3f})\n\t\t(end {r[1]:.3f} {r[3]:.3f})\n'
            f'\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "{layer}")\n\t)\n')

pat = re.compile(r'\t\(fp_rect\n\t\t\(start [^\n]*\)\n\t\t\(end [^\n]*\)\n\t\t\(stroke[\s\S]*?\)\n\t\t\(fill no\)\n\t\t\(layer "Edge.Cuts"\)\n\t\t\(uuid "[^"]*"\)\n\t\)\n')
assert len(pat.findall(src)) == 1, "Edge.Cuts rect not found"
out = pat.sub(rect(slot, "Edge.Cuts", 0.1) + rect(lens, "Dwgs.User", 0.1), src)
out = out.replace('(footprint "PMW3610DM-SUDU 16Pin"', '(footprint "PMW3610_pod"')
out = out.replace('(descr "PMW3610DM-SUDU special 16pin molded lead-frame DIP")',
                  '(descr "PMW3610DM-SUDU 16 pin THT with datasheet Fig. 5 through slot (16.96 x 8.6) on Edge.Cuts; lens outline on Dwgs.User. SideraKB pads, CERN-OHL-P-2.0")')
# Task-7: courtyard +/-6.2 mm in Y (pad ring edge at 5.975); the SideraKB +/-6.5 mm overlaps the capacitor rows (docs/placement-study.md)
out, n = re.subn(r'(\(fp_rect\n\t\t\(start )-9 6\.5(\)\n\t\t\(end )9\.25 -6\.5(\)[\s\S]*?\(layer "F\.CrtYd"\))', r'\g<1>-9 6.2\g<2>9.25 -6.2\g<3>', out)
assert n == 1, "courtyard rect not found"
(root / "lib/PMW3610_pod.kicad_mod").write_text(out)
print("slot", slot)
