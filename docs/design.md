# Design notes

This file is for people who change the board. It records where the design came from, what differs from the source, and the numbers behind each decision. For pins and cables, read `interface.md`. For ordering and assembly, read `assembly.md`.

## Origin and license

- The circuit comes from SideraKB `pmw3610-pcb`, Rev 2.1, pinned to commit `02658835a74cb683d0237ab21a1538de79452a9e`. See <https://github.com/siderakb/pmw3610-pcb>.
- The license is CERN-OHL-P-2.0 (permissive). Keep the copyright notice and state that this board derives from SideraKB. No share-alike duty applies.
- `cad/sidera-netlist.txt` is the exported netlist and BOM of that commit. It is the reference for the netlist check.

## Changes from SideraKB

`cad/netlist_diff.py` compares the schematic netlist with the reference by pin members. It reports 0 unlisted differences. Run it as shown in the README.

| Change | Reason |
|---|---|
| J2 is a Hirose FH34SRJ-8S-0.5SH(50). Its shield pads S1 and S2 join GND. | The chosen connector. See `interface.md`. |
| J1 (1x7 header) removed | Cost +79.8 mm2 in the v0.1 study, for a second connection that the interface does not define. |
| JP1 (VDDIO selector) removed. VDDIO joins VIN. | Only 3.3 V logic is supported. The jumper cost 2.2 mm2 and one more crossing of the slot web. |
| JP2 (reset jumper) removed. Cable pin 8 joins nRESET. | The v0.2 layout has no room for it. See "Reset jumper" below. |
| TP1 to TP3 removed | Cost +30 mm2. Probe on the capacitor and connector pads instead. |
| C10 removed | TLV74318 pin 4 is not connected. |
| H1 to H4 (M3 holes) replaced by two M2 holes | The new holes exist only on the PCB. They have no schematic symbol. |
| Capacitor part numbers, and the C6 dielectric | See "Capacitors". |
| U1 footprint is the datasheet footprint (1.10 mm pads, 0.70 mm drill) | SideraKB used 1.25 mm pads and a 0.75 mm drill. |

The ERC result is 0 errors and 0 warnings. The DRC result is 0 violations and 0 unconnected nets, with the board matched to the schematic.

## Parts

| Ref | Value | Package | Function |
|---|---|---|---|
| U1 | PMW3610DM-SUDU | 16-pin through-hole | Laser sensor. VDD 1.7 to 2.1 V, VDDIO 1.7 to 3.3 V. |
| U2 | TLV74318PDBVR | SOT-23-5 | 1.8 V regulator for U1 VDD. EN is tied to IN. |
| J2 | FH34SRJ-8S-0.5SH(50) | FFC, 0.5 mm | Cable to the host. |
| C1 | 3.3 uF | 0805 | Bulk on +1V8. |
| C2 | 100 nF | 0603 | U1 VDD bypass. |
| C3 | 100 nF | 0603 | U1 VDDIO bypass. |
| C4 | 100 nF | 0603 | Charge pump flying cap between CP and CN. |
| C5 | 10 nF | 0603 | +VCSEL bypass. |
| C6 | 10 uF | 0805 | Charge pump output (VCP) reservoir. |
| C7 | 10 nF | 0603 | VCP high-frequency bypass. |
| C8 | 1 uF | 0603 | U2 input bypass. |
| C9 | 1 uF | 0603 | +1V8 bypass near U1. |
| R1 | 10k | 0603 | nRESET pull-up. The sensor also has an internal pull-up. |

Policy: no passive is smaller than 0603. C1 and C6 stay 0805 because a 0603 part of that value loses too much capacitance at bias.

The datasheet gives no external capacitor values in its text. The values come from SideraKB and from the PixArt reference circuit (datasheet Fig. 6).

## Capacitors

**Requirements**
- The PMW3610 Fig. 6 asks for X7R, 10 % parts rated 6.3 V to 16 V on C4, C6 and C7.
- The datasheet gives nominal values and no minimum. I assumed that the effective capacitance after DC bias and tolerance must stay at 50 % or more of nominal. PixArt does not state this floor.
- The TI TLV743P datasheet asks for an output capacitor of at least 1 uF and an input capacitor of 0.1 to 1 uF. Both must be X5R or X7R.
- The layout note asks for CN, CP and VCP traces shorter than 5 mm and wider than 20 mil.

**Working voltages used:** VIN 3.3 V, +1V8 up to 2.1 V, VDDIO 3.3 V, CP to CN 2.1 V, and VCP and +VCSEL up to 4.2 V. The VCP bound is my estimate (2 x 2.1 V). PixArt gives no VCP voltage. Only C6 is sensitive to this number. At 5 V it would keep 49.7 % before tolerance.

**Results.** The curves are Samsung typical data (25 C, 1 kHz). "After tolerance" multiplies by 0.9.

| Ref | Part | Dielectric, rated V | Nominal | Working V | Change at bias | After tolerance | Need | Result |
|---|---|---|---|---|---|---|---|---|
| C1 | CL21B335KPFNNN | X7R, 10 V | 3.3 uF | 2.1 V | -0.2 % | 2.96 uF | 1.65 uF | pass |
| C2 | CL10B104KB8NNN | X7R, 50 V | 100 nF | 2.1 V | +1.1 % | 91 nF | 50 nF | pass |
| C3 | CL10B104KB8NNN | X7R, 50 V | 100 nF | 3.3 V | +1.1 % | 91 nF | 50 nF | pass |
| C4 | CL10B104KB8NNN | X7R, 50 V | 100 nF | 2.1 V | +1.1 % | 91 nF | 50 nF | pass |
| C5 | CL10B103KB8NNN | X7R, 50 V | 10 nF | 4.2 V | +1.0 % | 9.1 nF | 5 nF | pass |
| C6 | CL21B106KOQNNN | X7R, 16 V | 10 uF | 4.2 V | -40.2 % | 5.38 uF | 5 uF | pass, thin margin |
| C7 | CL10B103KB8NNN | X7R, 50 V | 10 nF | 4.2 V | +1.0 % | 9.1 nF | 5 nF | pass |
| C8 | CL10A105KB8NNN | X5R, 50 V | 1 uF | 3.3 V | -18.4 % | 0.73 uF | 0.1 to 1 uF | pass |
| C9 | CL10A105KB8NNN | X5R, 50 V | 1 uF | 2.1 V | -7.2 % | 0.84 uF | part of 1 uF total | pass |

- The orderable parts add a packaging letter: `...NNNC` for 0603 and `...NNNE` for 0805.
- `lib/bias-curves/<part>.json` stores each curve. The files hold the change in percent against DC volts. Read the value at the working voltage from the file.
- The rail totals after tolerance are 3.89 uF on +1V8 (C1 + C2 + C9) and 0.73 uF on VIN. Both meet the TI guidance.
- C6 keeps 54 % of nominal. If the sensor misbehaves, change C6 first and add a second 10 uF in parallel.
- SideraKB used an X5R 25 V part for C6. Its bias loss at 4.2 V is 41.8 %, so the margin is the same. The X7R 16 V part matches Fig. 6.
- C4 and C7 are rated 50 V. This is above the 6.3 to 16 V range of Fig. 6 on purpose. The higher rating gives less bias loss.

## Mechanical constraints

**Sources.** The PixArt datasheet (`lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf`, Fig. 5 on page 4) and the LM18-LSI datasheet (`lib/pmw3610/LM18-LSI_datasheet.pdf`, Figs. 1 to 3). The CadQuery model in `lib/pmw3610/` is unofficial. The datasheet figures win where they differ.

**Frame.** The footprint origin is the midpoint of the two pad rows in Y. Pin 1 is at (6.168, -5.35) in KiCad coordinates, with Y pointing down. The origin is 2.988 mm left of the optical centre. In the CAD frame the PCB top is Z = 0, the PCB is 1.6 mm thick, the lens faces down, and CAD Y = -KiCad Y.

| Item | Value | Source |
|---|---|---|
| Pad rows | 2 rows of 8 at Y = -5.35 and +5.35 | Fig. 5 |
| Pad pitch | 1.78 mm. Row 2 shifts 0.89 mm. | Fig. 5 |
| Holes | 16 x 0.70 mm drill with a 1.10 mm pad | Fig. 5 |
| Slot (through cutout) | 16.96 x 8.60 mm. X from -8.012 to 8.948, Y from -4.30 to +4.30. | Fig. 5 |
| Pad copper to slot | 0.50 mm in Y | derived |
| Lens outline | 12.90 x 8.25 mm | LM18 Fig. 1 |
| Lens reference plane | 5.00 mm below the PCB top | CAD, LM18 Fig. 2 |
| Lead tip depth | 1.21 mm below the PCB bottom face | CAD |
| Sensor leads | 0.5 x 0.2 mm | CAD |

**No PCB holes for the lens posts.** The lens locates on the housing base plate, and the posts end in the sensor package. Evidence:
1. Fig. 5 of the PMW3610 shows only the 16 pin holes and one cutout.
2. LM18-LSI Fig. 1 puts the posts on the sensor side, 0.95 to 2.70 mm above the PCB top. A hole in the PCB would catch nothing.
3. LM18-LSI Fig. 2 shows the lens passing through the cutout from the base plate.
4. LM18-LSI Fig. 3 shows a customer base plate that carries the locating features.

The remaining risk is the mating geometry inside the sensor package. PixArt does not publish it.

**The board does not depend on the ball size.** Window A runs from the ball surface to the lens reference plane. It is 2.2 to 2.6 mm, typical 2.40 mm (LM18 Fig. 2). So the navigation surface is 7.2 to 7.6 mm below the PCB top. The housing must set this gap. Any ball works if the closest ball surface point lies in that window.

**Footprint check.** The footprint comes from `lib/pmw3610/PMW3610DM-SUDU.kicad_mod`. Five edits were made: the footprint name, the description, a 6.2 mm courtyard in Y (instead of 6.5 mm), a lens outline on Dwgs.User, and the two STEP model references. `cad/fit-check.py` compares the slot and the 16 pin holes with the PixArt reference model. Both differ by 0.000 mm.

## Layout

| Item | Value |
|---|---|
| Outline | Rectangle 18.75 x 20.78 mm with 1.0 mm corner radius |
| Net area (outline minus the slot) | 242.9 mm2 |
| Box area | 389.6 mm2 |
| Sides | Two layers, 1.6 mm. All parts on the sensor side. |
| Mounting | Two M2 holes (2.2 mm, non-plated), top right and bottom left |
| Position | Outline centre at the centre of the A5 sheet (105, 74) |
| Rules | 0.15 mm clearance, 0.3 mm copper to edge |

The badjeff PMW3610 board is 15.5 x 30 mm (465 mm2 box). It has a different circuit and connector. The box of this board is 16 % smaller. That is context only.

**Placement.** The top strip holds, from left to right, C3 over R1, the connector J2, the regulator U2, C8 and a mounting hole. The bottom strip holds one row under the pad row: a mounting hole, C7, C6, C5, C4, C9, C2 and C1. Each decoupling cap sits near the sensor pad it serves. Nothing sits on the ball side.

**Slot webs.** The end walls beside the slot are 0.8 mm wide. They carry the +1V8 and +VCSEL tracks and a ground strip from the top strip to the bottom strip.

**Connector direction.** The Hirose model has the cable slot on the side of its hold-down tabs. The signal tails are on the other side. J2 sits at rotation 180 degrees, so the slot faces the top board edge and the tails face the sensor. The v0.1 board had it the other way round. The fit check now probes the model and reports the slot direction. A control run on the old board gave "faces the sensor".

**Corner radius.** 1.0 mm is an assumption. A radius of 1.5 mm also passes DRC. A radius of 2.0 mm fails, because the C3 pad is too close to the arc.

**Reset jumper.** The v0.1 study measured JP2 at +0.97 mm2 in a different layout. In v0.2 I removed JP2 because I estimated a cost of about 30 mm2. That estimate came from the courtyard width. I did not route a v0.2 layout with the jumper. To restore it, add JP2 between nRESET and J2 pin 8 in the schematic, then place the top strip again.

**Smallest board.** A sweep in steps of 0.05 mm found the smallest clean outline. One step narrower or shorter left one net open or one DRC error. The sweep ran with the 1.25 mm pads. The 1.10 mm pads give the router a little more room, and I did not re-run the sweep.

**How it was made.** A script placed the parts and Freerouting 2.6.0 routed the board. A second script rounded the corners. The scripts are not in the repo. Edit the board in KiCad.

## 3D fit check

Run `cad/fit-check.py` as shown in the README. The script reads every part position from the board file. It uses the project STEP files for U1, the lens and J2. It uses boxes for the passives and U2. The check ran on 2026-12-23.

| Check | Result |
|---|---|
| Slot and 16 pin holes against the PixArt reference model | 0.000 mm difference |
| Mounting holes | Two openings of 2.2 mm, no other openings |
| Cable slot direction | Opens toward the top board edge (outward) |
| Sensor and lens, lens and board, sensor and board | 0 mm3 |
| Connector and board, sensor or lens | 0 mm3. The gap to the sensor is 1.10 mm. |
| Passive and U2 boxes against sensor, lens and connector | 0 mm3. Closest to the sensor: 1.17 mm. To the lens: 2.67 mm. |
| FFC path against board, sensor and lens | 0 mm3 |
| Actuator swing 0 to 100 degrees | 0 mm3. Closest approach to the sensor: 0.60 mm. |
| Actuator swing to 180 degrees | 3.015 mm3 against the sensor |

**Limits**
1. The board edge runs 0.2 mm past the connector mouth. A 0.2 mm strip of board lies under the cable tail (1.561 mm3). The cable runs above it at Z 0.35 to 0.65. No part or pad sits in the strip. The 0.3 mm copper-to-edge rule for the hold-down pads sets it.
2. The actuator lid shape is an assumption. The Hirose drawing gives no opened shape. The lid is a 5.8 x 3.8 x 0.5 mm plate hinged at the rear top edge. A fully flat swing would touch the sensor. Open the actuator no more than vertical.
3. The passives are boxes in the check. KiCad shows the stock 3D models.
4. The sensor and lens models are the unofficial CadQuery model. Their contact geometry is provisional. The sensor and lens overlap by 0 mm3.

## Open items

- Nobody has built a prototype.
- The host connector orientation is not fixed. Check the cable pin mapping when you place the host connector. See `interface.md`.
- The stock numbers in `fab/bom.csv` are from 2026-12-23. C1 was out of stock and is now the TDK C2012X7R1C335KT000N (3.3 uF X7R, 16 V). U1 had no stock at JLCPCB and no alternative part.
- The saved PCB file does not store the ground pour as filled. Run DRC with `--refill-zones` and export Gerbers with `--check-zones`.
- Check the annular ring of the 1.10 mm pad on a 0.70 mm drill (0.20 mm) against the rules of your fabricator.
