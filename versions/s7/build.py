"""Build the S7 trial board from the reduced variant.

Run with the KiCad 10 Python:  build.py place | dsn | ses
  place  rewrite s7.kicad_pcb: D1 to the ball side behind J2, outline 1.7 mm narrower on the left, GND pours on both layers, no tracks
  dsn    export s7.dsn for Freerouting
  ses    import s7.ses, refill the pours, save
"""

import os
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
)

import fillet  # parent versions/ directory
import pcbnew  # type: ignore  # ships with KiCad, not on this Python path

PCB = "s7.kicad_pcb"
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
    # The router sees the sharp rectangle; the ses step rounds the corners after import.
    pts = [(left, top), (right, top), (right, bottom), (left, bottom)]
    for i in range(len(pts)):
        ln = pcbnew.PCB_SHAPE(b)
        ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
        ln.SetLayer(pcbnew.Edge_Cuts)
        ln.SetWidth(mm(0.05))
        ln.SetStart(pcbnew.VECTOR2I(int(pts[i][0]), int(pts[i][1])))
        ln.SetEnd(
            pcbnew.VECTOR2I(
                int(pts[(i + 1) % len(pts)][0]), int(pts[(i + 1) % len(pts)][1])
            )
        )
        b.Add(ln)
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
    pours = [z for z in zones if not z.GetIsRuleArea()]
    if not pours:
        raise SystemExit("no GND pour in the source board")
    # The reduced source holds two identical GND pours; one is enough and the pair strands corner fills.
    for z in pours[1:]:
        b.Remove(z)
    tpl = pours[0]
    tpl.Outline().RemoveAllContours()
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for p in pts:
        ch.Append(int(p[0]), int(p[1]))
    ch.SetClosed(True)
    tpl.Outline().AddOutline(ch)

    # The sensor slot stays forbidden to tracks and vias on every layer.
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
        for dx, dy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            ch.Append(int(dx), int(dy))
        ch.SetClosed(True)
        ka.Outline().AddOutline(ch)
        b.Add(ka)

    u1 = b.FindFootprintByReference("U1")
    sx, sy = u1.GetX(), u1.GetY()
    rule_area(
        sx + mm(-8.012 - 0.15),
        sy + mm(-4.3 - 0.15),
        sx + mm(8.948 + 0.15),
        sy + mm(4.3 + 0.15),
    )
    # Corner rule areas keep tracks out of the copper the rounded outline later removes.
    cr = mm(float(os.environ.get("RADIUS", "1.0"))) + mm(0.1)
    for x0, y0, x1, y1 in (
        (left, top, left + cr, top + cr),
        (right - cr, top, right, top + cr),
        (right - cr, bottom - cr, right, bottom),
        (left, bottom - cr, left + cr, bottom),
    ):
        rule_area(x0, y0, x1, y1)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    print("placed sharp outline", len(pts), "corners")
    b.Save(PCB)
elif step == "dsn":
    # Pours hide GND from the router. Export without them so GND gets tracks.
    for z in list(b.Zones()):
        if not z.GetIsRuleArea():
            b.Remove(z)
    print("dsn", pcbnew.ExportSpecctraDSN(b, "s7.dsn"))
elif step == "ses":
    print("ses", pcbnew.ImportSpecctraSES(b, "s7.ses"))

    # Snapshot every collection up front; pcbnew iterators segfault after board mutations.
    zones = list(b.Zones())
    tracks = list(b.GetTracks())
    drawings = list(b.GetDrawings())

    def seg_dist(a1, a2, b1, b2):
        def pt_seg(p, c1, c2):
            abx, aby = c2[0] - c1[0], c2[1] - c1[1]
            apx, apy = p[0] - c1[0], p[1] - c1[1]
            L2 = abx * abx + aby * aby
            t = (
                0.0
                if L2 == 0
                else max(0.0, min(1.0, (apx * abx + apy * aby) / L2))
            )
            dx, dy = p[0] - (c1[0] + t * abx), p[1] - (c1[1] + t * aby)
            return (dx * dx + dy * dy) ** 0.5

        return min(
            pt_seg(a1, b1, b2),
            pt_seg(a2, b1, b2),
            pt_seg(b1, a1, a2),
            pt_seg(b2, a1, a2),
        )

    outline = [
        ((d.GetStart().x, d.GetStart().y), (d.GetEnd().x, d.GetEnd().y))
        for d in drawings
        if d.GetLayerName() == "Edge.Cuts" and type(d).__name__ == "PCB_SHAPE"
    ]
    gnet = b.FindNet("GND")

    # The routing already happened on the sharp rectangle, so the corners can be rounded now.
    bb = b.GetBoardEdgesBoundingBox()
    rect = [
        (bb.GetLeft(), bb.GetTop()),
        (bb.GetRight(), bb.GetTop()),
        (bb.GetRight(), bb.GetBottom()),
        (bb.GetLeft(), bb.GetBottom()),
    ]
    rpts = fillet.rounded(rect, mm(float(os.environ.get("RADIUS", "1.0"))))
    for d in drawings:
        if d.GetLayerName() == "Edge.Cuts" and type(d).__name__ == "PCB_SHAPE":
            b.Remove(d)
    for i in range(len(rpts)):
        ln = pcbnew.PCB_SHAPE(b)
        ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
        ln.SetLayer(pcbnew.Edge_Cuts)
        ln.SetWidth(mm(0.05))
        ln.SetStart(pcbnew.VECTOR2I(int(rpts[i][0]), int(rpts[i][1])))
        ln.SetEnd(
            pcbnew.VECTOR2I(
                int(rpts[(i + 1) % len(rpts)][0]),
                int(rpts[(i + 1) % len(rpts)][1]),
            )
        )
        b.Add(ln)

    for z in zones:
        if z.GetIsRuleArea():
            continue
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        # Sub-width fill slivers near the edge bands would strand; never fill them.
        z.SetMinThickness(mm(0.25))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.ZONE_FILLER(b).Fill(zones)

    # Decoupling caps on the far side of the U1 pin ring get pour-only GND; the router never bridges them. Stitch each stranded F.Cu fragment to the B.Cu pour with a clearance-checked via, and roll back any stitch that fails to drop the pair count.
    gnet = b.FindNet("GND")
    sample_via = next(
        (v for v in tracks if type(v).__name__ == "PCB_VIA"), None
    )
    if sample_via is not None:
        dia, drill = sample_via.GetWidth(), sample_via.GetDrill()
        obstacles = []
        for t in tracks:
            if t.GetNetCode() == gnet.GetNetCode():
                continue
            obstacles.append(
                (
                    t.GetStart().x,
                    t.GetStart().y,
                    t.GetEnd().x,
                    t.GetEnd().y,
                    t.GetWidth(),
                )
            )
        pad_boxes = []
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetCode() == gnet.GetNetCode():
                    continue
                bb = p.GetBoundingBox()
                pad_boxes.append(
                    (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())
                )
        kas = [z for z in zones if z.GetIsRuleArea()]
        pour_map = {
            pcbnew.F_Cu: [
                z
                for z in zones
                if not z.GetIsRuleArea()
                and z.GetNetCode() == gnet.GetNetCode()
                and z.IsOnLayer(pcbnew.F_Cu)
            ],
            pcbnew.B_Cu: [
                z
                for z in zones
                if not z.GetIsRuleArea()
                and z.GetNetCode() == gnet.GetNetCode()
                and z.IsOnLayer(pcbnew.B_Cu)
            ],
        }
        edge_segs = [
            ((d.GetStart().x, d.GetStart().y), (d.GetEnd().x, d.GetEnd().y))
            for d in drawings
            if d.GetLayerName() == "Edge.Cuts"
            and type(d).__name__ == "PCB_SHAPE"
        ]
        r = dia // 2
        margin = mm(0.2)

        def legal(x, y):
            for x1, y1, x2, y2, w in obstacles:
                if (
                    seg_dist((x, y), (x, y), (x1, y1), (x2, y2))
                    < (w + dia) // 2 + margin
                ):
                    return False
            for x0, y0, x1, y1 in pad_boxes:
                if (
                    x0 - r - margin < x < x1 + r + margin
                    and y0 - r - margin < y < y1 + r + margin
                ):
                    return False
            for ka in kas:
                if ka.Outline().Collide(
                    pcbnew.VECTOR2I(x, y), dia // 2 + margin
                ):
                    return False
            for a1, a2 in edge_segs:
                if seg_dist((x, y), (x, y), a1, a2) < r + mm(0.5):
                    return False
            return all(
                z.HitTestFilledArea(layer, pcbnew.VECTOR2I(x, y))
                for layer, zs in pour_map.items()
                for z in zs
            )

        bb = b.GetBoardEdgesBoundingBox()
        added = 0
        base = b.GetConnectivity().GetUnconnectedCount(True)
        y = bb.GetTop() + mm(0.5)
        while y < bb.GetBottom() - mm(0.5):
            x = bb.GetLeft() + mm(0.5)
            while x < bb.GetRight() - mm(0.5):
                if legal(x, y):
                    v = b.Add(pcbnew.PCB_VIA(b))
                    v.SetPosition(pcbnew.VECTOR2I(x, y))
                    v.SetWidth(dia)
                    v.SetDrill(drill)
                    v.SetNetCode(gnet.GetNetCode())
                    b.BuildConnectivity()
                    now = b.GetConnectivity().GetUnconnectedCount(True)
                    if now < base:
                        base, added = now, added + 1
                    else:
                        b.Remove(v)
                if base == 0:
                    break
                x += mm(0.25)
            if base == 0:
                break
            y += mm(0.25)
        b.BuildConnectivity()
        print(
            "stitches",
            added,
            "unconnected",
            b.GetConnectivity().GetUnconnectedCount(True),
        )

    b.BuildConnectivity()
    print("unconnected", b.GetConnectivity().GetUnconnectedCount(True))
    b.Save(PCB)
