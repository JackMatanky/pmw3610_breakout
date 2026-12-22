"""Measure the Task-4.1 CAD numbers from the exported STEP files (SideraKB frame, CAD Y up).

Usage: uv run --offline --no-project --python 3.12 --with cadquery==2.8.0 python -I cad/measure_cad.py cad/cq_out
Prints JSON. Footprint Y (KiCad) = -CAD Y.
"""
import json
import sys
from pathlib import Path

import cadquery as cq

d = Path(sys.argv[1])
out = {}

# Reference PCB: slice mid-thickness, read inner wires (slot + 16 holes).
pcb = cq.importers.importStep(str(d / "PMW3610-PCB-reference.step"))
bb = pcb.val().BoundingBox()
out["pcb_bbox"] = [bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax]
slab = pcb.intersect(cq.Workplane().box(60, 60, 0.2, centered=(True, True, False)).translate((0, 0, -0.9)))
top = slab.faces(">Z").vals()
holes, slots = [], []
for f in top:
    for w in f.innerWires():
        b = w.BoundingBox()
        if b.xlen < 1.0 and b.ylen < 1.0:
            holes.append(((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.xlen))
        else:
            slots.append([b.xmin, b.xmax, b.ymin, b.ymax])
out["holes_xy_diam"] = sorted(holes)
out["slots"] = slots

lens = cq.importers.importStep(str(d / "LM18-LSI.step")).val().BoundingBox()
out["lens_bbox"] = [lens.xmin, lens.xmax, lens.ymin, lens.ymax, lens.zmin, lens.zmax]
sens = cq.importers.importStep(str(d / "PMW3610DM-SUDU.step")).val().BoundingBox()
out["sensor_bbox"] = [sens.xmin, sens.xmax, sens.ymin, sens.ymax, sens.zmin, sens.zmax]
print(json.dumps(out, indent=1))
