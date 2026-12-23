# Assembly notes (Task-9)

Outputs are in `fab/`. Regenerate with `kicad-cli` 10.0.9:

```
kicad-cli pcb export gerbers pod.kicad_pcb --check-zones \
  -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o fab/gerbers
kicad-cli pcb export drill pod.kicad_pcb -o fab/gerbers/ --format excellon --generate-map --map-format gerberx2
kicad-cli pcb export pos pod.kicad_pcb --format csv --units mm --side front -o fab/pod-cpl.csv
```

`--check-zones` is required: the saved `pod.kicad_pcb` does not store the ground pour filled, so a plot without it has an empty B.Cu pour.

## Files

| File | Content |
|---|---|
| `fab/gerbers/pod-F_Cu.gtl`, `pod-B_Cu.gbl` | 2 copper layers (1.6 mm board) |
| `fab/gerbers/pod-F_Mask.gts`, `pod-B_Mask.gbs` | solder mask |
| `fab/gerbers/pod-F_Paste.gtp`, `pod-B_Paste.gbp` | paste (B.Paste is empty: all SMD parts are on top) |
| `fab/gerbers/pod-F_Silkscreen.gto`, `pod-B_Silkscreen.gbo` | silk |
| `fab/gerbers/pod-Edge_Cuts.gm1` | outline and the 16.96 x 8.60 mm slot |
| `fab/gerbers/pod.drl`, `pod-drl_map.gbr` | Excellon drill (plated holes) and map |
| `fab/gerbers/pod-job.gbrjob` | job file |
| `fab/bom.csv` | BOM with manufacturer and supplier part numbers |
| `fab/pod-cpl.csv` | pick-and-place (KiCad convention, Y as exported) |
| `fab/gerber-export.log` | export log |

The slot is routed by the fab from the Edge.Cuts loop (no drill-file slot). Tell the fabricator it is a through cutout and the board has an internal cutout.

## Stencil

Use a **0.1 mm stencil** (Hirose recommendation, `lib/hirose_fh34/datasheet.pdf` p.8; metal mask 0.25 mm openings for the 0.3 mm FFC pads). The F.Paste layer is the plot; keep the openings 1:1 for 0603 and 0805, and 0.25 mm wide on the Hirose pads. The through-hole sensor has no paste.

## BOM notes

- 9 BOM lines, all with a manufacturer part number and an **LCSC part number** (the JLCPCB assembly library uses the same numbers) in `fab/bom.csv`. **No passive is smaller than 0603** (C1 and C6 are 0805, the rest 0603).
- LCSC numbers were looked up on 2026-12-23 through the JLCPCB parts search (exact manufacturer part number match) and, for C1591, C15849 and C25804, also on the LCSC product page. Stock is in the BOM. **Two lines had 0 stock that day: C1 (`CL21B335KPFNNNE`, C159775) and U1 (`PMW3610DM-SUDU`, C42442560).** Source them elsewhere before ordering; the sensor is also sold through PixArt distributors.
- The `MFR. Part #` and `JLCPCB Part #` fields in `pod.kicad_sch` now carry the same orderable manufacturer numbers and LCSC numbers as `fab/bom.csv`. `docs/circuit-spec.md` writes the Samsung numbers without the final packaging letter (`...NNN`); the orderable parts add it (`...NNNC` for 0603, `...NNNE` for 0805).
- JP2 (reset jumper) is pads only and has no part. It ships open: bridge it with solder only for a cable that uses pin 8 as reset.
- Capacitor choice and bias derating: `docs/circuit-spec.md`, "Capacitor check at working bias".

## Assembly order

1. **Reflow side (top).** Print paste with the 0.1 mm stencil. Place U2 (SOT-23-5), the Hirose J2, then C1 to C9 and R1. Reflow once (lead-free profile). Check J2 pads for bridges: the pitch is 0.5 mm with 0.3 mm pads, and the pod mask margin is 0.05 mm.
2. **Clean** flux residue; inspect J2 and U2.
3. **Hand-solder U1 (PMW3610DM-SUDU).** It is through-hole: the body sits on the top (component) side and the 16 leads (0.5 x 0.2 mm, 0.75 mm drill) protrude 1.21 mm below the board. Seat the body flat on the top, then solder the leads from the bottom with a fine tip at low temperature and short dwell. Do this after reflow, so the sensor sees only one heat cycle.
4. **Lens fit.** The LM18-LSI lens goes in from the ball side (bottom) through the 16.96 x 8.60 mm slot and seats on the sensor; it has no PCB holes. Its reference plane is 5.00 mm below the PCB top. The housing must then put the ball surface 2.2 to 2.6 mm below that plane (`docs/mech-constraints.md` 4.4). Fit the lens after the leads are soldered; the CAD model shows 0 interference between lens and leads.
5. **Cable.** Insert the 0.3 mm FFC (1.5 mm exposed contacts, 2.5 mm stiffener) with the actuator up, then press the actuator down. Cable and pin order: `docs/interface.md`.
6. **Test.** Check VIN to GND for a short, then 1.8 V on U2 pin 5 (C1) with 3.3 V on VIN, before connecting the host.
