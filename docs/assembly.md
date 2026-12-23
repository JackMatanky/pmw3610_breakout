# Ordering and assembly

The files for the fab are in `fab/`. KiCad 10.0.9 made them.

## Regenerate the fab files

```
kicad-cli pcb export gerbers pmw3610_breakout.kicad_pcb --check-zones \
  -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o fab/gerbers
kicad-cli pcb export drill pmw3610_breakout.kicad_pcb -o fab/gerbers/ --format excellon --excellon-separate-th --generate-map --map-format gerberx2
kicad-cli pcb export pos pmw3610_breakout.kicad_pcb --format csv --units mm --side front -o fab/pmw3610_breakout-cpl.csv
```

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

## Stencil

Use a 0.1 mm stencil. Hirose recommends it (datasheet page 8). The Hirose pads need 0.25 mm openings for the 0.3 mm FFC pads. Keep the openings 1:1 for 0603 and 0805 parts. The through-hole sensor has no paste.

## BOM notes

- The BOM has 9 lines. Each line has a manufacturer part number and an LCSC part number. JLCPCB assembly uses the same numbers.
- No passive is smaller than 0603. C1 and C6 are 0805. The rest are 0603.
- I looked up the LCSC numbers on 2026-12-23 and noted the stock in the BOM. Two lines had 0 stock that day: C1 (`CL21B335KPFNNNE`, C159775) and U1 (`PMW3610DM-SUDU`, C42442560). Source them elsewhere before you order. PixArt distributors also sell the sensor.
- The schematic fields `MFR. Part #` and `JLCPCB Part #` carry the same numbers as the BOM.
- The orderable Samsung parts add a packaging letter to the numbers in `design.md`: `...NNNC` for 0603 and `...NNNE` for 0805.
- Capacitor choice and bias derating are in `design.md`.
- The board has no reset jumper. Cable pin 8 goes to nRESET. Leave pin 8 open on the host if you do not need a reset line.

## Assembly order

1. **Reflow the top side.** Print paste with the 0.1 mm stencil. Place U2, the Hirose J2, then C1 to C9 and R1. Reflow once with a lead-free profile. Check the J2 pads for bridges. The pitch is 0.5 mm, the pads are 0.3 mm wide, and the mask margin is 0.05 mm.
2. **Clean** flux residue. Inspect J2 and U2.
3. **Solder U1 by hand.** U1 is a through-hole part. The body sits on the top side. The 16 leads (0.5 x 0.2 mm) pass through 0.70 mm holes and protrude 1.21 mm below the board. Seat the body flat on the top. Solder the leads from the bottom with a fine tip, low temperature and short dwell. Do this after reflow, so that the sensor sees only one heat cycle.
4. **Fit the lens.** The LM18-LSI lens goes in from the ball side through the slot and seats on the sensor. It has no PCB holes. Its reference plane is 5.00 mm below the PCB top. The housing must put the ball surface 2.2 to 2.6 mm below that plane. Fit the lens after the leads are soldered. The CAD model shows no interference between lens and leads.
5. **Fit the cable.** Insert the 0.3 mm FFC with the actuator up. The exposed contacts are 1.5 mm long and the stiffener is 2.5 mm long. Press the actuator down. The cable and pin order are in `interface.md`.
6. **Test.** Check VIN to GND for a short. Then apply 3.3 V to VIN and measure 1.8 V on U2 pin 5. Do this before you connect the host.
