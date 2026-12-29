# PMW3610 breakout, small board

The small board is a compact variant of the base board `../pmw3610/`. The schematic matches it, with three part changes.

- C9 (1 uF) is gone.
- C8 changed from 0603 to 0402.
- D1 (TPD4E02B04DQA) sits on SCLK, SDIO, nCS and nRESET. MOTION has no ESD part.

## Board

- 2 layers, 1.6 mm, 18.62 x 19.55 mm, net copper area 217.2 mm2. The base board is 242.9 mm2.
- Diagonal mounting. H1 sits upper left and H2 lower right. The 4 mm screw head of H1 extends about 0.56 mm past the left board edge.
- J2 sits 2.60 mm further right than on the base board, with D1 behind it on the bottom side.
- C4 stands vertical at 90 degrees, matching C2, C5 and C7. It sits 0.40 mm lower than in the first S7 trial.
- The outline closes around the sensor slot. The slot area is 145.856 mm2. The corners have 1.0 mm radius.
- The edges sit closer in than in the first S7 trial. Left 0.277 mm, right 0.054 mm, top 0.042 mm, bottom 0.040 mm.

## Checks

Run `BOARD=pmw3610-s mise run check` from the repository root. KiCad 10.0.9 gives 0 DRC violations, 0 ERC findings, a netlist that matches `spec.json`, and a passing pin audit. The fit task does not run on this machine yet. `uv` cannot resolve `cadquery==2.8.0` offline.

## Not verified

- Nobody checked the 3D fit against the housing, the lens, the screw-head overhang or the cable exit.
- Nobody built this board.

## Files

- `spec.json` holds the expected parts of this board. `mise run netlist` and `mise run pins` read it.
- `production/` holds the fab files. Run `BOARD=pmw3610-s mise run fab` to make new ones.

## History

This board was the `versions/s7` trial, which replaced `variants/reduced`. Git history keeps the removed files and the Freerouting build scripts (`build.sh`, `build.py`). The scripts cannot reproduce the routed board. The final routing is hand-done.

## License

The license is CERN-OHL-P-2.0, through the SideraKB derivation.
