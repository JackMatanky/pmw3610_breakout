"""3D fit check. Writes the results as JSON to stdout.

Run from the repo root:
  kicad-cli pcb export step pmw3610_breakout.kicad_pcb --board-only --no-dnp -o cad/fit/breakout-board.step
  uv run --offline --no-project --python 3.12 --with cadquery==2.8.0 python -I cad/fit-check.py > cad/fit/fit-result.json
  ... python -I cad/fit-check.py --pcb P.kicad_pcb --board-step P.step --spec variants/NAME/spec.json --assembly-out A.step

With no arguments it checks the root board with the part boxes below (the root spec). A variant spec (JSON, key "fit") gives "sizes"
(w, d, h boxes at rotation 0 for every placed part except U1, J2 and mounting holes) and "keepout_vs_board_allowed_mm3".
Exit code 1 if any check in "failures" fails; the reasons are on stderr and in the JSON.

The cable direction comes from the connector rotation: the model's slot side is probed once in its own frame, and the world direction is that side turned by the J2 rotation.
The cable path, the keep-out box and the actuator lid are built in the connector frame and then rotated and moved to J2.

Frame: CAD frame of the CadQuery model (PCB top Z = 0, Y up = -KiCad Y). The KiCad STEP export keeps X, flips Y, and puts
the board bottom at Z = 0, so the board is shifted down by its own thickness. Copper is not exported (dielectric only, 1.53 mm).
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

import cadquery as cq  # type: ignore  # installed per run by `uv run --with cadquery`

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "lib"

ap = argparse.ArgumentParser()
ap.add_argument("--pcb", default=str(ROOT / "pmw3610_breakout.kicad_pcb"))
ap.add_argument(
    "--board-step", default=str(ROOT / "cad/fit/breakout-board.step")
)
ap.add_argument("--spec")
ap.add_argument(
    "--assembly-out", default=str(ROOT / "cad/fit/breakout-fit-assembly.step")
)
args = ap.parse_args()
spec = {}
if args.spec:
    try:
        spec = json.loads(Path(args.spec).read_text())["fit"]
    except (OSError, ValueError, KeyError) as err:
        raise SystemExit(
            f"cannot read the fit spec {args.spec}: {err}"
        ) from err


def load(p):
    return cq.importers.importStep(str(p))


def vol(wp):
    return sum(s.Volume() for s in wp.solids().vals())


def inter(a, b):
    try:
        return vol(a.intersect(b))
    except Exception:
        return float("nan")


def gap(a, b):
    return a.val().distance(b.val())


def box(cx, cy, z0, w, d, h):
    return (
        cq.Workplane()
        .box(w, d, h, centered=(True, True, False))
        .translate((cx, cy, z0))
    )


res = {}

# --- placement: read every footprint (x, y, rot) from the board file, relative to U1 (KiCad frame, Y down)
pcb_text = Path(args.pcb).read_text()
place = {}
back = set()  # parts on the ball side (B.Cu): their boxes hang below the board
for blk in pcb_text.split("\n\t(footprint ")[1:]:
    ref_m = re.search(r'\(property "Reference" "([^"]+)"', blk)
    at_m = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
    lay_m = re.search(r'\(layer "([^"]+)"\)', blk)
    if ref_m and at_m and lay_m and lay_m.group(1) == "B.Cu":
        back.add(ref_m.group(1))
    if ref_m and at_m:
        place[ref_m.group(1)] = (
            float(at_m.group(1)),
            float(at_m.group(2)),
            float(at_m.group(3) or 0),
        )
U1X, U1Y, _ = place["U1"]
rel = {r: (x - U1X, y - U1Y, rot) for r, (x, y, rot) in place.items()}

# --- board (KiCad STEP is in absolute board coordinates with Y flipped: move U1 to the origin)
board = load(args.board_step)
bb = board.val().BoundingBox()
thick = bb.zmax - bb.zmin
board = board.translate((-U1X, U1Y, -bb.zmax))
bb = board.val().BoundingBox()
res["board_bbox"] = [round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax)]
res["board_thickness_dielectric"] = round(thick, 3)


# --- slot vs reference PCB model (slice at mid thickness)
def slice_wires(wp, z):
    slab = wp.intersect(
        cq.Workplane()
        .box(60, 60, 0.2, centered=(True, True, False))
        .translate((0, 0, z))
    )
    big, holes = [], []
    for f in slab.faces(">Z").vals():
        for w in f.innerWires():
            b = w.BoundingBox()
            if b.xlen < 1.0 and b.ylen < 1.0:
                holes.append(
                    (
                        round((b.xmin + b.xmax) / 2, 3),
                        round((b.ymin + b.ymax) / 2, 3),
                        round(b.xlen, 3),
                    )
                )
            else:
                big.append(
                    [round(v, 3) for v in (b.xmin, b.xmax, b.ymin, b.ymax)]
                )
    return big, sorted(holes)


ref = load(LIB / "pmw3610/PMW3610-PCB-reference.step")
rbig, rholes = slice_wires(ref, -0.9)
bbig, bholes = slice_wires(board, -0.9)
bholes_big = [h for h in bholes if h[2] >= 0.6]


def area(w):
    return (w[1] - w[0]) * (w[3] - w[2])


bslot = (
    sorted(bbig, key=area)[-1:] if bbig else []
)  # the sensor slot is the largest opening
mounts = [
    w for w in bbig if w not in bslot
]  # the other openings are the mounting holes
res["ref_slot"] = rbig
res["board_slot"] = bslot
res["mounting_holes_bbox"] = mounts
res["slot_max_diff_mm"] = (
    round(max(abs(a - b) for a, b in zip(rbig[0], bslot[0])), 3)
    if rbig and bslot
    else None
)
ref_set = {(h[0], h[1]) for h in rholes}
diffs = []
for h in bholes_big:
    d = min(math.hypot(h[0] - r[0], h[1] - r[1]) for r in ref_set)
    diffs.append(d)
res["ref_pin_holes"] = len(rholes)
res["board_pin_holes"] = len(bholes_big)
res["pin_hole_max_pos_diff_mm"] = round(max(diffs), 3) if diffs else None
res["board_holes_other_than_pins"] = len(bholes) - len(bholes_big) + len(mounts)

# --- sensor and lens (SideraKB frame = footprint frame, U1 at origin, rot 0)
sensor = load(LIB / "pmw3610/PMW3610DM-SUDU.step")
lens = load(LIB / "pmw3610/LM18-LSI.step")
res["sensor_lens_mm3"] = round(inter(sensor, lens), 6)
res["lens_board_mm3"] = round(inter(lens, board), 6)
res["sensor_board_mm3"] = round(inter(sensor, board), 6)

# --- connector J2: built in its own frame (footprint origin, rotation 0), then rotated and moved to the board
rot = rel["J2"][2]
J = (rel["J2"][0], -rel["J2"][1])


def at_j(wp):
    return wp.rotate((0, 0, 0), (0, 0, 1), rot).translate((J[0], J[1], 0))


conn0 = load(LIB / "hirose_fh34/FH34SRJ-8S-0.5SH_50_.step")
conn = at_j(conn0)
cb0, cb = conn0.val().BoundingBox(), conn.val().BoundingBox()
res["connector_bbox"] = [
    round(v, 3) for v in (cb.xmin, cb.xmax, cb.ymin, cb.ymax, cb.zmin, cb.zmax)
]
# local cable slot direction: probe the unrotated model along Y at cable height (z 0.5) on the centre line.
# The open side of the slot has no material at the end of the scan.
probe = [
    conn0.val().isInside(cq.Vector(0, cb0.ymin + i * 0.05, 0.5), 1e-4)
    for i in range(int((cb0.ymax - cb0.ymin) / 0.05) + 1)
]
first, last = probe.index(True), len(probe) - 1 - probe[::-1].index(True)
local_open = +1 if (len(probe) - 1 - last) > 5 else (-1 if first > 5 else 0)
if local_open == 0:
    raise SystemExit(
        "cannot find the cable slot direction of the connector model"
    )
# The cable frame has the cable leaving along +Y. It is the connector frame turned by 180 degrees if the model opens toward -Y.
# World cable direction = cable-frame +Y turned by (J2 rotation + that turn), counter-clockwise in the CAD frame.
frame_rot = rot + (0 if local_open == 1 else 180)
dx, dy = -math.sin(math.radians(frame_rot)), math.cos(math.radians(frame_rot))
cbc = conn0.rotate((0, 0, 0), (0, 0, 1), frame_rot - rot).val().BoundingBox()


def at_cable(wp):
    return wp.rotate((0, 0, 0), (0, 0, 1), frame_rot).translate((J[0], J[1], 0))


res["j2_rotation_deg"] = rot
res["cable_direction_xy"] = [round(dx, 3), round(dy, 3)]
res["connector_slot_opens_toward"] = {
    (0, 1): "+Y",
    (0, -1): "-Y",
    (-1, 0): "-X",
    (1, 0): "+X",
}.get((round(dx), round(dy)), "diagonal")
# the cable must leave the board: three rays along the cable direction (centre, +-2.25 mm = the cable edges) at mid thickness must
# leave the board solid and stay outside for 30 mm. A ray that enters the sensor slot or hits other board material fails.
faces_edge = True
for off in (-2.25, 0.0, 2.25):
    ox, oy = J[0] + off * dy, J[1] - off * dx
    flags = [
        board.val().isInside(
            cq.Vector(ox + dx * t * 0.1, oy + dy * t * 0.1, -thick / 2), 1e-4
        )
        for t in range(300)
    ]
    out = flags.index(False) if False in flags else None
    faces_edge = faces_edge and out is not None and not any(flags[out:])
res["connector_slot_faces_board_edge"] = bool(faces_edge)
res["connector_board_mm3"] = round(inter(conn, board), 6)
res["connector_sensor_mm3"] = round(inter(conn, sensor), 6)
res["connector_lens_mm3"] = round(inter(conn, lens), 6)
res["connector_to_sensor_min_gap_mm"] = round(gap(conn, sensor), 3)

# --- passives as simple boxes (no 3D models in the project): (x, kicad y, w, d, h)
SIZE = {  # root spec: (w, d, h) at rot 0
    "R1": (1.6, 0.8, 0.55),
    "C3": (1.6, 0.8, 1.0),
    "C4": (1.6, 0.8, 1.0),
    "C5": (1.6, 0.8, 1.0),
    "C7": (1.6, 0.8, 1.0),
    "C8": (1.6, 0.8, 1.0),
    "C9": (1.6, 0.8, 1.0),
    "C2": (1.6, 0.8, 1.0),
    "C6": (2.0, 1.25, 1.45),
    "C1": (2.0, 1.25, 1.45),
    "U2": (2.9, 1.6, 1.3),
}
if "sizes" in spec:
    SIZE = {k: tuple(v) for k, v in spec["sizes"].items()}
unsized = sorted(
    r
    for r in rel
    if r not in SIZE and r not in ("U1", "J2") and not r.startswith("H")
)
res["unsized_parts"] = unsized
parts = {}
for ref_, (w, d, h) in SIZE.items():
    if ref_ not in rel:
        continue
    x, y, rot = rel[ref_]
    if round(rot) % 180 == 90:
        w, d = d, w
    parts[ref_] = (x, y, w, d, h)


def pbox(ref_):
    # sensor-side parts stand on the board top (z 0); ball-side parts hang below the board bottom (z -thick)
    x, ky, w, d, h = parts[ref_]
    return box(x, -ky, -thick - h if ref_ in back else 0, w, d, h)


res["ball_side_parts"] = sorted(back)
bad = {}
for ref_, (x, ky, w, d, h) in parts.items():
    b = pbox(ref_)
    iv = {
        "sensor": inter(b, sensor),
        "lens": inter(b, lens),
        "connector": inter(b, conn),
    }
    if any(v > 0 for v in iv.values()):
        bad[ref_] = iv
res["passive_box_interference"] = bad
res["passive_min_gap_to_sensor_mm"] = round(
    min(gap(pbox(r), sensor) for r in parts), 3
)
res["passive_min_gap_to_lens_mm"] = round(
    min(gap(pbox(r), lens) for r in parts), 3
)
if back:
    res["ball_side_min_gap_to_sensor_mm"] = round(
        min(gap(pbox(r), sensor) for r in back if r in parts), 3
    )
    res["ball_side_min_gap_to_lens_mm"] = round(
        min(gap(pbox(r), lens) for r in back if r in parts), 3
    )
    res["ball_side_min_gap_to_connector_mm"] = round(
        min(gap(pbox(r), conn) for r in back if r in parts), 3
    )

# --- FFC path: 4.5 wide x 0.3 thick, from inside the connector to 10 mm past the mouth, contact plane z 0.35..0.65.
# Built in the cable frame (cable along +Y), then rotated to the world.
mouth = cbc.ymax
ffc = at_cable(
    box(0, mouth + 5.0 - 1.5, 0.35, 4.5, 10.0 + 3.0, 0.3)
)  # starts 1.5 mm inside the mouth (exposed length)
keepout = at_cable(
    box(0, mouth + 1.25, -1.6, 5.1, 2.5, 7.6)
)  # z -1.6..6: also catches board material under the cable tail
res["ffc_vs_board_mm3"] = round(inter(ffc, board), 6)
res["ffc_vs_sensor_mm3"] = round(inter(ffc, sensor), 6)
res["ffc_vs_lens_mm3"] = round(inter(ffc, lens), 6)
res["keepout_vs_board_mm3"] = round(inter(keepout, board), 6)
res["keepout_vs_all_parts_mm3"] = round(
    sum(inter(keepout, pbox(r)) for r in parts), 6
)
res["mouth_xy_cad"] = [round(J[0] + dx * mouth, 3), round(J[1] + dy * mouth, 3)]

# --- actuator swing: back flip lid hinged at the rear top edge, 5.8 wide x 3.8 long x 0.5 thick (assumed from the
# connector body; the Hirose drawing gives no lid swing). Rear = -Y of the cable frame.
hinge_y, hinge_z = cbc.ymin, cbc.zmax


def lid(angle_deg):
    # closed: lid lies on top, from hinge toward the cable (+Y of the cable frame). Rotate about the X axis through the hinge, toward the rear.
    l = cq.Workplane().box(5.8, 3.8, 0.5, centered=(True, False, False))
    return at_cable(
        l.rotate((0, 0, 0), (1, 0, 0), angle_deg).translate(
            (0, hinge_y, hinge_z)
        )
    )


swing = {}
for limit in (100, 180):
    vols = {"sensor": 0.0, "lens": 0.0, "board": 0.0}
    mn = 1e9
    for a in range(0, limit + 1, 5):
        L = lid(a)
        vols["sensor"] += inter(L, sensor)
        vols["lens"] += inter(L, lens)
        vols["board"] += inter(L, board)
        mn = min(mn, gap(L, sensor))
    swing[f"to_{limit}deg"] = {
        "overlap_mm3": {k: round(v, 6) for k, v in vols.items()},
        "min_gap_to_sensor_mm": round(mn, 3),
    }
res["actuator_swing"] = swing

# --- merged STEP for viewing: board + sensor + lens + connector + placeholder boxes for passives (+ closed and 90 deg lid)
asm = cq.Assembly(name="breakout-fit")
asm.add(board, name="board", color=cq.Color(0.1, 0.5, 0.2))
asm.add(sensor, name="U1_sensor", color=cq.Color(0.2, 0.2, 0.2))
asm.add(lens, name="LM18_lens", color=cq.Color(0.7, 0.8, 0.9, 0.6))
asm.add(conn, name="J2_hirose", color=cq.Color(0.8, 0.7, 0.2))
for ref_ in parts:
    asm.add(pbox(ref_), name=ref_ + "_box")
asm.add(lid(90), name="actuator_open_90deg", color=cq.Color(1, 0, 0, 0.4))
asm.add(ffc, name="ffc_path", color=cq.Color(1, 0.5, 0, 0.5))
asm.save(args.assembly_out)

# --- hard failures
allowed = spec.get(
    "keepout_vs_board_allowed_mm3", 1.57
)  # v0.3: 0.2 mm board lip past the mouth, 5.1 x 0.2 x 1.53 = 1.56 mm3
fail = [
    k
    for k, v in res.items()
    if k.endswith("_mm3")
    and k != "keepout_vs_board_mm3"
    and (
        v is None
        or (isinstance(v, float) and math.isnan(v))
        or (isinstance(v, (int, float)) and v > 0)
    )
]
if not res["keepout_vs_board_mm3"] <= allowed:  # a NaN also fails here
    fail.append("keepout_vs_board_mm3")
if res["passive_box_interference"]:
    fail.append("passive_box_interference")
if res["slot_max_diff_mm"]:
    fail.append("slot_max_diff_mm")
if not res["connector_slot_faces_board_edge"]:
    fail.append("connector_slot_faces_board_edge")
if res["unsized_parts"]:
    fail.append("unsized_parts")
res["failures"] = fail
print(json.dumps(res, indent=1))
print(
    "fit check:",
    "FAIL " + ", ".join(fail) if fail else "ok, no interference",
    file=sys.stderr,
)
sys.exit(1 if fail else 0)
