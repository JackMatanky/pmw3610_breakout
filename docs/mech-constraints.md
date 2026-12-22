# Mechanical constraints: PMW3610DM-SUDU + LM18-LSI

Sources: PixArt PMW3610DM-SUDU datasheet (`lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf`, 8 pages; Fig. 5 is on page 4), and LM18-LSI datasheet PMS0039-LM18-LSI-DS-R1.03-241114 (`lib/pmw3610/LM18-LSI_datasheet.pdf`, 3 pages; Fig. 1 page 1, Fig. 2 page 2, Fig. 3 page 3). The CadQuery model is unofficial, so the datasheet figures win wherever they differ. The model was run offline on 2026-12-23 (command below) and its STEP output was measured with `cad/measure_cad.py` (results in `cad/cad-measurements.json`).

```
uv run --offline --no-project --python 3.12 --with cadquery==2.8.0 \
  python -I lib/pmw3610/pmw3610_lm18_lsi_cadquery_r4.py --output-dir cad/cq_out --pads --keepouts
```

Result: all built-in checks passed. Interference sensor/lens, lens/PCB, lens/leads, lens/tabs: 0.000000 mm3. Lens plus maximum gate reaches X = 2.31 (pin-1 frame), exactly the Fig. 5 "lens interference" line.

## Shared frame

One origin for pads, slot, and lens: the **SideraKB footprint origin**. Pin 1 is at (6.168, -5.35) in KiCad coordinates (Y down). Equivalent: pin-1 frame (datasheet Fig. 5, x to the right, pin 1 = 0,0, row 2 at +10.70 down) shifted by (+6.168, -5.35). In the CAD STEP frame (`--origin siderakb`, Y up) Y is mirrored: CAD Y = -KiCad Y. PCB top is Z = 0, the PCB is 1.6 mm thick (Z -1.6 to 0), lens faces down. The footprint origin is the mid-point of the two pad rows in Y, and 2.988 mm left of the optical center in X.

## 4.1 CAD numbers

| Item | Value | Source |
|---|---|---|
| Pad rows | 2 rows of 8, Y = -5.35 and +5.35 (row spacing 10.70) | Fig. 5; CAD holes |
| Pad pitch | 1.78; row 2 shifted 0.89 | Fig. 5 (7x 1.78, 0.89) |
| Pad X span | row 1: -6.292 to 6.168; row 2: -7.182 to 5.278 (centres) | CAD holes |
| Holes | 16 x Ø0.70 with Ø1.10 pad ring (datasheet); pod uses SideraKB Ø0.75 hole and 1.25 pad | Fig. 5; `SideraKB_PMW3610DM-SUDU.kicad_mod` |
| Optical centre | (2.988, 0) in the footprint frame (pin-1 frame: 3.18 to the left of pin 1, on the line 5.35 below row 1, mid-way between the rows) | Fig. 5 |
| Lens outline | 12.90 x 8.25 mm; X from -4.622 to 8.278, Y ±4.125 (footprint frame) | LM18 Fig. 1 (12.90, 8.25); CAD bbox |
| Lens height | reference surface to post seat 5.95; posts 1.75 high, Ø0.90 | LM18 Fig. 1 |
| Lens posts (provisional orientation) | round post at (6.688, -3.275); keyed post at (-3.602, +3.275); pitch 10.29 x 6.55 | LM18 Fig. 1; the diagonal is a top-view estimate in the script |
| Lens max extent toward +X | 2.31 right of pin 1 = X 8.478 (includes 0.20 max gate) | PMW3610 Fig. 5 "Lens interference 2.31" |
| Lead tip depth | Z = -2.81 (1.21 mm below the PCB bottom face) | CAD output, "lead tip -2.81" |
| Lens reference plane depth | Z = -5.00 (5.00 below the PCB top, 3.40 below the PCB bottom) | CAD output |
| Sensor body | X -8.512 to 7.688, Y ±5.45, Z up to +1.65 | CAD bbox (`cad-measurements.json`) |

## 4.2 Post holes: not needed (decision)

**Decision: no PCB holes for the lens posts. The lens locates on the housing (base plate), and the posts end in the sensor package, not in the PCB.**

Evidence:

1. PMW3610 **Fig. 5** ("Recommended PCB mechanical cutouts and spacing") shows only the 16 x Ø0.70 pin holes and one rectangular cutout. It gives no post holes.
2. LM18-LSI **Fig. 1** puts Ø0.90 x 1.75 posts on the sensor side of the lens, at X = 3.70 from the optical centre and 10.29 x 6.55 apart. In the CAD frame they stand 0.95 to 2.70 above the PCB top, inside the slot's footprint, so a PCB hole under them would catch nothing.
3. LM18-LSI **Fig. 2** (section B-B) shows the lens passing through the PCB cutout from the base plate, and the sensor package on top of the PCB. Note B: the sensor pin reference plane must contact the lens housing surface.
4. LM18-LSI **Fig. 3** ("base plate mounting features") shows the lens on a customer-supplied base plate that carries the locating features and the optical aperture.

Open questions about post holes: 0. The decision rests on figures, not on the CadQuery model. Remaining risk is the posts' mating geometry inside the sensor package, which PixArt does not publish (a STEP of the base-plate features is available only from PixArt sales per Fig. 3 text).

## 4.3 Slot (through cutout)

PMW3610 Fig. 5: cutout from 14.18 left to 2.78 right of pin 1, and from 1.05 to 9.65 below the pin-1 row. Size **16.96 x 8.60 mm**, rectangular, sharp corners in the drawing.

| Edge | Pin-1 frame | Footprint frame |
|---|---|---|
| Left | -14.18 | -8.012 |
| Right | +2.78 | 8.948 |
| Top | 1.05 below row 1 | Y = -4.30 |
| Bottom | 9.65 below row 1 (1.05 above row 2) | Y = +4.30 |

Margins to pad copper (pad ring Ø1.25): row 1 and row 2 ring edges are 5.975 from the centre line, slot edge at 4.30, so **0.425 mm** copper-to-slot gap in Y for both rows. In X, the left slot edge is 0.83 mm beyond the centre of pad 9 (-7.182), and the right slot edge is 2.78 beyond pad 1. The lens-interference line sits 0.47 mm inside the right slot edge (X 8.478 vs 8.948).

Floor for Task-6.1 (inputs, not the study): board X is at least slot 16.96 plus 2 x edge margin; board Y is at least the pad ring span 11.95 plus 2 x edge margin (the slot itself is only 8.60). The SideraKB slot (`-8.252..8.948` x ±4.35) is 0.24 wider on the left and 0.10 taller; the pod uses the datasheet slot.

## 4.4 Lens reference datum and ball independence

- Lens reference plane: Z = -5.00 from the PCB top (PCB 1.6 mm, so 3.40 below the PCB bottom). Source: CAD; datasheet term "Lens Reference Plane", LM18 Fig. 2.
- Window A (object surface to lens reference plane): **2.2 to 2.6 mm, typical 2.40** (LM18 Fig. 2 table). So the navigation surface is 7.20 to 7.60 mm below the PCB top, nominal 7.40 (PMW3610 Rev 2.4 Fig. 4 value, held in the script as `pcb_to_navigation = 7.40`).
- B (object surface to sensor pin reference plane): 8.35 typical, with the sensor pin reference plane against the lens housing surface (LM18 Fig. 2).
- The PCB has no ball-dependent feature. Any ball works if the housing puts the closest ball surface point within the 2.2 to 2.6 window below the lens reference plane. Ball radius only moves the ball centre, which is below the navigation surface by one radius.

## 4.5 Footprint `lib/PMW3610_pod.kicad_mod`

Built by `cad/make_pod_footprint.py` from the SideraKB footprint: its 16 pads (Ø0.75 drill, 1.25 pad, pad 1 rounded-rectangle), silk, fab, and courtyard; the Edge.Cuts rectangle is replaced with the Fig. 5 slot; the lens outline is added on Dwgs.User. No post holes. KiCad loads it (`kicad-cli fp export svg` parses it).

Check (`cad/verify_footprint.py`, full table in `cad/footprint-verification.md`):

| Item | Datasheet Fig. 5 | CAD | Footprint | Max diff |
|---|---|---|---|---|
| Slot X min / max | -8.012 / 8.948 | -8.012 / 8.948 | -8.012 / 8.948 | 0.000 |
| Slot Y min / max | -4.300 / 4.300 | -4.300 / 4.300 | -4.300 / 4.300 | 0.000 |
| Slot size | 16.96 x 8.60 | 16.96 x 8.60 | 16.96 x 8.60 | 0.000 |
| 16 pad centres | pitch 1.78, rows ±5.35 | holes match | match | 0.000 (limit 0.05) |
| Pad drill | 0.70 | 0.70 | 0.75 (SideraKB) | +0.05, deliberate for hand soldering |

## Notes for later tasks

- The slot is a through cutout: no copper, parts, or traces inside it. The lens enters through it from the ball side, and its +X end (with gate) stops 0.47 mm short of the slot edge.
- Sensor leads are 0.5 x 0.2 mm; they protrude 1.21 mm below the PCB bottom (Z -2.81).
