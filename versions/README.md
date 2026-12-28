# versions: layout trials

Trials of other board shapes. None replaces `variants/`. Nothing here is committed or ordered.

| Dir | Layout | Net area | DRC | ERC | Fit check | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `s7/` | Reduced board, ESD array behind the connector | 225.2 mm2 | 0 | 0 | pass | smallest routed board that keeps every datasheet rule |
| `b/` | Closed frame, connector in an end cap on the right | 295.8 mm2 | 0 | 0 | pass | routes clean, larger than `reduced` (254 mm2) |
| `c/` | U board, slot open on the right, connector on a spine on the left | 253.8 mm2 | 0 | 0 | open slot fails the slot-shape test by design | routes clean, same area as `reduced` |
| `s8/` | Stacking trials on top of S7 | 212 mm2 | not clean | | | 2 nets open, kept as a record |

## Rebuild

B and C: `./build_bc.sh B` or `./build_bc.sh C`. The script copies `variants/reduced`, places the parts with `place_bc.py`, routes with Freerouting 2.6.0, and writes `b/b.drc.json` or `c/c.drc.json`. It needs KiCad 10 Python, Java 25 or newer and the cached `.cache/freerouting/freerouting-2.6.0.jar`.

S7: `cd s7 && ./build.sh`. The board routes on the sharp rectangle and rounds the outline after import, because rounding first moves tracks into the cut corners. `RADIUS` sets the corner radius in mm (default 1.0).

Settings in `place_bc.py`: `TOPEXT` is the extra strip above the top pin row (B 3.2 mm, C 2.3 mm). `POSJSON` overrides one part position.

## Findings

- The top pin row needs routing lanes. Seven host signals leave pins that are 1.78 mm apart. A strip 0.85 mm beyond the pad centres has no lane, so the router cannot connect them. B needs 3.2 mm of extra strip and C needs 2.3 mm.
- The area-only study estimated 203 mm2 (B) and 196 mm2 (C). Routing needs 297 and 255. The estimate left out the lanes.
- The GND pour splits when signals cross it. Exporting the board without pours lets the router connect GND with tracks. Orphan pour islands are removed after the fill.
- Hole keep-out: each M2 screw head needs 0.9 mm to the nearest pad, and each hole needs 0.3 mm to the board edge.
- C opens the sensor slot on the right. `cad/fit-check.py` compares the slot shape and flags this. Every other check passes.
- Corners use a 1.0 mm radius. `fillet.py` builds the outline with tangent arcs. In S7 the router sees rule areas at the four corners so no track enters the cut copper.
