# S7: reduced variant with D1 on the ball side

A layout trial. It is not released and has no tag. `variants/` is unchanged.

- D1 sits on the ball side behind J2, turned 90 degrees and 1.8 mm left of J2.
- The left board edge moves in by 1.7 mm. Every other part keeps its `reduced` position.
- Net area is 224.2 mm2 (box 18.9 x 19.58 mm). `reduced` is 254.0 mm2.

Checked on 2026-12-25 with KiCad 10.0.9 and Freerouting 2.6.0:

| Check | Result |
| --- | --- |
| DRC with the project rules | 0 violations, 0 unconnected, 0 parity errors |
| ERC | 0 |
| 3D fit check (`cad/fit-check.py`, now reads B.Cu parts) | No interference. Cable slot faces the board edge. |

3D fit numbers (mm): D1 box to sensor 2.62, to lens 4.16, to connector 1.56. Other parts to sensor 1.10, to lens 2.60. Connector to sensor 1.22.
The actuator lid clears the sensor at 100 degrees (0.72) and touches it at 180 degrees (2.4 mm3), as in `reduced`.
The D1 box is the `reduced` spec size, not a 3D model. There is no housing model, so lens and housing clearance on the ball side is not checked.

Not checked yet:

- Iron and hot-air access to D1 on the ball side.
- The value, pin and netlist scripts (`mise run check`). They look in `variants/`, not `versions/`.

Rebuild: `./build.sh`. It needs the KiCad 10 Python, Java 25 or newer, and `.cache/freerouting/freerouting-2.6.0.jar`.
`D1DX`, `D1ROT` and `LEFTCUT` change the placement. Router files (`*.dsn`, `*.ses`, `*.drc.json`) stay out of git.
