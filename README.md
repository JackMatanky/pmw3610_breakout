# PMW3610 breakout PCB

This small PCB carries a PixArt PMW3610DM-SUDU optical sensor and its support circuit. The circuit comes from SideraKB. A Hirose FH34SRJ 8-way, 0.5 mm FFC connector is the only interface.

It is made for a detached trackball pod. It works with any ball size. The housing sets the gap between the lens and the ball.

## Status

The root board is version 0.3 and is unchanged. Two smaller variants, `reduced` and `ref-values`, were designed, checked and exported on 2026-12-24 (see "Variants"). The choice between them is pending: both stay in `variants/`, and no `v0.4` tag exists. Nobody has built a prototype. Open: the host connector and cable are not chosen yet, U1 has no stock at JLCPCB or LCSC (hand-fit it from another distributor, see `docs/sourcing.md`), and the variant choice (see "Variant choice" in `docs/design.md`).

| Item | v0.3 (root) | `reduced` | `ref-values` |
|---|---|---|---|
| Board | 2 layers, 1.6 mm, 18.75 x 20.78 mm | 20.55 x 19.53 mm | 21.20 x 19.53 mm |
| Net area | 242.9 mm2 | 254.0 mm2 | 267.3 mm2 |
| Parts | All on one side. Nothing on the ball side. | same | same |
| Mounting | Two M2 holes (2.2 mm, non-plated) | same | same |
| ESD diodes | none | 4 of 5 cable lines | all 5 cable lines |
| Cable | The slot of the connector faces the top board edge | same | same |
| DRC and ERC | 0 violations, 0 unconnected nets (`mise run check`) | same (`VARIANT=reduced mise run check`) | same |
| 3D fit check | No interference with the sensor, the lens or the connector | same | same |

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
- `fab/`: Gerbers, drill files, BOM and the placement file of v0.3; `fab/reduced/` and `fab/ref-values/` hold the same for the variants.
- `lib/`: footprints, symbols, STEP models, datasheets and saved capacitor curves.
- `cad/`: the fit check, the netlist check, the pin audit, the net area script and the SideraKB reference netlist.
- `variants/ref-values/` and `variants/reduced/`: two smaller versions of the board, each a KiCad project with its own `spec.json`. See "Variants".

## Checks

Run these from this folder with KiCad closed. They need `mise`, `kicad-cli` 10 and `uv`.

- `mise run check`: runs `drc`, `erc`, `netlist`, `pins`, `area` and `fit` (DRC, ERC, netlist diff against SideraKB, pin audit against the datasheet, net area, 3D fit check). Run any one by name, for example `mise run pins`.
- `mise run fit-negative`: turns J2 by 180 degrees on a temporary copy and passes only if the fit check fails on it.
- `mise run fab`: exports Gerbers, drill files and the placement file to `fab/`. It leaves a file untouched when only its date changed. `fab/bom.csv` is kept by hand.

Every task reads the `VARIANT` variable. Unset, it checks the root board. `VARIANT=reduced mise run check` checks `variants/reduced`.

| | Root board | Variant `NAME` |
|---|---|---|
| Project | `pmw3610_breakout.kicad_pcb` | `variants/NAME/NAME.kicad_pcb` |
| Spec | built into the scripts | `variants/NAME/spec.json` |
| Reports and netlist | `.cache/` | `.cache/NAME/` |
| Fit check files | `cad/fit/` | `.cache/NAME/fit/` |
| Fab files | `fab/` | `fab/NAME/` |

The spec of a variant holds the expected value and footprint of every part (the netlist task fails on any difference), the parts it may drop or add, the references of ESD parts (the pin audit checks that they sit on the cable lines), and the part boxes of the fit check. The fit check fails on any overlap of the sensor, the lens, the connector or the cable path, on a keep-out overlap beyond the 0.2 mm board lip of v0.3 (1.57 mm3), and when the cable does not leave the board edge. It takes the cable direction from the J2 rotation.

## Variants

Both variants are copies of the v0.3 board with a new layout (see "Size study" in `docs/design.md`). The net area is 267.3 mm2 for `ref-values` and 254.0 mm2 for `reduced`, against 242.9 mm2 for v0.3. Without the ESD diodes it would be 216.8 and 216.1 mm2. The parts differ as follows.

| Change from v0.3 | `ref-values` | `reduced` |
|---|---|---|
| C2, C3, C4, C5, C7, R1 | 0603 to 0402 | 0603 to 0402 |
| C8 (1 uF) | stays 0603 | 0603 to 0402 |
| C9 (1 uF) | 0603 to 0402 | removed |
| C1, C6, U1, U2, J2 | unchanged | unchanged |
| ESD diodes (TPD4E02B04DQA, 4 channels) | D1 and D2: all five cable lines | D1: SCLK, SDIO, nCS, nRESET (MOTION open) |
| Test pads TP4 (VIN) and TP5 (+1V8) | added | not added (they would grow the board) |
| Parts | 17 | 13 |

Both variants also carry layout rules in their `.kicad_dru` file (0402 and U2/J2 spacing, M2 keep-out, charge pump track width and length), and `mise run drc` checks them.

## License

This design derives from SideraKB `pmw3610-pcb` (commit 02658835), which uses CERN-OHL-P-2.0. Keep that notice with any copy.
