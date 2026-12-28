"""Place layout B or C on a copy of the reduced variant board. Run with the KiCad 10 Python:
  place_bc.py B|C place | dsn | ses
Layout B: closed frame, end cap on the right holds the connector (cable leaves to the right).
Layout C: U board, slot open on the right, spine on the left holds the connector (cable leaves to the left).
All coordinates are millimetres relative to U1, y down. Tune with environment variables, see POS below.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fillet  # same versions/ directory
import pcbnew  # type: ignore  # ships with KiCad, not on this Python path

L = sys.argv[1].upper()
step = sys.argv[2]
name = L.lower()
PCB = f"{name}.kicad_pcb"
mm = pcbnew.FromMM
CFG = {
    "B": {
        "outline": [
            (-8.81, -6.2),
            (16.2, -6.2),
            (16.2, 6.6),
            (7.45, 6.6),
            (7.45, 8.5),
            (-8.81, 8.5),
            (-12.2, 8.5),
            (-12.2, 5.1),
            (-8.81, 5.1),
        ],
        "parts": {
            "J2": ("F", 13.9, -2.7, 90),
            "U2": ("B", 11.6, -3.4, 0),
            "C3": ("F", 9.9, 2.2, 90),
            "C8": ("F", 11.5, 2.2, 90),
            "R1": ("F", 13.1, 2.2, 90),
            "D1": ("B", 12.5, 0.0, 90),
            "H1": ("F", 14.6, 4.9, 0),
            "H2": ("F", -10.4, 6.8, 0),
        },
    },
    "C": {
        "outline": [
            (-15.0, -6.2),
            (7.05, -6.2),
            (7.05, -4.3),
            (-8.01, -4.3),
            (-8.01, 4.3),
            (7.45, 4.3),
            (7.45, 8.5),
            (-8.0, 8.5),
            (-8.0, 9.6),
            (-15.0, 9.6),
        ],
        "parts": {
            "J2": ("F", -12.7, -2.8, 270),
            "U2": ("B", -11.9, -3.2, 0),
            "C3": ("F", -13.6, 2.1, 90),
            "C8": ("F", -12.0, 2.1, 90),
            "R1": ("F", -10.4, 2.1, 90),
            "D1": ("B", -11.8, -0.2, 90),
            "H1": ("F", -10.6, 5.4, 0),
            "H2": ("F", -12.4, 8.0, 0),
        },
    },
}[L]
TOPEXT = float(os.environ.get("TOPEXT", {"B": "3.2", "C": "2.3"}[L]))
RADIUS = float(os.environ.get("RADIUS", "1.0"))
RAW_OUTLINE: list = list(CFG["outline"])  # type: ignore[arg-type]
OUTLINE = [(x, y - TOPEXT if y == -6.2 else y) for x, y in RAW_OUTLINE]
# Leave the two open slot-mouth corners sharp; every other corner rounds.
SKIP = {i for i, (_x, y) in enumerate(OUTLINE) if abs(abs(y) - 4.3) < 1e-6}
PARTS: dict = dict(CFG["parts"])  # type: ignore[arg-type]
try:
    PARTS.update(
        {
            k: tuple(v)
            for k, v in json.loads(os.environ.get("POSJSON", "{}")).items()
        }
    )
except ValueError as err:
    raise SystemExit(f"bad POSJSON: {err}")

b = pcbnew.LoadBoard(PCB)
if step == "place":
    u1 = b.FindFootprintByReference("U1")
    ux, uy = u1.GetX(), u1.GetY()
    tracks, draws, zones = (
        list(b.GetTracks()),
        list(b.GetDrawings()),
        list(b.Zones()),
    )
    for t in tracks:
        b.Remove(t)
    for d in draws:
        if d.GetLayerName() in ("Edge.Cuts", "User.Drawings"):
            b.Remove(d)
    pts = [
        (ux + mm(x), uy + mm(y))
        for x, y in fillet.rounded(OUTLINE, RADIUS, skip=SKIP)
    ]
    for i in range(len(pts)):
        ln = pcbnew.PCB_SHAPE(b)
        ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
        ln.SetLayer(pcbnew.Edge_Cuts)
        ln.SetWidth(mm(0.05))
        ln.SetStart(pcbnew.VECTOR2I(*pts[i]))
        ln.SetEnd(pcbnew.VECTOR2I(*pts[(i + 1) % len(pts)]))
        b.Add(ln)
    for ref, (side, cx, cy, rot) in PARTS.items():
        p = b.FindFootprintByReference(ref)
        if (p.GetLayerName() == "B.Cu") != (side == "B"):
            p.Flip(p.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        p.SetOrientationDegrees(rot)
        p.SetPosition(pcbnew.VECTOR2I(ux + mm(cx), uy + mm(cy)))
        bb = p.GetBoundingBox(False)
        c = bb.GetCenter()
        p.Move(pcbnew.VECTOR2I(ux + mm(cx) - c.x, uy + mm(cy) - c.y))
    for z in zones:
        z.Outline().RemoveAllContours()
        ch = pcbnew.SHAPE_LINE_CHAIN()
        for p in pts:
            ch.Append(*p)
        ch.SetClosed(True)
        z.Outline().AddOutline(ch)

    def rule_area(x0, y0, x1, y1):
        ka = pcbnew.ZONE(b)
        ka.SetIsRuleArea(True)
        ka.SetLayerSet(pcbnew.LSET.AllCuMask())
        ka.SetDoNotAllowTracks(True)
        ka.SetDoNotAllowVias(True)
        ka.SetDoNotAllowPads(False)
        ka.SetDoNotAllowFootprints(False)
        ka.SetDoNotAllowZoneFills(False)
        ch = pcbnew.SHAPE_LINE_CHAIN()
        for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            ch.Append(*p)
        ch.SetClosed(True)
        ka.Outline().AddOutline(ch)
        b.Add(ka)

    # Keep tracks and vias 0.15 mm off every board edge and the sensor slot. Freerouting adds its own 0.15 mm.
    e = mm(0.15)
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        rule_area(
            min(x0, x1) - e, min(y0, y1) - e, max(x0, x1) + e, max(y0, y1) + e
        )
    rule_area(
        ux + mm(-8.012 - 0.15),
        uy + mm(-4.3 - 0.15),
        ux + mm(8.948 + 0.15),
        uy + mm(4.3 + 0.15),
    )
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(PCB)
    print("placed")
elif step == "dsn":
    for z in list(b.Zones()):
        if not z.GetIsRuleArea():
            b.Remove(z)
    print("dsn", pcbnew.ExportSpecctraDSN(b, f"{name}.dsn"))
elif step == "ses":
    print("ses", pcbnew.ImportSpecctraSES(b, f"{name}.ses"))
    for z in b.Zones():
        if not z.GetIsRuleArea():
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(PCB)
