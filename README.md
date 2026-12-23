# PMW3610 breakout PCB

This small PCB carries a PixArt PMW3610DM-SUDU optical sensor and its support circuit. The circuit comes from SideraKB. A Hirose FH34SRJ 8-way, 0.5 mm FFC connector is the only interface.

It is made for a detached trackball pod. It works with any ball size. The housing sets the gap between the lens and the ball.

## Status

Version 0.2, 2026-12-23. Nobody has built a prototype.

| Item | Value |
|---|---|
| Board | 2 layers, 1.6 mm, 18.75 x 20.78 mm, 1.0 mm corner radius |
| Net area | 242.9 mm2 (outline minus the sensor slot) |
| Parts | All on one side. Nothing on the ball side. |
| Mounting | Two M2 holes (2.2 mm, non-plated) in opposite corners |
| Cable | The slot of the connector faces the top board edge |
| DRC and ERC | 0 violations, 0 unconnected nets, 0 errors, 0 warnings |
| 3D fit check | No interference with the sensor, the lens or the connector |

## Pins

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | GND | 5 | SDIO |
| 2 | VIN (3.0 to 3.3 V) | 6 | SCLK |
| 3 | nCS | 7 | MOTION |
| 4 | not connected | 8 | nRESET (optional) |

The cable, the pin order and the host notes are in `docs/interface.md`.

## Documents

| File | Read it to |
|---|---|
| `docs/interface.md` | Wire the board to a host: pins, supply, cable, host notes |
| `docs/assembly.md` | Order and build the board: fab files, BOM, assembly order |
| `docs/design.md` | Change the board: origin, changes from SideraKB, capacitor check, mechanical limits, layout, fit results |
| `lib/SOURCES.md` | Find where each library file came from |

## Files

- `pmw3610_breakout.kicad_pro`, `.kicad_sch`, `.kicad_pcb`: the KiCad 10 project.
- `fab/`: Gerbers, drill files, BOM and the placement file.
- `lib/`: footprints, symbols, STEP models, datasheets and saved capacitor curves.
- `cad/`: the fit check, the netlist check and the SideraKB reference netlist.

## Checks

Run these from this folder.

```
kicad-cli pcb drc pmw3610_breakout.kicad_pcb --refill-zones --schematic-parity
kicad-cli sch erc pmw3610_breakout.kicad_sch

kicad-cli sch export netlist pmw3610_breakout.kicad_sch --format kicadsexpr -o /tmp/breakout.net
python3 -I cad/netlist_diff.py /tmp/breakout.net cad/sidera-netlist.txt

kicad-cli pcb export step pmw3610_breakout.kicad_pcb --board-only --no-dnp -o cad/fit/breakout-board.step
uv run --offline --no-project --python 3.12 --with cadquery==2.8.0 python -I cad/fit-check.py > cad/fit/fit-result.json
```

The commands to make the fab files are in `docs/assembly.md`.

## License

This design derives from SideraKB `pmw3610-pcb` (commit 02658835), which uses CERN-OHL-P-2.0. Keep that notice with any copy.
