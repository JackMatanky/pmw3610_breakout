> **SUPERSEDED CONNECTOR (read first).** This research was written before the pod design and assumes a **Molex 5034800800** connector and its pinout. The pod does **not** use it: the built design uses the **Hirose FH34SRJ-8S-0.5SH(50)** 8-way 0.5 mm FFC connector with the pin order in `docs/interface.md`. Do not build against the Molex pinout or footprint named below. The rest of this file is background research only (SideraKB reference, ball size comparison); the pod circuit and its changes are in `docs/circuit-spec.md`.

# PMW3610 breakout research

## Scope and status

Adapt the SideraKB Rev 2 design to a compact, reliable trackball pod with a
Molex 5034800800 connector. Compare 25 mm and 30 mm balls. This is research, not
a validated circuit, pinout, mechanical design, or fabrication package.

## Reference design and bill of materials

The
[SideraKB Rev 2 documentation](https://siderakb.ziteh.dev/mouse-sensors/pmw3610/rev2/)
describes a 1.6 mm, two-layer board with centered optical axis. Its source
schematic, PCB, footprints, and CERN-OHL-P-2.0 license are in the
[repository](https://github.com/siderakb/pmw3610-pcb). The schematic BOM
exported with KiCad contains:

| Reference | Value | Footprint in source | Status |
| --- | --- | --- | --- |
| U1 | PMW3610DM-SUDU | Custom 16-pin | Sensor |
| U2 | TLV74318PDBVR | SOT-23-5 hand-solder | 1.8 V regulator |
| C1 | 3.3 µF, 16 V | 0805 | Installed |
| C2–C4 | 100 nF each | 0603 | Installed |
| C5, C7 | 10 nF each | 0603 | Installed |
| C6 | 10 µF | 0805 | Installed |
| C8, C9 | 1 µF each | 0603 | Installed |
| C10 | 22 nF | 0603 | Do not populate |
| R1 | 10 kΩ | 0603 | Installed |
| J1 | 1×7 header | 2.54 mm pitch | Alternative connection |
| J2 | AFC01-S08FCA-00 | 8-pin, 0.5 mm FFC | Alternative connection |

The board also includes test pads and solder jumpers. Inspect the schematic and
copper before removing any. The source supports 1.8 V or 3.3 V logic
configurations. For the XIAO's 3.3 V logic, study the documented 3.3 V
configuration and replace configurable links with fixed connections only after
checking the full circuit. The PMW3610 core and I/O have separate supply pins.

Correction to earlier discussion: SideraKB uses the **1.8 V TLV74318PDBVR**, not
the 1.9 V regulator used in SEIBOKU and VIK. Both choices need verification
against their circuit and the sensor's operating ranges.

## What the SideraKB circuit actually connects

A KiCad netlist export from SideraKB commit
[`0265883`](https://github.com/siderakb/pmw3610-pcb/tree/02658835a74cb683d0237ab21a1538de79452a9e)
shows these connections. The grouping describes the reference circuit, not
which capacitors can safely disappear.

| Reference | Netlist result | First prototype |
| --- | --- | --- |
| C8 | `VIN` to ground. U2 input and enable both connect to `VIN`. | Keep input bypass. |
| C1, C2, C9 | `+1V8` to ground. U2 output and sensor `VDD` share this rail. | Keep the original network. |
| C3 | `VDDIO` to ground. JP1 selects `VIN` or `+1V8`. | Keep C3. Fix `VDDIO` to regulated 3.3 V. |
| C4 | Between `CP` and `CN` on U1. | Keep the charge-pump capacitor. |
| C6, C7 | `VCP` to ground. | Keep both charge-pump output capacitors. |
| C5 | `+VCSEL` and `PASS_T` to ground through C5. | Keep the laser-supply capacitor. |
| R1 | `VDDIO` to `nRESET`. | Keep the external pull-up for first bring-up. |
| C10 | U2 pin 4 to ground. Pin 4 is `NC` for TLV74318. | Leave unpopulated. Keep a footprint only if regulator substitution matters. |
| JP2 | Links sensor `nRESET` to FFC pin 8. | Keep a reset test point. Route reset over the cable only if useful. |

SideraKB J2 orders the contacts as `GND`, `VIN`, `nCS`, no connection,
`SDIO`, `SCLK`, `MOTION`, and optional `nRESET`. This is a reference pinout,
not a Molex cable continuity result. A custom pinout can assign the spare
contact to ground near the clock. That choice loses interchangeability with
the SideraKB cable mapping. Do not advertise compatibility with both.

For the first board, remove the alternate header and voltage-selection
jumper before shrinking passives. Retain probe access to the two supply rails
and ground. Use the badjeff 0603 layout as a packaging reference, not as
proof that an unspecified 0603 capacitor has enough effective capacitance.

## Compact design precedents

- [badjeff's SideraKB-derived board](https://github.com/badjeff/pmw3610-pcb)
  fixes logic at 3.3 V and reports 15.5 × 30 mm on a 1.6 mm two-layer PCB. Its
  BOM uses 0603 capacitors, including 3.3 µF and 10 µF parts. It documents R1 as
  an optional external reset pull-up and retains the sensor's internal pull-up.
  It suggests extra sensor-pin decoupling if needed. Its source includes an FFC
  footprint. That footprint names a different connector, not the proposed Molex
  part.
- [SEIBOKU](https://github.com/snize/BOB-PMW3610-SEIBOKU) uses 3.3 V logic, a
  TLV70019DDCR, and hand-solderable 0805 passives. It provides another complete
  schematic and a sensor footprint. Its 1.9 V regulator is not a drop-in change
  without comparing stability, enable behavior, pinout, capacitors, and
  electrical limits.
- The VIK PMW3610 design supplies another
  circuit and layout. Its author explicitly says its PMW3610 mapping repurposes
  VIK SPI pins and is not VIK compliant. Do not assume it shares a conventional
  SPI bus.
- [ufan's board](https://github.com/ufan/pmw3610_breakout) includes a lens
  datasheet and recommends a 1 mm PCB for that specific design. This does not
  establish that the SideraKB geometry works with 1 mm material.

The badjeff board demonstrates a narrower implementation, not a proven minimum
board size for this pod. Compare complete connector, cable, lens, and mounting
envelopes in CAD.

## Molex connector

[Molex 5034800800](https://www.molex.com/en-us/products/part-detail/5034800800)
specifies eight circuits, 0.5 mm pitch, right-angle entry, dual contacts, a
back-flip actuator, 1.0 mm mated height, and 10 maximum mating cycles. Replace
J2 with a footprint made or verified against the manufacturer's drawing. Do not
reuse the SideraKB connector footprint merely because its pitch and pin count
match.

The
[Molex sales drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/503/503480/5034800800_sd.pdf)
is the source for the part-specific land pattern. I found the drawing link but
did not verify the dimensional callouts. A low-profile FFC suits a fixed,
strain-relieved assembly. Per user decision, the design uses FFC/FPC ribbons
only and no wire harnesses.

Before selection, verify the manufacturer's drawing for exact pad dimensions,
cable thickness and insertion depth, connector outline, actuator clearance, and
cable retention. These values were not independently verified in this research.
Select the mating FFC and map continuity end-to-end. Dual contacts do not
eliminate pin-order reversal. Anchor the cable separately so pod motion does not
load the latch.

## Optics and mechanics

The
[PMW3610 datasheet](https://www.epsglobal.com/Media-Library/EPSGlobal/Products/files/pixart/PMW3610DM-SUDU.pdf?ext=.pdf)
specifies the LM18-LSI lens. Use the sensor and lens drawings to establish
optical center, holes, orientation, board thickness, and ball-to-lens distance.
PixArt gives 2.4 mm typical and 2.2 to 2.6 mm from the lens reference plane to a
test surface. Use 2.4 mm to start a fixture, not as a validated trackball stack
dimension. Measure from the correct lens plane to the ball surface at the
optical axis. Test tracking at the limits of the real carrier tolerance. Use the
same holder geometry and surface finish when you compare ball sizes. A 25 mm
ball favors a smaller envelope. A 30 mm ball has a flatter local surface and
gives more surface travel per degree of rotation. Neither fact establishes
better tracking or thumb comfort. Check the real ball carrier, mounting
tolerance, sensor-side and lens-side clearances, and lens access in CAD, then
test a physical prototype.

A compact outline should leave room for lens pegs, the connector latch, sensor
pins, and strain relief. Compare 25 mm and 30 mm balls with the same optical and
mounting constraints. Avoid moving the optical axis or changing stack thickness
without rechecking those constraints.

## Electrical and firmware constraints

The local sensor datasheet is
`kb_parts/pointing_device_trackball/PMW3610/pointing_device_trackball_PMW3610_datasheet.pdf`.
PMW3610 uses bidirectional SDIO, SCLK, NCS, and a motion output. It is not a
conventional separate-MOSI/MISO peripheral. The
[SideraKB documentation](https://siderakb.ziteh.dev/mouse-sensors/pmw3610/rev2/)
links to two ZMK drivers. Select the driver before fixing signals, reset usage,
or MCU pins.

### Berryline pad audit

The [Berryline config](../ergogen/config_tb.yaml) assigns D8, D9, and D10 to
nice!view. The [footprint](../../../kb_footprints/ergogen/mcu_xiao_plus.js)
defines corresponding pads 9, 10, and 11. Leave those assignments intact. The
local
[XIAO Plus datasheet](../../../kb_parts/mcu_xiao_nRF52840_plus/datasheet.pdf)
provides the module overview. Use the physical footprint pad numbers below for
the carrier. They are not Nordic GPIO numbers.

| Available label in current MCU block | Footprint pad | Local bank, USB up |
| --- | ---: | --- |
| D2 | 3 | Left, long |
| D3 | 4 | Left, long |
| D15 | 19 | Left, short |
| D17 | 21 | Right, short |
| D18 | 22 | Right, short |
| D19 | 23 | Right, short |

The same audit traces regulated `VCC` to `V3_3` pad 12 and `GND` to pad 13.
Do not feed the 3.3 V configuration from `RAW` or `VBUS`. D0 and D1 still
have VIK I²C assignments in this file. Do not count them as spare until the
new config removes those assignments.

Use a separate PMW3610 pin group for the first prototype. The
[badjeff driver example](https://github.com/badjeff/zmk-pmw3610-driver#installation)
assigns SPIM MOSI and MISO to the same GPIO for `SDIO`. It also uses a
separate clock, chip select, and motion interrupt. A separate group avoids
forcing that pin configuration onto the display. Confirm a spare SPIM
instance and the exact Nordic GPIO mappings in the target firmware.

The footprint exposes enough unassigned pad labels for four sensor signals.
It does not prove that the routes fit. Only three spare pads occupy the
right bank. The fourth signal must leave through the other bank unless the
layout reclaims or reassigns a pad. Do not lock the signal order before
placing the connector. The config enables built-in crossovers, vias, and
battery and SWD traces. Route both reversible orientations and run DRC.

[TI's TLV743P datasheet](https://www.ti.com/lit/ds/symlink/tlv743p.pdf)
specifies stable operation with a 1 µF ceramic output capacitor. Check actual
effective capacitance under DC bias, temperature, tolerance, startup behavior,
leakage, and the full rail network before shrinking parts. Compare regulator
quiescent current and shutdown behavior for a battery design; do not estimate
battery life from sensor current alone.

## Proposed design and verification sequence

1. Pin a specific SideraKB revision and retain its license and attribution.
2. Export the complete schematic netlist. Account for each capacitor, resistor,
   jumper, and test pad before removing it.
3. Fix the 3.3 V logic configuration if the driver and XIAO supply confirm it.
   Remove the alternative header only after defining the service strategy.
4. Compare the SideraKB and badjeff layouts and exact capacitor part numbers.
   Consider 0603 replacements only when effective capacitance and assembly yield
   meet the circuit needs.
5. Add the exact Molex footprint from the verified drawing. Map cable contacts
   to both boards and identify cable orientation.
6. Import sensor, lens, connector, and carrier geometry. Compare both ball sizes
   and keep latch and cable-bend clearance.
7. Choose the ZMK driver and trace every signal to a physical XIAO pad. Verify
   display compatibility and PCB routing with KiCad ERC and DRC.
8. Prototype the breakout and pod. Test optical tracking, reset and startup,
   sleep and wake, battery current, cable motion, and display operation.

Open evidence gaps: Molex drawing and mating cable details; verified LM18-LSI
assembly dimensions for this carrier; footprint accuracy; driver and display
coexistence; and real routed PCB clearance. None of these are established by the
reference boards alone.

## Hirose FH34SRJ-8S-0.5SH verification

Verified against the official drawing, December 2026, page 6 and page 8:

- Catalog: A 6.0, B 3.5, C 4.53, D 5.38, height 1.0 mm. Footprint fab outline 6.0 x 3.8 mm. Match.
- Signal pads: drawing 0.3 plus or minus 0.05 mm wide, 0.5 mm pitch, 0.8 mm long. Footprint pads 0.3 x 0.8 mm at 0.5 mm pitch. Match.
- Shield pads: drawing span 2.91 mm from the contact line to the shield pad far edge. Footprint gives 2.90 mm. Match within rounding.
- Pin 1 side and polarity: footprint marks pin 1 on the +X pad, matching Contact No. 1 on the drawing.
- STEP model: one solid, 6.0 x 3.8 x 1.0 mm, z 0 at the PCB seat. Matches the catalog body. Body y range -1.9 to 1.9 mm sits 0.1 mm off the fab outline center. Acceptable for assembly checking.
- Recommended FFC: 0.3 mm thick, exposed contacts 1.5 mm plus or minus 0.3 mm, stiffener 2.5 mm, minimum exposed tail 0.5 mm. Use this tail spec when the cable is chosen.
- Metal mask: drawing recommends 0.1 mm stencil with 0.25 mm pad openings. Pass to the fabricator.

Verdict: the Hirose footprint and STEP are usable for the pod PCB. The Molex footprint stays as fallback only.
