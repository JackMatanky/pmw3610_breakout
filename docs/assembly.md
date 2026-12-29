# Ordering and assembly

The fab files of the base board are in `pmw3610/production/`. The fab files of the small board are in `pmw3610-s/production/`. KiCad 10.0.9 made them.

## Regenerate the fab files

Run `mise run fab` with KiCad closed. It runs the `kicad-cli` exports (Gerbers with `--check-zones`, drill files, placement file) into `.cache/fab/`. It copies over only the files that changed apart from their date lines. Run `BOARD=pmw3610-s mise run fab` for the small board. The commands are in `mise.toml`.

Always use `--check-zones`. The saved PCB file does not store the ground pour as filled. Without the option, the B.Cu pour is empty.

## Files

| File | Content |
|---|---|
| `production/gerbers/pmw3610-F_Cu.gtl`, `-B_Cu.gbl` | Two copper layers, 1.6 mm board |
| `production/gerbers/pmw3610-F_Mask.gts`, `-B_Mask.gbs` | Solder mask |
| `production/gerbers/pmw3610-F_Paste.gtp`, `-B_Paste.gbp` | Paste. B.Paste is empty because all SMD parts are on top. |
| `production/gerbers/pmw3610-F_Silkscreen.gto`, `-B_Silkscreen.gbo` | Silkscreen |
| `production/gerbers/pmw3610-Edge_Cuts.gm1` | Outline and the 16.96 x 8.60 mm slot |
| `production/gerbers/pmw3610-PTH.drl`, `-NPTH.drl`, two `-drl_map.gbr` files | Drill files. Vias are 0.3 mm. Sensor pads are 0.70 mm. The two mounting holes are 2.2 mm, non-plated. |
| `production/gerbers/pmw3610-job.gbrjob` | Job file |
| `production/bom.csv` | BOM with manufacturer and supplier numbers |
| `production/pmw3610-cpl.csv` | Pick-and-place file, KiCad convention |

The paths above are for the base board (`pmw3610/production/`). The small board uses the same file names in `pmw3610-s/production/`.

Tell the fabricator three things. The slot is a through cutout and the board has an internal cutout. The fab routes it from the Edge.Cuts loop, and no drill file holds it. The two 2.2 mm holes are non-plated. Check the annular ring of the sensor pads against the rules of the fab. It is 0.20 mm: a 1.10 mm pad on a 0.70 mm drill.

## Fab limits

I read both capability pages on 2026-12-23. Each rule in the `pmw3610.kicad_dru` of each board holds the stricter of the two. The board column is the value on the base board.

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

**Square slot corners.** The sensor slot (16.96 x 8.60 mm) comes from the PixArt footprint. It has square corners in the Gerber. JLCPCB says square-cornered slots are not supported. A router makes a corner radius of the bit size anyway.

Ask both fabs to accept the slot as drawn, or round the corners on Edge.Cuts. The fit check against the PixArt reference model used the square slot, so run `mise run fit` after any change.

**Margin.** The 0.20 mm annular ring on the sensor pads meets the JLCPCB limit but not its 0.25 mm recommendation. A 1.20 mm pad on the same drill would give 0.25 mm. That change needs a new footprint and a new route, so I left it.

**Gerber check (2026-12-23).** `mise run fab` output read back cleanly. Repeat the read-back with `mise run gerber-check`, or `BOARD=pmw3610-s mise run gerber-check`. The exports have 2 copper layers (F.Cu L1, B.Cu L2). The Edge.Cuts slot is 16.96 x 8.60 mm inside the outline. The drills are 0.30 mm (9 vias), 0.70 mm (16 sensor pads) and 2.2 mm (2 non-plated holes).

## Small-board fab files

The small board has its own fab files in `pmw3610-s/production/` (Gerbers, drill files, placement file and `bom.csv`). Make them with `BOARD=pmw3610-s mise run fab`. Its outline differs from the base board: 18.62 x 19.55 mm with 1.0 mm corners. Read the exports back with `BOARD=pmw3610-s mise run gerber-check`.

The former variant exports for `reduced` and `ref-values` (checked and exported on 2026-12-24) are in git history. Nobody uploaded the variant exports to a fab website.

The 0402 parts need a 0.1 mm stencil with 1:1 openings, and they are fine for JLCPCB assembly. The layout rules keep 0.5 mm around each 0402 pad edge for hand soldering. U1 is not assembled by the fab.

**Before a JLCPCB assembly upload.** The small-board `bom.csv` and `pmw3610-cpl.csv` also list U1. U1 is hand-fitted and has 0 stock at LCSC and JLCPCB (C42442560). Delete the U1 row from the BOM and the CPL before you upload. The Notes column of the row says the same.

## Stencil

Use a 0.1 mm stencil. Hirose recommends it (datasheet page 8). The Hirose pads need 0.25 mm openings for the 0.3 mm FFC pads. Keep the openings 1:1 for 0603 and 0805 parts. The through-hole sensor has no paste.

## BOM notes

These notes describe the base board (`pmw3610/production/bom.csv`). The small-board BOM has 10 lines. It uses 0402 passives for C2 to C5, C7 and the 1 uF part. C1 and C6 stay 0805. It has no C9. It carries stock dates of 2026-12-24.

- The base-board BOM has 9 lines. Each line has a manufacturer part number and an LCSC part number. JLCPCB assembly uses the same numbers.
- In v0.3 no passive is smaller than 0603. C1 and C6 are 0805. The rest are 0603.
- For v0.3 I looked up the LCSC numbers and the stock on 2026-12-23, and C1 had 0 stock (`CL21B335KPFNNNE`, C159775). I replaced it with the TDK `C2012X7R1C335KT000N` (C342839, 9837 in stock), the same X7R part in 0805. The new rating of 16 V replaces the old 10 V limit. The Samsung bias curve in `lib/bias-curves` does not cover the TDK part. U1 (`PMW3610DM-SUDU`, C42442560) has 0 stock at JLCPCB, and JLCPCB lists no other PMW3610. U1 is hand-soldered, so it is not part of JLCPCB assembly: buy it from a PixArt distributor.
- The schematic fields `MFR. Part #` and `JLCPCB Part #` carry the same numbers as the BOM.
- The orderable Samsung parts add a packaging letter to the numbers in `design.md`: `...NNNC` for 0603 and `...NNNE` for 0805.
- Capacitor choice and bias derating are in `design.md`.
- The board has no reset jumper. Cable pin 8 goes to nRESET. Leave pin 8 open on the host if you do not need a reset line.

## Hand-assembly check

I checked this against the layout and the fit results in `design.md`. Nobody built the board. The distances below are for v0.3. The fit check of the former `reduced` variant gave 1.10 mm as the closest passive to the sensor and 2.60 mm to the lens. The fit check has not run on the diagonal layout yet. Order and method are the same.

- **Hot air.** All SMD parts are on the top side. In v0.3 the nearest passive sits 1.17 mm from the sensor. The lens clears it by 2.67 mm. For a fitted sensor, use a nozzle of 5 mm or less and keep it clear of the part. Reflow first, before the sensor goes in, as in the order below.
- **Soldering U1.** The 16 leads are on the bottom. The slot and the lens sit between the two lead rows, so the bottom side is open for an iron. Nothing is on the bottom side.
- **Order of parts.** Paste and reflow the SMD parts first (U2, J2, C1 to C9, R1). Solder U1 second. Fit the lens third, then the cable. The sensor takes one heat cycle only.
- **Tallest part.** The fit check models C1 and C6 (0805) at 1.45 mm and U2 at 1.3 mm. J2 is 1.0 mm. The lens reference plane is 5.00 mm below the PCB top, so none of these parts touches the lens. In v0.3 the closest passive to the sensor is 1.17 mm away (1.10 mm on the former `reduced` variant).
- **Cable.** Open the actuator no more than vertical. A flat swing touches the sensor (`design.md`, 3D fit check).
- **Hirose pads.** The pitch is 0.5 mm with a 0.2 mm gap and a 0.10 mm mask web. Inspect J2 for bridges under magnification after reflow.

## Assembly order

1. **Reflow the top side.** Print paste with the 0.1 mm stencil. Place U2, the Hirose J2, then C1 to C9 and R1 (C1 to C8 on the small board). Reflow once with a lead-free profile. Check the J2 pads for bridges.
2. **Clean** flux residue. Inspect J2 and U2.
3. **Solder U1 by hand.** U1 is a through-hole part. The 16 leads (0.5 x 0.2 mm) pass through 0.70 mm holes and protrude 1.21 mm below the board. Seat the body flat on the top. Solder the leads from the bottom with a fine tip, low temperature and short dwell. Do this after reflow, so that the sensor sees only one heat cycle.
4. **Fit the lens.** The LM18-LSI lens goes in from the ball side through the slot and seats on the sensor. Its reference plane is 5.00 mm below the PCB top. The housing must put the ball surface 2.2 to 2.6 mm below that plane. Fit the lens after you solder the leads. The CAD model shows no interference between lens and leads.
5. **Fit the cable.** Insert the 0.3 mm FFC with the actuator up. The exposed contacts are 1.5 mm long and the stiffener is 2.5 mm long. Press the actuator down. The cable and pin order are in `interface.md`.
6. **Test.** Check VIN to GND for a short. Then apply 3.3 V to VIN and measure 1.8 V on U2 pin 5. Do this before you connect the host.
