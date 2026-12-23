# PMW3610 breakout PCB

This small PCB carries a PixArt PMW3610DM-SUDU optical sensor and its support circuit. The circuit comes from SideraKB. A Hirose FH34SRJ 8-way, 0.5 mm FFC connector is the only interface.

It is made for a detached trackball pod. It works with any ball size. The housing sets the gap between the lens and the ball.

## Status

Version 0.2, 2026-12-23. Nobody has built a prototype. Open: the host connector and cable are not chosen yet, the reset jumper is not measured against alternatives, and U1 has no stock at JLCPCB (hand-fit it from another distributor).

| Item | Value |
|---|---|
| Board | 2 layers, 1.6 mm, 18.75 x 20.78 mm, 1.0 mm corner radius |
| Net area | 242.9 mm2 (outline minus the sensor slot) |
| Parts | All on one side. Nothing on the ball side. |
| Mounting | Two M2 holes (2.2 mm, non-plated) in opposite corners |
| Cable | The slot of the connector faces the top board edge |
| DRC and ERC | 0 violations, 0 unconnected nets, 0 errors, 0 warnings (`mise run check`) |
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

Run these from this folder with KiCad closed. They need `mise`, `kicad-cli` 10 and `uv`.

- `mise run check`: runs `drc`, `erc`, `netlist`, `pins` and `fit` (DRC, ERC, netlist diff against SideraKB, pin audit against the datasheet, 3D fit check). Run any one by name, for example `mise run pins`.
- `mise run fab`: exports Gerbers, drill files and the placement file to `fab/`. It leaves a file untouched when only its date changed. `fab/bom.csv` is kept by hand.

## License

This design derives from SideraKB `pmw3610-pcb` (commit 02658835), which uses CERN-OHL-P-2.0. Keep that notice with any copy.
