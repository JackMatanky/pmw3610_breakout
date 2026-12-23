"""Candidate placements for the placement study.

Each candidate returns dict(parts=[(ref,key,x,y,rot,value)], rects=[(x0,y0,x1,y1)]).
Frame: U1 origin at 0,0; KiCad Y down. Hirose rot 0 = cable leaves toward -Y; rot 270 = toward +X;
rot 90 = toward -X; rot 180 = toward +Y.
The outline is the union of rectangles: the escape floor around the sensor, plus one rectangle per band of
parts (bounding box of the part courtyards grown by margin M, extended to touch the floor).
"""
from fplib import Footprint
from pcbgen import Part

SLOT = (-8.012, -4.30, 8.948, 4.30)
ESC = 6.9  # half height of the escape floor: pad ring (5.975) plus room to leave a pad
WEB_L, WEB_R = 1.5, 1.5
FLOOR = (SLOT[0] - WEB_L, -ESC, SLOT[2] + WEB_R, ESC)
M = 0.15  # default band margin (courtyard to board edge); build.py scans this
PARAM = {}


def court(spec_part):
    r, k, x, y, rot, v = spec_part
    return Part(r, k, x, y, rot, v).court()


def band(parts, refs, side, margin, flush=None):
    """Rectangle around the courtyards of `refs`, grown by margin and extended to touch the floor on `side`."""
    cs = [court(p) for p in parts if p[0] in refs]
    x0 = min(c[0] for c in cs) - margin
    y0 = min(c[1] for c in cs) - margin
    x1 = max(c[2] for c in cs) + margin
    y1 = max(c[3] for c in cs) + margin
    if flush:  # {ref: (side, coordinate)} housing front flush with the board edge
        side_f, val = flush
        if side_f == "top": y0 = val
        if side_f == "bottom": y1 = val
        if side_f == "right": x1 = val
        if side_f == "left": x0 = val
    ov = 1.0  # overlap into the floor so shrinking the floor edge never opens a gap
    if side == "top": y1 = -ESC + ov
    if side == "bottom": y0 = ESC - ov
    if side == "right": x0 = FLOOR[2] - ov
    if side == "left": x1 = FLOOR[0] + ov
    return (x0, y0, x1, y1)


def u1():
    return [("U1", "PMW", 0, 0, 0, "PMW3610")]


def feature_parts_rects(feat):
    """Optional SideraKB features measured in Task-6.4 (all on the sensor side), placed for candidate A."""
    p, r = [], []
    if "jp2" in feat:
        p += [("JP2", "SJ2", -7.2, -10.8, 0, "FPC_RST")]
        r += [(-9.512, -12.4, -4.6, -9.0)]
    if "jp1" in feat:
        y = -13.6 if "jp2" in feat else -10.9
        p += [("JP1", "SJ3", -7.9, y, 0, "VDDIO_SEL")]
        r += [(-10.9, y - 1.5, -4.6, y + 1.9)]
    if "header" in feat:
        p += [("J1", "HDR7", -12.6, -7.6, 0, "Conn_PinHeader")]
        r += [(-14.6, -12.0, -8.0, 9.8), (-14.6, -11.8, 1.3, -6.9)]
    if "tp" in feat:
        p += [("TP1", "TP", 10.6, 7.7, 0, "GND"), ("TP2", "TP", 10.6, 10.4, 0, "VIN"), ("TP3", "TP", 13.3, 9.0, 0, "+1V8")]
        r += [(9.6, 6.0, 14.8, 11.9)]
    if "c10" in feat:
        p += [("C10", "C0603", 10.2, 10.4, 0, "22nF")]
        r += [(8.0, 8.5, 12.0, 11.6)]
    return p, r


def cand_A(feat, m=M):
    """A: connector above the top pad row (cable up); everything else in a two-row band below the bottom row."""
    jx = PARAM.get("jx", -2.0)
    parts = u1() + [
        ("J2", "HIROSE", jx, -9.8, 0, "FH34SRJ-8S"),
        ("R1", "R0603", -7.4, -7.0, 0, "10k"),
        ("C3", "C0603", -7.4, -8.6, 0, "100nF"),
        ("C6", "C0805", -7.15, 7.3, 0, "10uF"),
        ("C7", "C0603", -3.9, 7.1, 0, "10nF"),
        ("C4", "C0603", -0.75, 7.1, 0, "100nF"),
        ("C2", "C0603", 2.5, 7.1, 0, "100nF"),
        ("C9", "C0603", 5.5, 7.1, 0, "1uF"),
        ("C5", "C0603", -4.6, 9.15, 0, "10nF"),
        ("C8", "C0603", -1.5, 9.0, 0, "1uF"),
        ("C1", "C0805", 1.8, 9.1, 0, "3.3uF"),
        ("U2", "SOT23-5", 6.2, 9.9, 0, "TLV74318"),
    ]
    j = court(parts[1])
    rects = [FLOOR,
             band(parts, {"J2", "R1", "C3"}, "top", m, ("top", j[1] + 0.55)),
             band(parts, {"C6", "C7", "C4", "C2", "C9", "C5", "C8", "C1", "U2"}, "bottom", m)]
    fp, fr = feature_parts_rects(feat)
    return dict(parts=parts + fp, rects=rects + fr)


def _top_connector_parts(jx):
    return [("J2", "HIROSE", jx, -9.8, 0, "FH34SRJ-8S"),
            ("R1", "R0603", -7.4, -7.0, 0, "10k"),
            ("C3", "C0603", -7.4, -8.6, 0, "100nF")]


def _sensor_bottom_caps():
    return [("C6", "C0805", -7.15, 7.3, 0, "10uF"),
            ("C7", "C0603", -3.9, 7.1, 0, "10nF"),
            ("C4", "C0603", -0.75, 7.1, 0, "100nF"),
            ("C2", "C0603", 2.5, 7.1, 0, "100nF"),
            ("C9", "C0603", 5.5, 7.1, 0, "1uF"),
            ("C5", "C0603", -4.6, 9.15, 0, "10nF")]


def cand_D(feat, m=M):
    """D: connector above the top row; regulator + its caps on a wing right of the slot (beside the sensor)."""
    jx = PARAM.get("jx", -2.0)
    parts = u1() + _top_connector_parts(jx) + _sensor_bottom_caps() + [
        ("U2", "SOT23-5", 12.65, 1.2, 90, "TLV74318"),
        ("C1", "C0805", 12.65, -3.4, 90, "3.3uF"),
        ("C8", "C0603", 12.65, 5.2, 90, "1uF"),
    ]
    j = court(parts[1])
    rects = [FLOOR,
             (FLOOR[0], -11.8, 2.4 + PARAM.get("topx", 0.0), -ESC + 1.0),
             (FLOOR[0], ESC - 1.0, 8.4, 10.3),
             (FLOOR[2] - 1.0, -ESC, 14.7, ESC + 0.6)]
    return dict(parts=parts, rects=rects)


def cand_G(feat, m=M):
    """G: connector above the top row; C5 above the top row; regulator at the bottom-right corner beyond the pad rows."""
    jx = PARAM.get("jx", -2.0)
    parts = u1() + _top_connector_parts(jx) + [
        ("C5", "C0603", 6.2, -7.6, 0, "10nF"),
        ("C6", "C0805", -7.15, 7.3, 0, "10uF"),
        ("C7", "C0603", -3.9, 7.1, 0, "10nF"),
        ("C4", "C0603", -0.75, 7.1, 0, "100nF"),
        ("C2", "C0603", 2.5, 7.1, 0, "100nF"),
        ("C9", "C0603", 5.5, 7.1, 0, "1uF"),
        ("C8", "C0603", 4.4, 9.0, 0, "1uF"),
        ("C1", "C0805", 1.2, 9.1, 0, "3.3uF"),
        ("U2", "SOT23-5", 9.4, 8.2, 0, "TLV74318"),
    ]
    rects = [FLOOR,
             (FLOOR[0], -11.8, 8.4, -ESC + 1.0),
             (FLOOR[0], ESC - 1.0, 11.8, 10.2)]
    return dict(parts=parts, rects=rects)


def cand_B(feat, m=M):
    """B: connector and regulator on a wing right of the slot (cable leaves +X); sensor caps inside a taller escape floor."""
    esc = 8.8
    fl = (SLOT[0] - WEB_L, -esc, SLOT[2] + WEB_R, esc)
    parts = u1() + [
        ("J2", "HIROSE", 12.7, -3.5, 270, "FH34SRJ-8S"),
        ("U2", "SOT23-5", 12.6, 3.2, 90, "TLV74318"),
        ("C8", "C0603", 12.6, 7.1, 90, "1uF"),
        ("C1", "C0805", 12.6, -9.2, 90, "3.3uF"),
        ("R1", "R0603", -5.2, -7.7, 0, "10k"),
        ("C3", "C0603", -2.0, -7.7, 0, "100nF"),
        ("C5", "C0603", 5.2, -7.7, 0, "10nF"),
        ("C6", "C0805", -7.15, 7.5, 0, "10uF"),
        ("C7", "C0603", -3.9, 7.7, 0, "10nF"),
        ("C4", "C0603", -0.75, 7.7, 0, "100nF"),
        ("C2", "C0603", 2.5, 7.7, 0, "100nF"),
        ("C9", "C0603", 5.5, 7.7, 0, "1uF"),
    ]
    rects = [fl, (fl[2] - 1.0, -11.4, 14.7, esc)]
    return dict(parts=parts, rects=rects, bridge=("C3", "2"))


CANDS = {"A": cand_A, "D": cand_D, "G": cand_G, "B": cand_B}
