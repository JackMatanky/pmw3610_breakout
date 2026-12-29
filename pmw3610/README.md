# PMW3610 breakout, base board

This folder holds the base board. It is the released v0.3 design.

## Board

- 2 layers, 1.6 mm, 18.75 x 20.78 mm, net copper area 242.9 mm2.
- All parts sit on the top side. Nothing sits on the ball side.
- Two M2 mounting holes (2.2 mm, non-plated) sit on the right edge.
- No ESD diodes on the cable lines.
- The cable connector slot faces the top board edge.

## Checks

Run `mise run check` from the repository root. KiCad 10.0.9 gives 0 DRC violations, 0 ERC findings and a netlist that matches the SideraKB reference. See the top-level `README.md` for the full task list.

## Production files

The `production/` folder holds the v0.3 fab files. Run `mise run fab` to make new ones. Edit `production/bom.csv` by hand. Run `mise run gerber-check` to read the exports back.

## Differences from the small board

The small board `../pmw3610-s/` is smaller (217.2 mm2 against 242.9 mm2). It carries D1 ESD parts on 4 of the 5 cable lines, drops C9, uses C8 in 0402, and mounts the two holes diagonally.

## Design notes

Read `docs/design.md` for the origin, the changes from SideraKB and the capacitor choice.

## License

This design derives from SideraKB `pmw3610-pcb` (commit 02658835), which uses CERN-OHL-P-2.0. Keep that notice with any copy.
