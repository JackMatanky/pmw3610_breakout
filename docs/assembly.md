# Ordering and assembly

The files for the fab are in `fab/`. KiCad 10.0.9 made them.

## Regenerate the fab files

Run `mise run fab` with KiCad closed. It runs the `kicad-cli` exports (Gerbers with `--check-zones`, drill files, placement file) into `.cache/fab/` and copies over only the files that changed apart from their date lines. The commands are in `mise.toml`.

Always use `--check-zones`. The saved PCB file does not store the ground pour as filled. Without the option, the B.Cu pour is empty.

## Files

| File | Content |
|---|---|
| `fab/gerbers/pmw3610_breakout-F_Cu.gtl`, `-B_Cu.gbl` | Two copper layers, 1.6 mm board |
| `fab/gerbers/pmw3610_breakout-F_Mask.gts`, `-B_Mask.gbs` | Solder mask |
| `fab/gerbers/pmw3610_breakout-F_Paste.gtp`, `-B_Paste.gbp` | Paste. B.Paste is empty because all SMD parts are on top. |
| `fab/gerbers/pmw3610_breakout-F_Silkscreen.gto`, `-B_Silkscreen.gbo` | Silkscreen |
| `fab/gerbers/pmw3610_breakout-Edge_Cuts.gm1` | Outline and the 16.96 x 8.60 mm slot |
| `fab/gerbers/pmw3610_breakout-PTH.drl`, `-NPTH.drl` and the two `-drl_map.gbr` files | Drill files. Plated holes: 0.3 mm vias and 0.70 mm sensor pins. Non-plated: two 2.2 mm mounting holes. |
| `fab/gerbers/pmw3610_breakout-job.gbrjob` | Job file |
| `fab/bom.csv` | BOM with manufacturer and supplier numbers |
| `fab/pmw3610_breakout-cpl.csv` | Pick-and-place file, KiCad convention |

Tell the fabricator three things. The slot is a through cutout and the board has an internal cutout. The fab routes it from the Edge.Cuts loop, and no drill file holds it. The two 2.2 mm holes are non-plated. Check the annular ring of the sensor pads (0.20 mm: a 1.10 mm pad on a 0.70 mm drill) against the rules of the fab.

## Fab limits

I read both capability pages on 2026-12-23. Each rule in `pmw3610_breakout.kicad_dru` holds the stricter of the two. The board column is the value on this board.

JLCPCB: <https://jlcpcb.com/capabilities/pcb-capabilities>. PCBWay: <https://www.pcbway.com/capabilities.html>.

| Rule | JLCPCB | PCBWay | In `.kicad_dru` | This board |
|---|---|---|---|---|
| Plated pad annular ring (2 layers, 1 oz) | 0.20 mm (recommended 0.25, absolute minimum 0.18) | 0.15 mm | 0.20 mm | 0.20 mm (1.10 mm pad, 0.70 mm drill). Passes with no margin. |
| Minimum drill | 0.15 mm | 0.15 mm | project 0.3 mm | 0.30 mm vias, 0.70 mm pads, 2.2 mm non-plated |
| Via diameter against hole | 0.1 mm larger than the hole | not stated | project 0.5 mm | 0.6 mm on 0.3 mm |
| Non-plated hole, minimum | 0.50 mm | not stated | | 2.2 mm |
| Non-plated slot, minimum width | 1.0 mm | 0.8 mm | | 8.60 mm |
| Slot with square corners | "Not supported" for rectangular holes and slots without rounded corners | not stated | | The slot has square corners. See the note below. |
| Pad hole-to-hole | 0.45 mm | 16 mil = 0.41 mm | 0.45 mm | passes |
| Via hole-to-hole | 0.2 mm | 11 mil = 0.28 mm | 0.28 mm | passes |
| Plated hole to track | 0.28 mm (recommended 0.35) | not stated | 0.28 mm | passes |
| Non-plated hole to track | 0.2 mm | not stated | project 0.25 mm | passes |
| Copper to routed edge or slot | 0.2 mm | line to edge 0.25 mm (CNC) | project 0.3 mm | passes |
| Track width and spacing, 1 oz | 0.10 / 0.10 mm | 0.10 / 0.10 mm | project 0.15 mm | passes |
| SMD pad to pad, different nets | 0.15 mm | not stated | project clearance 0.15 mm | passes |
| Solder mask web | 0.10 mm (0.13 mm black or white) | 4 mil = 0.10 mm, green | not a DRC rule | 0.10 mm on the Hirose pads: 0.20 mm gap less 0.05 mm margin each side. Use green, red, yellow, blue or purple mask. |
| Stencil | page is script-rendered, not read | page not found, not read | | Hirose recommends 0.1 mm (datasheet page 8) |

The DRC result is 0 violations with these rules, 0 unconnected items and 0 schematic parity issues. I tightened each new rule in a test run and it reported violations, so the rules are active.

**Square slot corners.** The sensor slot (16.96 x 8.60 mm) comes from the PixArt footprint and has square corners in the Gerber. JLCPCB says square-cornered slots are not supported. A router makes a corner radius of the bit size anyway. Ask both fabs in the order remarks to accept the slot as drawn, or round the corners on Edge.Cuts. The fit check against the PixArt reference model used the square slot, so run `mise run fit` after any change.

**Margin.** The 0.20 mm annular ring on the sensor pads meets the JLCPCB limit but not its 0.25 mm recommendation. A 1.20 mm pad on the same drill would give 0.25 mm. That change needs a new footprint and a new route, so I left it.

**Gerber check (2026-12-23).** `mise run fab` output read back (repeat it with `mise run gerber-check`, or `VARIANT=<name> mise run gerber-check`): 2 copper layers (F.Cu L1, B.Cu L2), an Edge.Cuts slot of 16.96 x 8.60 mm inside the outline, and drills of 0.30 mm (9 vias), 0.70 mm (16 sensor pads) and 2.2 mm (2 non-plated holes).

## Variant fab files

The two variant boards have their own fab files: `fab/reduced/` and `fab/ref-values/` (Gerbers, drill files, placement file and `bom.csv`). Make them with `VARIANT=<name> mise run fab`. Both were checked (`VARIANT=<name> mise run check`: DRC, ERC, netlist diff, pin audit, net area, fit check) and exported on 2026-12-24, and nothing was uploaded to any fab website.

**Gerber and drill read-back against the fab limits above (2026-12-24, made with `VARIANT=<name> mise run gerber-check`, which runs `cad/gerber_check.py`):**

| | `reduced` | `ref-values` | Limit |
|---|---|---|---|
| Copper layers | 2 (F.Cu, B.Cu), 1.6 mm | 2, 1.6 mm | 2 layers ordered |
| Outline (Edge.Cuts) | 20.55 x 19.53 mm, 1.0 mm corners, one 2.0 mm corner | 21.20 x 19.53 mm, 1.0 mm corners | none stated |
| Sensor slot | 16.96 x 8.60 mm, square corners | 16.96 x 8.60 mm, square corners | Not-plated slot at least 1.0 mm wide (JLCPCB), 0.8 mm (PCBWay): passes. The square-corner note above still applies. |
| Plated holes | 12 x 0.30 mm (vias), 16 x 0.70 mm (sensor pins) | 20 x 0.30 mm, 16 x 0.70 mm | Minimum drill 0.15 mm: passes. Annular ring 0.20 mm on the sensor pads, as for v0.3. |
| Non-plated holes | 2 x 2.2 mm | 2 x 2.2 mm | Minimum 0.50 mm: passes |
| Hole to board edge (non-plated) | 0.30 mm rule, checked in DRC | same | Not stated by the fabs. The rule is set by the board. |
| Copper to edge and slot, track width and spacing, hole to hole | 0 DRC violations with the stricter of both fab rules | same | see the table above |

The 0402 parts need a 0.1 mm stencil with 1:1 openings, and they are fine for JLCPCB assembly. The layout rules keep 0.5 mm around each 0402 pad edge for hand soldering. U1 is not assembled by the fab.

**Before a JLCPCB assembly upload.** Each variant `bom.csv` and `*-cpl.csv` also lists U1, and the `ref-values` BOM lists the test pads TP4 and TP5. None of these is assembled: U1 is hand-fitted and has 0 stock at LCSC and JLCPCB (C42442560), and the test pads are bare copper. Delete the U1 row from the BOM and the CPL, and the TP row from the BOM, before you upload. The Notes column of those rows says the same.

## Stencil

Use a 0.1 mm stencil. Hirose recommends it (datasheet page 8). The Hirose pads need 0.25 mm openings for the 0.3 mm FFC pads. Keep the openings 1:1 for 0603 and 0805 parts. The through-hole sensor has no paste.

## BOM notes

These notes describe the v0.3 board (`fab/bom.csv`). The variants differ: their BOMs have 10 lines (`reduced`) and 12 lines (`ref-values`, which includes the TP4 and TP5 test pads), and use 0402 passives for C2 to C5, C7 and the 1 uF part, with C1 and C6 in 0805. `ref-values` keeps C8 in 0603. The variant BOMs carry stock dates of 2026-12-24.

- The v0.3 BOM has 9 lines. Each line has a manufacturer part number and an LCSC part number. JLCPCB assembly uses the same numbers.
- In v0.3 no passive is smaller than 0603. C1 and C6 are 0805. The rest are 0603.
- For v0.3 I looked up the LCSC numbers and the stock on 2026-12-23 with the JLCPCB parts search. C1 had 0 stock (`CL21B335KPFNNNE`, C159775). I replaced it with the TDK `C2012X7R1C335KT000N` (C342839, 9837 in stock): the same 3.3 uF X7R in 0805, rated 16 V instead of 10 V. The Samsung bias curve in `lib/bias-curves` does not cover the TDK part. U1 (`PMW3610DM-SUDU`, C42442560) has 0 stock and JLCPCB lists no other PMW3610. U1 is hand-soldered, so it is not part of JLCPCB assembly: buy it from a PixArt distributor.
- The schematic fields `MFR. Part #` and `JLCPCB Part #` carry the same numbers as the BOM.
- The orderable Samsung parts add a packaging letter to the numbers in `design.md`: `...NNNC` for 0603 and `...NNNE` for 0805.
- Capacitor choice and bias derating are in `design.md`.
- The board has no reset jumper. Cable pin 8 goes to nRESET. Leave pin 8 open on the host if you do not need a reset line.

## Hand-assembly check

I checked this against the layout and the fit results in `design.md`. Nobody has built the board. The distances below are for v0.3. In both final variants the fit check gives 1.10 mm as the closest passive to the sensor and 2.60 mm to the lens. Order and method are the same.

- **Hot air.** All SMD parts are on the top side. In v0.3 the closest part to the sensor is 1.17 mm away, and the lens is 2.67 mm from the nearest passive. Use a nozzle of 5 mm or less and keep it away from the sensor if the sensor is already fitted. Better: reflow before the sensor goes in, as in the order below.
- **Soldering U1.** The 16 leads are on the bottom. The slot and the lens sit between the two lead rows, so the bottom side is open for an iron. Nothing is on the bottom side.
- **Order of parts.** Paste and reflow the SMD parts first (U2, J2, C1 to C9, R1). Solder U1 second. Fit the lens third, then the cable. The sensor takes one heat cycle only.
- **Tallest part.** The fit check models C1 and C6 (0805) at 1.45 mm and U2 at 1.3 mm. J2 is 1.0 mm. The lens reference plane is 5.00 mm below the PCB top, so none of these parts touches the lens. In v0.3 the closest passive to the sensor is 1.17 mm away (1.10 mm in the variants).
- **Cable.** Open the actuator no more than vertical. A flat swing touches the sensor (`design.md`, 3D fit check).
- **Hirose pads.** The pitch is 0.5 mm with a 0.2 mm gap and a 0.10 mm mask web. Inspect J2 for bridges under magnification after reflow.

## Assembly order

1. **Reflow the top side.** Print paste with the 0.1 mm stencil. Place U2, the Hirose J2, then C1 to C9 and R1. Reflow once with a lead-free profile. Check the J2 pads for bridges. The pitch is 0.5 mm, the pads are 0.3 mm wide, and the mask margin is 0.05 mm.
2. **Clean** flux residue. Inspect J2 and U2.
3. **Solder U1 by hand.** U1 is a through-hole part. The body sits on the top side. The 16 leads (0.5 x 0.2 mm) pass through 0.70 mm holes and protrude 1.21 mm below the board. Seat the body flat on the top. Solder the leads from the bottom with a fine tip, low temperature and short dwell. Do this after reflow, so that the sensor sees only one heat cycle.
4. **Fit the lens.** The LM18-LSI lens goes in from the ball side through the slot and seats on the sensor. It has no PCB holes. Its reference plane is 5.00 mm below the PCB top. The housing must put the ball surface 2.2 to 2.6 mm below that plane. Fit the lens after the leads are soldered. The CAD model shows no interference between lens and leads.
5. **Fit the cable.** Insert the 0.3 mm FFC with the actuator up. The exposed contacts are 1.5 mm long and the stiffener is 2.5 mm long. Press the actuator down. The cable and pin order are in `interface.md`.
6. **Test.** Check VIN to GND for a short. Then apply 3.3 V to VIN and measure 1.8 V on U2 pin 5. Do this before you connect the host.
