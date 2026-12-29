# PMW3610 breakout PCB

Breakout boards for the PixArt PMW3610 optical navigation sensor. Each board folder is a complete KiCad 10 project with its own README.

| Folder | Board | Size | Difference |
|---|---|---|---|
| `pmw3610/` | Base board (v0.3) | 18.75 x 20.78 mm, 242.9 mm2 | The released design |
| `pmw3610-s/` | Small board | 18.62 x 19.55 mm, 217.2 mm2 | Smaller, ESD diodes, diagonal mounting |

## Pins

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | GND | 5 | SDIO |
| 2 | VIN (3.0 to 3.3 V) | 6 | SCLK |
| 3 | nCS | 7 | MOTION |
| 4 | not connected | 8 | nRESET (optional) |

## Documents

| File | Read it to |
|---|---|
| `docs/interface.md` | Wire the board to a host: pins, supply, cable, host notes |
| `docs/assembly.md` | Order and build the board: fab files, BOM, assembly order |
| `docs/design.md` | Change the board: origin, changes from SideraKB, capacitor choice |
| `lib/SOURCES.md` | Find where each library file came from |

## Files

- `pmw3610/`: the v0.3 board, a complete KiCad 10 project (`pmw3610.kicad_*`) with its `production/` outputs.
- `pmw3610-s/`: the small board, a complete KiCad 10 project with its own `spec.json`, layout rules and README.
- `lib/`: footprints, symbols, STEP models, datasheets and saved capacitor curves. Both boards use it.
- `cad/`: the fit check, the netlist check, the pin audit, the net area script and the SideraKB reference netlist.

## Checks

Run these from this folder with KiCad closed. They need `mise`, `kicad-cli` 10 and `uv`.

- `mise run check`: runs `drc`, `erc`, `netlist`, `pins`, `area` and `fit` for the base board (DRC, ERC, netlist diff against SideraKB, pin audit against the datasheet, net area, 3D fit check). Run any one task by name, for example `mise run pins`.
- `BOARD=pmw3610-s mise run check`: the same checks for the small board.
- `mise run fit-negative`: turns J2 by 180 degrees on a temporary copy and passes only if the fit check fails on it. The fit check takes the cable direction from the J2 rotation.
- `mise run fab`: exports Gerbers, drill files and the placement file to `<board>/production/`. It leaves a file untouched when only its date changed. `production/bom.csv` is kept by hand.

Every task reads the `BOARD` variable. Unset, it reads `pmw3610/`. `BOARD=pmw3610-s mise run check` reads `pmw3610-s/`.

| | Base board | Small board |
|---|---|---|
| Project | `pmw3610/pmw3610.kicad_pcb` | `pmw3610-s/pmw3610.kicad_pcb` |
| Spec | built into the scripts | `pmw3610-s/spec.json` |
| Reports and netlist | `.cache/` | `.cache/pmw3610-s/` |
| Fit check files | `cad/fit/` | `.cache/pmw3610-s/fit/` |
| Fab files | `pmw3610/production/` | `pmw3610-s/production/` |

The spec of the small board holds the expected value and footprint of every part. It also holds the allowed removals and additions, the ESD part references, and the fit check part boxes. The netlist task fails on any difference from the spec. The pin audit checks that the ESD parts sit on the cable lines. The fit check fails on any overlap of the sensor, the lens, the connector or the cable path. It fails on a keep-out overlap beyond the 0.2 mm board lip (1.57 mm3), and when the cable does not leave the board edge.

Both boards carry layout rules in their `.kicad_dru` file (0402 and U2/J2 spacing, M2 keep-out, charge pump track width and length), and `mise run drc` checks them.

## History

The variants `reduced` and `ref-values` (designed, checked and exported on 2026-12-24) and the trial boards `s8`, `b` and `c` lived in `variants/` and `versions/`. `pmw3610-s` keeps the `reduced` part values: C9 removed, C8 in 0402, and D1 (TPD4E02B04DQA, 4 channels) on SCLK, SDIO, nCS and nRESET, with MOTION open. See "Size study" in `docs/design.md` for the trials, and git history for the removed files.

## License

This design derives from SideraKB `pmw3610-pcb` (commit 02658835), which uses CERN-OHL-P-2.0. Keep that notice with any copy.
