# Pod interface spec

One 8-way, 0.5 mm FFC connector: Hirose **FH34SRJ-8S-0.5SH(50)** (`lib/hirose_fh34`). This is the only electrical interface. Signal order follows SideraKB J2 (`docs/circuit-spec.md`, J2 row). It is **not** interchangeable with other pod pinouts; do not advertise compatibility with them.

Hirose drawing references below are pages of `lib/hirose_fh34/datasheet.pdf` ("p.6", "p.8", "p.9").

## Pin table (Task-3.1)

Directions are from the pod's point of view. Connector pin n is the contact with the same number on the Hirose drawing (Contact No. 1: p.6 and p.8). Footprint: pin 1 is the +X pad (`lib/hirose_fh34/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod`).

| Pin | Signal | Dir | Pod net | Level / notes |
|---|---|---|---|---|
| 1 | GND | power | GND | Ground and logic return |
| 2 | VIN | in | VIN | Pod supply; see range below |
| 3 | nCS | in | nCS | Chip select, active low. Host drives it |
| 4 | NC | none | unconnected | Leave open. Not routed on the pod |
| 5 | SDIO | bidir | SDIO | Serial data, push-pull, one wire |
| 6 | SCLK | in | SCLK | Serial clock, 2 MHz max, host drives |
| 7 | MOTION | out | MOTION | Motion interrupt, active low |
| 8 | nRESET | in | Net-(J2-Pin_8) -> nRESET only if jumper JP2 is closed | Reset, active low. Optional: the pod works with the pin unconnected |

8 of 8 pins defined.

### Supply

- **VIN: 3.0 to 3.3 V, nominal 3.3 V, when VDDIO is tied to VIN** (SideraKB JP1 on the VIN side, or the fixed link that replaces it). The limit is the sensor: VDDIO is 1.7 to 3.3 V recommended, 3.4 V absolute maximum (PMW3610 datasheet, operating and absolute-maximum tables). This is the pod's default: it matches the XIAO's 3.3 V I/O.
- The pod's regulator (TLV74318, 1.8 V) makes VDD from VIN. Its own input range (about 1.4 to 5.5 V in the TI datasheet, from memory; check in Task-5.3) is wider than the 3.3 V limit, so VDDIO sets the limit.
- If the 1.8 V VDDIO option is kept (JP1 on the +1V8 side), VIN may be 2.3 to 5.5 V but every host signal must then be 1.8 V. Task-6.4 decides whether JP1 stays; the 3.3 V default is the supported case.
- Supply noise: 150 mVp-p max, 10 kHz to 50 MHz (PMW3610 datasheet). Rise time 1 ms or longer, 0 to VDD.

### Logic levels (VDDIO = 3.3 V)

From the PMW3610 datasheet DC table (percentages of VDDIO):

| Parameter | Limit | At 3.3 V |
|---|---|---|
| VIL (SCLK, SDIO, nCS inputs) | 0.2 x VDDIO max | 0.66 V |
| VIH | 0.8 x VDDIO min | 2.64 V |
| VOL (SDIO, MOTION), 1 mA | 0.2 x VDDIO max | 0.66 V |
| VOH, -1 mA | 0.8 x VDDIO min | 2.64 V |
| Input voltage, all I/O | VDDIO + 0.5 V max | 3.8 V |
| SCLK | 2 MHz max, 50 % duty | |

nRESET: the sensor has an internal pull-up and the pod adds R1 (10 k to VDDIO). A host that drives it must use open-drain or push-pull within the levels above. Leaving pin 8 open is allowed.

## Cable spec (Task-3.2)

All values are the recommended FPC/FFC for FH34SRJ from Hirose p.8 (drawing "Recommended FPC/FFC Dimensions") and p.9 (table), 8-way row.

| Item | Value | Hirose reference |
|---|---|---|
| Thickness | **0.3 mm** +/- 0.03 (including stiffener, gold-plated contacts) | p.8 (film 0.3 +/- 0.03); p.4 ("t=0.3 +/- 0.03 Gold Plated") |
| Pitch | **0.5 mm**, conductor 0.3 +/- 0.03 | p.8 |
| Ways | 8 | p.9 row FH34SRJ-8S |
| Conductor span B | 3.5 mm (pin 1 centre to pin 8 centre) | p.9 |
| FFC width G | 4.5 +/- 0.05 mm | p.9 |
| Contact side | **Either face.** The connector has both top and bottom contacts (back-flip actuator). The drawing shows Contact No. 1 at the right end for a top contact and at the left end for a bottom contact | p.2 (top and bottom contact design), p.8 |
| Exposed (uncovered) contact length | **1.5 +/- 0.3 mm** | p.8 |
| Stiffener (reinforcing film) length | **2.5 +/- 0.3 mm** from the tip; film thickness not given | p.8 |
| Minimum exposed tail P | 0.5 mm min (dimension P on the stiffener side) | p.8 note |
| Tip corner radius | R0.2 +/- 0.1 | p.8 |
| Metal mask | 0.1 mm stencil, 0.25 mm pad openings | p.8 |

### Pin-order rule

The pod connector and the host connector are the same Hirose part, so the same cable works at both ends and the mapping is decided by which face carries the contacts at each end.

- **Opposite-side cable** (contacts on opposite faces at the two ends): pin n at the pod goes to pin n at the host when both boards sit the same way up and the cable runs flat between them without a fold or twist. This is the cable to order.
- **Same-side cable** (contacts on the same face at both ends): pin n goes to pin 9-n, which is reversed. That would put host MOTION on pod VIN (pin 2 vs 7) and host nRESET on pod GND (pin 1 vs 8). **Do not use a reversed cable.** Each 180 degree fold in the path flips the face and so changes which type is needed; count the folds.
- Rule check before ordering: write the host pin 1 and pod pin 1 positions on a drawing and trace conductor 1 end to end. If the host connector orientation is unknown, the rule above is not settled; the host side is outside this repo (main PCB is not edited) and must be confirmed against the host's `conn_ffc_hirose_8p` footprint, whose pin-1 mark is mirrored by its `side` option.

### Tail keep-out (input to Task-6.2, Task-6.3, Task-8)

- Cable exits the housing mouth (the side opposite the back-flip actuator). Keep a rectangle 4.5 mm wide (G) plus 0.3 mm each side, extending at least **2.5 mm** (the stiffener length) straight out from the mouth, free of parts and tall copper features. The FFC must not bend inside this length.
- The cable tail length beyond that is host-defined; no pod constraint.
- The actuator flips up about its rear hinge; Task-8 checks the swing against the housing (connector height 1.0 mm).

## Open items

- Host-side pin order and connector orientation: not verified here (see pin-order rule).
- TLV74318 input range quoted from memory; confirm in Task-5.3.
- Whether the pod keeps JP1/JP2 is Task-6.4's decision; if both go, VDDIO is fixed to VIN and pin 8 either goes to nRESET directly or becomes NC.
