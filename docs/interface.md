# Interface

The board has one 8-way, 0.5 mm FFC connector: a Hirose FH34SRJ-8S-0.5SH(50). It is the only electrical interface. The signal order follows SideraKB J2. It is not interchangeable with other breakout pinouts.

Page numbers below refer to `lib/hirose_fh34/datasheet.pdf`.

## Pin table

The directions are from the point of view of the breakout. Pin n is the contact with the same number on the Hirose drawing (pages 6 and 8).

| Pin | Signal | Direction | Notes |
|---|---|---|---|
| 1 | GND | power | Ground and logic return |
| 2 | VIN | in | Supply. See the range below. |
| 3 | nCS | in | Chip select, active low. The host drives it. |
| 4 | NC | none | Leave open. Not routed on the board. |
| 5 | SDIO | bidirectional | Serial data on one wire, push-pull |
| 6 | SCLK | in | Serial clock, 2 MHz maximum. The host drives it. |
| 7 | MOTION | out | Motion interrupt, active low |
| 8 | nRESET | in | Reset, active low. Optional. The on-board 10k pull-up (R1) holds the line high, so you can leave it open. |

## Supply

- VIN is 3.0 to 3.3 V, nominal 3.3 V. VDDIO is tied to VIN. The sensor sets the limit: VDDIO is 1.7 to 3.3 V recommended and 3.4 V absolute maximum.
- The regulator (TLV74318, 1.8 V) makes the sensor VDD from VIN. Its own input range is 1.4 to 5.5 V, so the sensor limit decides.
- There is no 1.8 V logic option. Every host signal must use 3.3 V logic.
- Supply noise is 150 mV peak to peak at most, from 10 kHz to 50 MHz. The rise time must be 1 ms or longer.
- Connect VIN to the 3.3 V rail. Do not connect it to RAW, VBUS or a battery pin.

## Logic levels (VDDIO = 3.3 V)

These come from the PMW3610 datasheet DC table.

| Parameter | Limit | At 3.3 V |
|---|---|---|
| VIL (SCLK, SDIO, nCS inputs) | 0.2 x VDDIO, maximum | 0.66 V |
| VIH | 0.8 x VDDIO, minimum | 2.64 V |
| VOL (SDIO, MOTION) at 1 mA | 0.2 x VDDIO, maximum | 0.66 V |
| VOH at -1 mA | 0.8 x VDDIO, minimum | 2.64 V |
| Input voltage, all I/O | VDDIO + 0.5 V, maximum | 3.8 V |

A host that drives nRESET must use open-drain or push-pull outputs inside these levels.

## Cable

The values are the Hirose recommended FPC/FFC for the FH34SRJ (pages 8 and 9).

| Item | Value |
|---|---|
| Thickness | 0.3 mm +/- 0.03, with the stiffener, gold-plated contacts |
| Pitch | 0.5 mm. Conductor width 0.3 mm +/- 0.03. |
| Ways | 8 |
| Conductor span | 3.5 mm, from pin 1 centre to pin 8 centre |
| Width | 4.5 mm +/- 0.05 |
| Contact side | Either face. The connector has top and bottom contacts. |
| Exposed contact length | 1.5 mm +/- 0.3 |
| Stiffener length | 2.5 mm +/- 0.3 from the tip |
| Tip corner radius | R0.2 +/- 0.1 |

**Pin order.** The same Hirose part is expected at both ends. The face that carries the contacts at each end decides the mapping.
- An opposite-side cable has the contacts on opposite faces at the two ends. Pin n at the breakout goes to pin n at the host. Both boards must lie the same way up, and the cable must run flat without a fold. Order this cable.
- A same-side cable has the contacts on the same face at both ends. Pin n goes to pin 9-n. That puts host MOTION on breakout VIN. Do not use it.
- Each 180 degree fold in the path flips the face. Count the folds.
- Before you order, trace conductor 1 from end to end on a drawing. The host connector orientation is not fixed. Check it against the host footprint.

**Host side.** The host board `kb_builds/kb_jacked_berryline/ergogen/config_tb.yaml` already uses the same Hirose FH34SRJ-8S-0.5SH 8-way connector (6.0 x 3.8 mm). So the cable is an 8-way, 0.5 mm FFC with the same Hirose recommended dimensions as the table above. No part number is chosen. Order any cable that meets the table and is opposite-side.

**Conductor table.** Each conductor keeps its number from end to end.

| Conductor | Breakout signal | Host connection |
|---|---|---|
| 1 | GND | GND |
| 2 | VIN | 3.3 V rail |
| 3 | nCS | Any GPIO |
| 4 | NC | Not connected |
| 5 | SDIO | Any GPIO that can change between input and output |
| 6 | SCLK | Any GPIO |
| 7 | MOTION | GPIO with interrupt and wake from sleep, if the host sleeps |
| 8 | nRESET | Any GPIO, or not connected (R1 holds it high) |

**Special GPIO needs.** Only MOTION and SDIO have a need.
- MOTION is the interrupt line. The host needs a pin that can wake it from sleep if you want motion wake.
- SDIO is one bidirectional wire. Use a pin that the driver can switch between input and output. A hardware SPI peripheral with separate MOSI and MISO pins does not fit without a driver for one data wire.
- All host signals use 3.3 V logic. No pin needs 5 V tolerance or an analog function.
- Pin choice is open. Choose the host pins when you route the host board.

**Unchecked before you order**
- Pin 1 side and board edge of the host connector. Check them on the host footprint.
- Check that the driver accepts one shared data wire on SDIO.

## Connector on this board

- The cable slot opens toward the top board edge. The hold-down tabs are on the edge side. The signal tails face the sensor.
- Seen from above, with the cable entering from the top edge, pin 1 is on the left and pin 8 is on the right.
- Keep a rectangle 5.1 mm wide free of parts in front of the connector mouth. It is the cable width plus 0.3 mm each side. It reaches at least 2.5 mm out, the stiffener length. The FFC must not bend inside this length.
- The actuator flips up about its rear hinge. A flat 180 degree opening would touch the sensor. Open it no more than vertical.

## Host notes (Jacked Berryline TB)

These notes come from earlier keyboard research that nobody tested on hardware.

- The plan is a detached pod that holds only the ball, so tenting never tilts the ball. The planned ball is 34 mm. The board does not depend on the ball size.
- Check the driver for wake, motion interrupt and power behavior before you route the host board. The ZMK driver is [zmk-pmw3610-driver](https://github.com/badjeff/zmk-pmw3610-driver).
- The research found that VIK 5 V and XIAO BAT_POS both connect to RAW. The config defines no 5 V supply on that pin. Measure the 3.3 V rail in USB mode and in battery mode before you connect the board.
- Measure idle and active current on the complete keyboard before you estimate battery life.
- The cable crosses the tent joint and flexes often. Route slack and support the cable.
- A free pod slides when you push the ball. Give it mass, an anchor, or a mount to the tent legs.
- Reference designs: the [Charybdis PMW3610 breakout](https://github.com/Bastardkb/charybdis-pmw3610-breakout), [ThingnusBall](https://github.com/derui/ThingnusBall) and [Crosses](https://github.com/Good-Great-Grand-Wonderful/crosses).
