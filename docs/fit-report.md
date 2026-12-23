# 3D fit report (Task-8)

Script: `cad/fit-check.py`. Raw numbers: `cad/fit/fit-result.json`. Merged STEP for viewing: `cad/fit/pod-fit-assembly.step`
(board, sensor, lens, Hirose connector, passive boxes, the 90 degree actuator lid and the FFC path).
Board STEP: `kicad-cli pcb export step pod.kicad_pcb --board-only --no-dnp -o cad/fit/pod-board.step`.
Run: `uv run --offline --no-project --python 3.12 --with cadquery==2.8.0 python -I cad/fit-check.py > cad/fit/fit-result.json`.

Frame: the CadQuery model frame (PCB top Z = 0, Y up = -KiCad Y). The KiCad export keeps X, flips Y, and holds only the 1.53 mm dielectric (no copper or mask), so the board is shifted down by 1.53 mm.
Volumes are exact OpenCascade boolean intersections.

## 8.1 Assembly

| Part | Source | Placement |
|---|---|---|
| Board | KiCad STEP export of `pod.kicad_pcb` | as exported |
| Sensor PMW3610DM-SUDU | `lib/pmw3610/PMW3610DM-SUDU.step` | U1 at the footprint origin, rot 0 (the model frame is the footprint frame) |
| Lens LM18-LSI | `lib/pmw3610/LM18-LSI.step` | same origin |
| Connector FH34SRJ | `lib/hirose_fh34/FH34SRJ-8S-0.5SH_50_.step` | KiCad (-2.0, -9.8), rot 0 -> CAD (-2.0, +9.8), seated on the board top |
| Passives, U2 | none in the project (KiCad 3D library not found) | simple boxes at their pad centres: 0603 1.6 x 0.8 x 1.0, 0805 2.0 x 1.25 x 1.45, R1 0.55 high, SOT-23-5 2.9 x 1.6 x 1.3 |

## 8.2 Results

| Check | Result |
|---|---|
| Slot vs `PMW3610-PCB-reference.step` (mid-thickness slice) | board slot X -8.012 to 8.948, Y +/-4.300; reference slot the same; **max difference 0.000 mm** |
| 16 pin holes vs reference | 16 of 16; **max position difference 0.000 mm**; no other holes of 0.6 mm or more |
| Sensor / lens overlap | **0 mm3** (the provisional overlap is not present in this model pair; the limit was 0.015 mm3) |
| Lens / board | **0 mm3** (the lens passes through the slot) |
| Sensor / board | **0 mm3** (leads sit in their holes) |
| Connector / board, sensor, lens | **0 mm3**; connector to sensor gap **2.45 mm** |
| Passive and U2 boxes / sensor, lens, connector | **0 mm3**; closest to sensor 1.15 mm, to lens 2.75 mm |
| FFC path (4.5 x 0.3 mm strip at Z 0.35 to 0.65, leaving the connector mouth toward +Y) / board, sensor, lens | **0 mm3** |
| Cable keep-out (5.1 x 2.5 mm in front of the mouth, all heights) / parts | **0 mm3** |
| Cable keep-out / board | **1.756 mm3**: see note 1 |
| Actuator lid swing 0 to 100 degrees / sensor, lens, board | **0 mm3**; closest approach to the sensor 1.93 mm |
| Actuator lid swing 0 to 180 degrees (upper bound) / sensor | **0.857 mm3**: see note 2 |

New interference (excluding the notes below): **0 mm3**.

## Notes and limits

1. **Board ledge under the cable.** After the Task-16 outline cleanup the top board edge is at KiCad Y = -11.925 and the connector mouth at -11.700, so a 0.225 mm strip of board lies under the cable tail (0.225 x 5.1 x 1.53 = 1.756 mm3; it was 0.125 mm and 0.975 mm3 before the cleanup). `docs/placement-study.md` first said the keep-out was fully off the board; it is 0.225 mm on it. The cable runs at Z 0.35 to 0.65, above the board top, so this is not a collision, and no part or pad sits in the strip.
2. **Actuator swing is an assumption.** The Hirose drawing in `lib/hirose_fh34/datasheet.pdf` gives no opened-lid shape or angle that I could extract. The lid is modelled as a 5.8 x 3.8 x 0.5 mm plate hinged at the rear top edge of the connector body and swept in 5 degree steps. Up to 100 degrees (past vertical) it clears everything. Fully flat to the rear (180 degrees) it would touch the top of the sensor body by 0.857 mm3 (and 0 gap). Real opening is a back flip of about 90 to 100 degrees (not verified: check the actuator drawing in the Hirose datasheet before relying on it). Open the actuator no more than vertical.
3. **Connector orientation** is inferred, not read from a model transform: the footprints carry no model offsets, so the STEP is placed at the footprint origin with rot 0. Signal pads (footprint Y -1.25) are on the +Y (cable) side. If the Hirose STEP is mirrored relative to its footprint, the connector box moves by under 2 mm in Y; the 2.45 mm gap to the sensor still leaves room, but re-check once a real model offset is added.
4. **Passives are boxes**, not manufacturer models. Their heights are typical values.
5. The sensor and lens models are the unofficial CadQuery model; the lens-to-sensor contact geometry is provisional (`docs/mech-constraints.md`).
6. Sensor leads protrude 1.21 mm below the board (Z -2.81); the lens (Z -5.0 to 2.7) lies in the slot, so the lens passes the leads with 0 mm3 overlap.
