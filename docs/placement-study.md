# Placement study: minimum XY for the PMW3610 pod

Everything here was measured on boards written to `cad/placement/<name>/<name>.kicad_pcb` and checked with `kicad-cli` 10.0.9
(`pcb drc --refill-zones`). Tools and re-run notes: `cad/placement/README.md`. Per-board numbers: `cad/placement/summary.json`.

Study rules (the same for every board): 2 layers, 1.6 mm; clearance 0.15 mm; copper to board edge and slot edge 0.30 mm; tracks 0.15 to 0.5 mm;
vias 0.6/0.3 mm; B.Cu has a GND pour, filled by DRC; parts and tracks follow the pod netlist (`pod.kicad_sch` netlist, GND by pour and vias);
CP, CN and VCP use 0.5 mm tracks (the PMW3610 datasheet asks for more than 20 mil and less than 5 mm). Silk-screen checks are switched off.
The U1 courtyard is tightened from +/-6.5 mm to +/-6.2 mm in Y (see "Handoff").

## 6.1 Area definition and floor

- **Area** = polygon area of the outer Edge.Cuts loop minus the slot rectangle (16.96 x 8.60 = 145.86 mm2). The tool reads both back from the written
  `.kicad_pcb` (`area_from_file` in `cad/placement/build.py`). The bounding box (width x height) is reported as well.
- **Absolute floor** (U1 alone, no routing room): X = slot 16.96 + 2 x 0.5 mm web = 17.96; Y = pad rings 11.95 + 2 x 0.30 edge = 12.55 (the slot is only 8.60 tall).
  Area = 17.96 x 12.55 - 145.86 = **79.5 mm2**. This cannot be built: a pad on the outer row has only 0.3 mm of board beyond it, so no track can leave it.
- **Routing floor** actually needed around the sensor (measured, winner A): outline rectangle X -9.01 to 9.95 (webs of 1.0 mm each side of the slot),
  Y -6.9 to +5.9 (pad ring plus about 0.9 mm on the outer sides). Area = 18.96 x 12.8 - 145.86 = **96.8 mm2**. The webs hold the nets that must go from the
  top pad row to the bottom pad row around the slot (+VCSEL, one supply, and the GND tie), and each web needs 0.30 + track + 0.30 mm.
- The rest of every board is parts and their connection room.

## 6.2 Candidates

All candidates use the same electrical core: U1, U2, J2 (Hirose), C1 to C9, R1. The header, VDDIO jumper, reset jumper, test points and C10 are not in the core
(Task-6.4 measures them separately; with JP1 and JP2 absent VDDIO joins VIN and pin 8 joins nRESET). Every footprint is on F.Cu: **0 parts on the ball side**
(checked by counting footprint layers in each file).

| Cand | Connector | Regulator U2 + C1 + C8 | Other caps | Idea |
|---|---|---|---|---|
| A | above the top pad row, cable leaves up (J2 rot 0, x -2.0, y -9.8) | below the bottom pad row | two rows below the bottom pad row; R1, C3 beside the connector | everything beyond the rows, connector near the host-signal pads |
| G | as A | below the bottom pad row at the right end | one row below; C5 above the top row | A with the regulator pushed to the corner and C5 near +VCSEL pin 1 |
| D | as A | on a wing right of the slot (beside the sensor) | as A | regulator beside the sensor |
| B | on a wing right of the slot (cable leaves +X) | same wing | thin bands above and below | connector beside the sensor |

Outline for each: the union of an escape floor around U1 plus one rectangle per group of parts, shrunk edge by edge in steps of 0.5, 0.25, 0.1 mm while the board stays fully
routed and DRC clean (`cad/placement/shrink.py`; log in `cad/placement/logs/`).

## 6.3 Results

Measured from the written files. "Unrouted" is the number of connections the router could not make; DRC is `kicad-cli pcb drc`, all severities.

| Cand | Polygon area (excl. slot) | Bounding box | Parts F / B | Tracks / vias | Unrouted | DRC errors | DRC warnings | Cable keep-out | Valid |
|---|---|---|---|---|---|---|---|---|---|
| **A** | **247.22 mm2** | 19.35 x 23.35 | 13 / 0 | 278 / 28 | 0 | 0 | 7 hole-to-hole, 7 mask bridge | clear | **yes** |
| G | 269.89 mm2 | 20.95 x 22.00 | 13 / 0 | 337 / 27 | 0 | 0 | 10 hole-to-hole, 7 mask bridge | clear | yes |
| D | 269.86 mm2 | 23.25 x 21.75 | 13 / 0 | 416 / 27 | 0 | 0 | 12 hole-to-hole, 7 mask bridge | clear | yes |
| B | 293.71 mm2 | 24.20 x 20.20 | 13 / 0 | 374 / 16 | **14** | 1 | 10 hole-to-hole, 7 mask bridge | clear | **no** |

- **Cable keep-out** (Task-3.2): a rectangle 5.1 mm wide (FFC 4.5 + 0.3 each side) and 2.5 mm deep (the stiffener) in front of the housing, drawn on Dwgs.User in each board.
  In A, G and D the connector front sits at the top board edge, so the keep-out is almost entirely off the board; **correction from Task-8 (`docs/fit-report.md` note 1): the final board edge runs 0.225 mm past the connector mouth, so a 0.225 mm strip of board lies under the first part of the keep-out (1.756 mm3 of board, 0.225 x 5.1 x 1.53 mm).** The cable runs above the board there and no part or pad is in the strip. No part courtyard or pad intersects the keep-out in any candidate (the tool checks this).
- **Mask-bridge warnings** come from the Hirose footprint (0.3 mm pads at 0.5 mm pitch, mask margin 0.102 mm); they are the same in every board. **Hole-to-hole warnings** are
  via drills closer than 0.25 mm edge to edge; Task-7 should space the vias, or accept it with the fabricator.
- **B** was tried with a taller escape floor (+/-8.8 mm) and a regulator on the wing. The router could not connect it: 14 connections open (several GND via sites, MOTION, SDIO, SCLK),
  one clearance error. The five top-row signals have to run around the slot corner inside a strip that holds only a few tracks, so this layout needs more room than the others. It is
  reported as not valid; its area is therefore not a result.
- **Choice: A**, the smallest valid candidate by 22.6 mm2 (8.4 %) over G and D, which are equal within 0.03 mm2.
  (Why A wins: the top pad row carries the five host signals, so a connector right above it needs short fans of tracks; D and G add either a wing or a corner extension to the outline.)

Picture of each board: `cad/placement/<name>/<name>.png` (F.Cu and B.Cu tracks, courtyards, outline).

## 6.4 Header, VDDIO selector jumper, reset jumper (and two more)

Method: each optional part was added to A. Two measures:

1. **Placement-only** (`P_*` boards): parts placed with the courtyard check and DRC clean, outline shrunk again, no routing. Compared with the same procedure on A alone (`P_base`, 231.59 mm2).
2. **Routed** (`A_*` boards): the same boards fully routed and DRC clean, compared with A (247.22 mm2). Only the variants the router could finish are listed.

| Feature | Parts added | Placement-only area | Delta vs P_base | Routed area | Delta vs A | Note |
|---|---|---|---|---|---|---|
| none (A) | - | 231.59 | 0 | 247.22 | 0 | |
| Reset jumper JP2 | SJ2 (3.3 x 2.5 courtyard) | 231.77 | **+0.18 (+0.1 %)** | 248.19 | **+0.97 (+0.4 %)** | fits in free outline space beside R1, C3 |
| VDDIO selector JP1 | SJ3 (4.6 x 2.5) | 233.80 | **+2.21 (+1.0 %)** | not routable in this tool | n/a | adds the +1V8 net to the top side: a fourth net crossing the slot webs; at +1.8 mm per web the router still failed (unrouted VIN, clearance errors). Estimated routed cost: one more 0.8 mm web x 13.8 mm = about +11 mm2 |
| Header J1 (1x7, 2.54 mm) | 17.8 x 3.6 mm header | 311.41 | **+79.82 (+34.5 %)** | not routable in this tool | n/a | best placement was a vertical strip on a left wing; five signals would have to run the length of the board edge |
| Test points TP1 to TP3 (D1.5) | 3 pads | 263.37 | **+31.78 (+13.7 %)** | 277.24 | **+30.02 (+12.1 %)** | each pad has a 2.5 mm diameter courtyard in the KiCad TestPoint_Pad_D1.5mm footprint |
| C10 (DNP) | 1 x 0603 | 237.28 | **+5.69 (+2.5 %)** | 252.83 | **+5.61 (+2.3 %)** | only a placeholder for regulators with a bypass pin; TLV74318 pin 4 is NC |

**Decision** (Task-7 applies it to the schematic):

- **Remove the header J1.** It adds a third of the board for a second connection that the pod interface does not define.
- **Remove the VDDIO selector JP1 and fix VDDIO to VIN.** Pod interface: VIN 3.0 to 3.3 V with VDDIO tied to it; the 1.8 V option is not supported (`docs/interface.md`).
  Cost avoided: at least 2.2 mm2 and one more slot-web crossing.
- **Keep the reset jumper JP2.** It costs 0.97 mm2 (0.4 %) and keeps pin 8 isolated from the sensor by default, as in SideraKB; close it only on a cable that uses reset.
- **Remove the test points TP1 to TP3** (30 mm2, 12 %). Probing is still possible on the 0603 capacitor pads (GND on C-pads, VIN on C8, +1V8 on C1) and on the connector pads.
- **Remove C10** (5.6 mm2, 2.3 %): the TLV74318 has no use for it.
- The mounting holes H1 to H4 were already dropped in Task-5.

Result: the final circuit differs from SideraKB by the connector (Hirose with shield pads), and by J1, JP1, TP1 to TP3, C10 and H1 to H4 removed; VDDIO is merged with VIN.
The handoff board with this decision is **`cad/placement/A_jp2/A_jp2.kicad_pcb`: 248.19 mm2, bounding box 19.35 x 23.45 mm**, fully routed, DRC clean. The released `pod.kicad_pcb` has the same parts and tracks but a cleaned outline (Task-16: the 0.05, 0.1 and 0.2 mm jogs left by the shrink tool are removed; area 251.16 mm2, same bounding box).
Not all of the "all optional parts kept" case could be measured as one board (the five features together could not be placed without moving parts); the column sums are 0.18 + 2.21 + 79.82 + 31.78 + 5.69 = 119.7 mm2 placement-only, about +52 % over the core.

## 6.5 Comparison with the badjeff board (context only)

badjeff's board: 15.5 x 30 mm = **465 mm2** (bounding box; the source gives no polygon or slot area).

| Board | Bounding box | Box area | Polygon area (excl. slot) |
|---|---|---|---|
| badjeff | 15.5 x 30.0 | 465 mm2 | not given |
| Pod, winner A | 19.35 x 23.35 | 451.8 mm2 (-2.8 %) | 247.2 mm2 |
| Pod, A with JP2 (handoff) | 19.35 x 23.45 | 453.7 mm2 (-2.4 %) | 248.2 mm2 |

Like for like (box area) the pod is only 2 to 3 % smaller. The polygon area is 47 % below badjeff's box, but part of that is the slot, which a box area counts and a polygon area does not,
so it is not a fair saving. The box is square-ish (19 x 23) instead of 15.5 x 30; the notch in the outline (top band narrower than the floor) is empty space inside the box that a host design can use.

## Handoff to Task-7 and caveats

- Start from `cad/placement/A_jp2/A_jp2.kicad_pcb` (parts, outline, routed tracks) or from the part coordinates in it. The list (U1 origin, KiCad Y down, mm; J2 rot 0, cable up):
  U1 (0, 0); J2 (-2.0, -9.8); R1 (-7.4, -7.0); C3 (-7.4, -8.6); JP2 (-7.2, -10.8); C6 (-7.15, 7.3); C7 (-3.9, 7.1); C4 (-0.75, 7.1); C2 (2.5, 7.1); C9 (5.5, 7.1);
  C5 (-4.6, 9.15); C8 (-1.5, 9.0); C1 (1.8, 9.1); U2 (6.2, 9.9).
- **U1 courtyard**: `lib/PMW3610_pod.kicad_mod` has +/-6.5 mm in Y; the study used +/-6.2 mm (pad ring at 5.975). Without this change, the sensor courtyard overlaps the rows of capacitors
  and Task-7's DRC will report courtyard errors. Change the `F.CrtYd` rectangle in the footprint and in `lib/pod.pretty/`.
- The boards are produced by a custom grid router, not by KiCad. They are valid for KiCad DRC but are not tidy: tracks use 45 degree runs on a 0.05 mm grid; VIN and +VCSEL take long paths (43 mm and 32 mm of track in A_jp2) around the slot webs. Task-7
  is free to reroute; what it can rely on is the placement, the outline, the web widths (1.0 mm) and the fact that a complete route exists.
- Three nets have to cross from the top pad row to the bottom row around the slot (+VCSEL, GND, and either VIN or +1V8); with the VDDIO jumper gone, only VIN and +VCSEL use tracks and GND uses the B.Cu pour (the pour must be tied with a track or the web, as in the study boards).
- The slot is 0.3 mm from every track and pad by the study rule; the webs next to the slot are 1.0 mm wide.
- Not verified in this study (Task-8 later checked them in `docs/fit-report.md`): lens and housing clearance for parts near the slot, and the actuator swing behind J2 (the rear of the connector courtyard is 1.55 mm from the sensor courtyard). Task-8 result: the actuator lid clears the sensor up to a 100 degree opening (1.93 mm gap), but **a fully flat 180 degree swing toward the sensor would touch the sensor body (0.857 mm3 overlap)**; the lid shape there is an assumption. Not verified: real assembly rules of the fabricator (Task-7.2).
