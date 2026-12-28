"""Build the S7 trial board from the reduced variant.

Run with the KiCad 10 Python:  build.py place | dsn | ses
  place  rewrite s8.kicad_pcb: D1 to the ball side behind J2, outline 1.7 mm narrower on the left, GND pours on both layers, no tracks
  dsn    export s8.dsn for Freerouting
  ses    import s8.ses, refill the pours, save
"""

import os
import sys

import pcbnew  # type: ignore  # ships with KiCad, not on this Python path

PCB = "s8.kicad_pcb"
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
step = sys.argv[1]
b = pcbnew.LoadBoard(PCB)

if step == "place":
    tracks, draws, zones = (
        list(b.GetTracks()),
        list(b.GetDrawings()),
        list(b.Zones()),
    )
    bb = b.GetBoardEdgesBoundingBox()
    left, top, right, bottom = (
        bb.GetLeft(),
        bb.GetTop(),
        bb.GetRight(),
        bb.GetBottom(),
    )
    left += mm(
        float(os.environ.get("LEFTCUT", "1.7"))
    )  # D1 left the left edge, so the board loses that strip
    for t in tracks:
        b.Remove(t)
    for d in draws:
        if d.GetLayerName() in ("Edge.Cuts", "User.Drawings"):
            b.Remove(d)
    u1 = b.FindFootprintByReference("U1")
    ux, uy = u1.GetX(), u1.GetY()
    # S8: stack parts on both sides and cut the empty parts of both strips (U1 pins are through-hole, so the ring itself stays free).
    bot = uy + mm(float(os.environ.get("BOT", "8.5")))
    topr = ux + mm(float(os.environ.get("TOPR", "6.6")))
    botr = ux + mm(float(os.environ.get("BOTR", "-1.0")))
    tabx = ux + mm(6.8)
    ringt, ringb = uy - mm(6.55), uy + mm(6.55)
    pts = [
        (left, top),
        (topr, top),
        (topr, ringt),
        (right, ringt),
        (right, bottom),
        (left, bottom),
    ]
    for i in range(len(pts)):
        ln = pcbnew.PCB_SHAPE(b)
        ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
        ln.SetLayer(pcbnew.Edge_Cuts)
        ln.SetWidth(mm(0.05))
        ln.SetStart(pcbnew.VECTOR2I(*pts[i]))
        ln.SetEnd(pcbnew.VECTOR2I(*pts[(i + 1) % len(pts)]))
        b.Add(ln)

    def put(ref, side, x, y, rot=None):
        p = b.FindFootprintByReference(ref)
        if (p.GetLayerName() == "B.Cu") != (side == "B"):
            p.Flip(p.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        if rot is not None:
            p.SetOrientationDegrees(rot)
        p.SetPosition(pcbnew.VECTOR2I(ux + mm(x), uy + mm(y)))

    put("U2", "B", -2.8, -8.2)
    put("H1", "F", float(os.environ.get("H1X", "5.0")), -8.84)
    for ref, x in (("C8", -0.3), ("C3", 1.2), ("R1", 2.7)):
        put(ref, "F", x, -8.6)
    j2 = b.FindFootprintByReference("J2")
    d1 = b.FindFootprintByReference("D1")
    if d1.GetLayerName() != "B.Cu":
        d1.Flip(d1.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    d1.SetOrientationDegrees(float(os.environ.get("D1ROT", "90")))
    d1.SetPosition(
        pcbnew.VECTOR2I(
            j2.GetX() - mm(float(os.environ.get("D1DX", "1.8"))), j2.GetY()
        )
    )
    tpl = None
    for z in zones:
        if z.GetLayerName() == "F.Cu":
            tpl = z
    if tpl is None:
        raise SystemExit("no F.Cu zone in the source board")
    for z in zones:
        z.Outline().RemoveAllContours()
        ch = pcbnew.SHAPE_LINE_CHAIN()
        for p in pts:
            ch.Append(*p)
        ch.SetClosed(True)
        z.Outline().AddOutline(ch)
    if not any(z.IsOnLayer(pcbnew.B_Cu) for z in zones):
        z2 = tpl.Duplicate(False)
        z2.SetLayer(pcbnew.B_Cu)
        b.Add(z2)
    # Keep tracks and vias 0.15 mm off the sensor slot. Freerouting adds its own 0.15 mm, which gives the 0.30 mm copper-to-edge rule.
    sx, sy = ux, uy
    ka = pcbnew.ZONE(b)
    ka.SetIsRuleArea(True)
    ka.SetLayerSet(pcbnew.LSET.AllCuMask())
    ka.SetDoNotAllowTracks(True)
    ka.SetDoNotAllowVias(True)
    ka.SetDoNotAllowPads(False)
    ka.SetDoNotAllowFootprints(False)
    ka.SetDoNotAllowZoneFills(False)
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for dx, dy in ((-8.012, -4.3), (8.948, -4.3), (8.948, 4.3), (-8.012, 4.3)):
        ch.Append(
            sx + mm(dx + (0.15 if dx < 0 else -0.15) * -1),
            sy + mm(dy + (0.15 if dy < 0 else -0.15) * -1),
        )
    ch.SetClosed(True)
    ka.Outline().AddOutline(ch)
    b.Add(ka)
    # Same keep-out along every board edge. Each axis-aligned edge gets a 0.30 mm wide strip centred on it.
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        e = mm(0.15)
        rx0, rx1 = min(x0, x1) - e, max(x0, x1) + e
        ry0, ry1 = min(y0, y1) - e, max(y0, y1) + e
        kz = pcbnew.ZONE(b)
        kz.SetIsRuleArea(True)
        kz.SetLayerSet(pcbnew.LSET.AllCuMask())
        kz.SetDoNotAllowTracks(True)
        kz.SetDoNotAllowVias(True)
        kz.SetDoNotAllowPads(False)
        kz.SetDoNotAllowFootprints(False)
        kz.SetDoNotAllowZoneFills(False)
        ch = pcbnew.SHAPE_LINE_CHAIN()
        for p in ((rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1)):
            ch.Append(*p)
        ch.SetClosed(True)
        kz.Outline().AddOutline(ch)
        b.Add(kz)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(PCB)
    print("placed")
elif step == "dsn":
    print("dsn", pcbnew.ExportSpecctraDSN(b, "s8.dsn"))
elif step == "ses":
    print("ses", pcbnew.ImportSpecctraSES(b, "s8.ses"))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(PCB)
