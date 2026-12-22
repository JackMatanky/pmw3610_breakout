# Circuit spec: SideraKB PMW3610 reference

## Source and license

- Source: <https://github.com/siderakb/pmw3610-pcb>, pinned to commit `02658835a74cb683d0237ab21a1538de79452a9e` (schematic title block: PMW3610 PCB, Rev 2.1).
- License: **CERN-OHL-P-2.0** (CERN Open Hardware Licence v2, Permissive), per the repo `LICENSE` file and README. The firmware in that repo is Apache 2.0 and is not used here.
- Obligation: keep the copyright and license notice, and state that this pod is derived from SideraKB. Permissive means no share-alike requirement.
- Exported with `kicad-cli sch export netlist` / `export bom` (KiCad 10.0.9) from a clean clone. Raw nets and BOM: `docs/sidera-netlist.txt`.
- Parts below are every component in the netlist (11 BOM lines from the BOM export, plus the 2 jumpers, 3 test points, and 4 mounting holes that the BOM export omits): 24 reference designators in total.

## Parts

"Pod policy" applies the 0603 rule: no passive below 0603. C1 and C6 stay 0805 as bulk caps. C10 stays unpopulated. Header, jumpers, test points, and holes are only *provisionally* kept; Task-6.4 decides them by measured area.

| Ref | Value | Source package | Pod package / policy | Nets (pin: net) | Function |
|---|---|---|---|---|---|
| U1 | PMW3610DM-SUDU | custom 16-pin (`PMW3610DM-SUDU 16Pin`) | pod footprint `PMW3610_pod` (Task-4.5) | 1 +VCSEL: Net-(U1-+VCSEL); 2 SDIO: SDIO; 3 SCLK: SCLK; 4 NC: unconnected; 5 NCS: nCS; 6 VDDIO: VDDIO; 7 NRESET: nRESET; 8 MOTION: MOTION; 9 VCP: Net-(U1-VCP); 10 PASS_T: Net-(U1-+VCSEL); 11 GND: GND; 12 CP: Net-(U1-CP); 13 CN: Net-(U1-CN); 14 VDD: +1V8; 15 XYLASER: Net-(U1--VCSEL); 16 -VCSEL: Net-(U1--VCSEL) | Laser mouse sensor. VDD 1.7-2.1 V, VDDIO 1.7-3.3 V, SPI-like serial port, active-low motion interrupt |
| U2 | TLV74318PDBVR | SOT-23-5 (hand-soldering land pattern) | SOT-23-5, standard land pattern (reflow) | 1 IN: VIN; 2 GND: GND; 3 EN: VIN; 4 NC: Net-(U2-NC); 5 OUT: +1V8 | 1.8 V LDO; EN tied to IN (always on); feeds U1 VDD |
| C1 | 3.3 uF / 16 V (value text) | 0805 | **0805 kept** (bulk) | 1: +1V8; 2: GND | Bulk on 1.8 V rail (U2 output cap) |
| C2 | 100 nF | 0603 | 0603 | 1: +1V8; 2: GND | High-frequency bypass, U1 VDD |
| C3 | 100 nF | 0603 | 0603 | 1: VDDIO; 2: GND | Bypass, U1 VDDIO |
| C4 | 100 nF | 0603 | 0603 | 1: Net-(U1-CP); 2: Net-(U1-CN) | Charge-pump flying cap between CP and CN |
| C5 | 10 nF | 0603 | 0603 | 1: Net-(U1-+VCSEL) (+VCSEL and PASS_T); 2: GND | Laser supply bypass |
| C6 | 10 uF | 0805 | **0805 kept** (bulk) | 1: Net-(U1-VCP); 2: GND | Charge-pump output reservoir (VCP) |
| C7 | 10 nF | 0603 | 0603 | 1: Net-(U1-VCP); 2: GND | Charge-pump output HF bypass (VCP) |
| C8 | 1 uF | 0603 | 0603 | 1: VIN; 2: GND | U2 input bypass |
| C9 | 1 uF | 0603 | 0603 | 1: +1V8; 2: GND | 1.8 V rail bypass near U1 VDD |
| C10 | 22 nF | 0603 | **0603, DNP / unpopulated** (footprint only if regulator substitution matters) | 1: Net-(U2-NC) (U2 pin 4); 2: GND | Noise-reduction cap for pin-4 variants of other regulators; pin 4 is NC on TLV74318 |
| R1 | 10 k | 0603 | 0603 | 1: VDDIO; 2: nRESET | External pull-up on reset (sensor also has an internal pull-up) |
| J1 | Conn_PinHeader 1x07 | 2.54 mm vertical header | provisional; removal decided in Task-6.4 | 1: VIN; 2: GND; 3: SDIO; 4: SCLK; 5: nCS; 6: MOTION; 7: nRESET | Alternate connection |
| J2 | Conn_FPC, AFC01-S08FCA-00 | 8-pin 0.5 mm FFC | **replaced by Hirose FH34SRJ-8S-0.5SH** (`lib/hirose_fh34`) | 1: GND; 2: VIN; 3: nCS; 4: unconnected; 5: SDIO; 6: SCLK; 7: MOTION; 8: Net-(J2-Pin_8) (to JP2); MP: unconnected | Main connection to host |
| JP1 | SolderJumper_3_Open | 3-way, 1.3 mm pitch, rounded pad | provisional; Task-6.4 decides (fixed 3.3 V logic means fixed VIN-to-VDDIO link) | 1: VIN; 2: VDDIO (common); 3: +1V8 | **VDDIO selector**: VIN (3.3 V logic) or +1V8 (1.8 V logic) |
| JP2 | FPC_RST (SolderJumper_2_Open) | 2-way, 1.3 mm pitch | provisional; Task-6.4 decides | 1: nRESET; 2: Net-(J2-Pin_8) | **Reset jumper**: links sensor nRESET to FFC pin 8 when closed (open by default) |
| TP1 | TestPoint | pad D1.5 mm | provisional | 1: GND | Probe: ground |
| TP2 | TestPoint | pad D1.5 mm | provisional | 1: VIN | Probe: VIN |
| TP3 | TestPoint | pad D1.5 mm | provisional | 1: +1V8 | Probe: 1.8 V rail |
| H1-H4 | MountingHole | M3 (3.2 mm) ISO14580 | **dropped**: not part of the circuit; the pod mounts by its own housing | none | Mechanical only (SideraKB board mounting) |

Part numbers from the source schematic (JLCPCB / manufacturer): see the capacitor table below; R1 `0603WAF1002T5E` (C25804); U1 `PMW3610DM-SUDU` (C42442560); U2 `TLV74318PDBVR` (C485152); J2 `AFC01-S08FCA-00` (C262657).

### BOM check

The kicad-cli BOM (grouped by value+footprint) gives 11 lines: C1; C2-C4; C5,C7; C6; C8,C9; C10 (DNP); J1; J2; R1; U1; U2. All 11 appear above, with the individual refs expanded (C2, C3, C4; C5, C7; C8, C9). The non-BOM parts (JP1, JP2, TP1-TP3, H1-H4) are listed too. 0 missing.

## Net list summary

| Net | Members | Role |
|---|---|---|
| VIN | C8.1, J1.1, J2.2, JP1.1, TP2, U2.1 (IN), U2.3 (EN) | Input supply from host |
| +1V8 | C1.1, C2.1, C9.1, JP1.3, TP3, U1.14 (VDD), U2.5 (OUT) | Regulated 1.8 V, sensor core |
| VDDIO | C3.1, JP1.2, R1.1, U1.6 | Sensor I/O supply, selected by JP1 |
| GND | C1.2, C2.2, C3.2, C5.2, C6.2, C7.2, C8.2, C9.2, C10.2, J1.2, J2.1, TP1, U1.11, U2.2 | Ground |
| SDIO | J1.3, J2.5, U1.2 | Serial data |
| SCLK | J1.4, J2.6, U1.3 | Serial clock |
| nCS | J1.5, J2.3, U1.5 | Chip select |
| MOTION | J1.6, J2.7, U1.8 | Motion interrupt, active low |
| nRESET | J1.7, JP2.1, R1.2, U1.7 | Reset, active low |
| Net-(J2-Pin_8) | J2.8, JP2.2 | Optional reset to cable |
| Net-(U1-+VCSEL) | C5.1, U1.1, U1.10 | Laser supply (PASS_T tied to +VCSEL) |
| Net-(U1--VCSEL) | U1.15, U1.16 | Laser return (XYLASER tied to -VCSEL) |
| Net-(U1-VCP) | C6.1, C7.1, U1.9 | Charge-pump output |
| Net-(U1-CP) / Net-(U1-CN) | C4.1 / C4.2, U1.12 / U1.13 | Charge-pump flying cap |
| Net-(U2-NC) | C10.1, U2.4 | Unused regulator pin |
| unconnected | J2.4, J2.MP, U1.4 | NC pins |

## 0603 policy and capacitor requirements (Task-2.3)

Dielectric and rated voltage are decoded from the source manufacturer part number. Task-5.3 checks the effective capacitance at DC bias against the datasheets and adds the bias-curve source. Rail voltages: VIN 3.3 V nominal (range set in Task-3.1), +1V8 1.8 V, VDDIO 1.8 or 3.3 V, VCP is the charge-pump output (value not given in the datasheet text; Task-5.3 must resolve it).

| Ref | Value | Package | Source MPN (JLCPCB) | Dielectric | Rated V | Policy |
|---|---|---|---|---|---|---|
| C1 | 3.3 uF | 0805 | TCC0805X7R335K250FT (C7393948) | X7R | 25 V (the schematic value text says 16 V; the MPN says 25 V) | stays 0805: bulk |
| C2 | 100 nF | 0603 | CC0603KRX7R9BB104 (C14663) | X7R | 50 V | 0603 ok |
| C3 | 100 nF | 0603 | CC0603KRX7R9BB104 (C14663) | X7R | 50 V | 0603 ok |
| C4 | 100 nF | 0603 | CC0603KRX7R9BB104 (C14663) | X7R | 50 V | 0603 ok |
| C5 | 10 nF | 0603 | 0603B103K500NT (C57112) | X7R | 50 V | 0603 ok |
| C6 | 10 uF | 0805 | CL21A106KAYNNNE (C15850) | X5R | 25 V | stays 0805: bulk |
| C7 | 10 nF | 0603 | 0603B103K500NT (C57112) | X7R | 50 V | 0603 ok |
| C8 | 1 uF | 0603 | CL10A105KB8NNNC (C15849) | X5R | 50 V | 0603 ok |
| C9 | 1 uF | 0603 | CL10A105KB8NNNC (C15849) | X5R | 50 V | 0603 ok |
| C10 | 22 nF | 0603 | CL10B223KB8NNNC (C21122) | X7R | 50 V | 0603, DNP |

Requirements carried into the pod: X5R or X7R only (no Y5V or Z5U); rated voltage at least 2x the working voltage, so at least 10 V on the 3.3 V and 1.8 V rails; every cap with a stated minimum capacitance in the datasheet must meet it after DC-bias derating. Decoding notes: Samsung `CL..A` = X5R, `CL..B` = X7R; voltage code `A` = 25 V, `B` = 50 V; Yageo `CC0603KRX7R9BB` = X7R, `9B` = 50 V. The dielectric of the Fenghua (`0603B103K500NT`) and Taiyo-style (`TCC0805X7R...`) parts follows their MPN text and should be confirmed on the manufacturer sheet in Task-5.3.

## Known doubts for later tasks

- SideraKB J2 pin order (GND, VIN, nCS, NC, SDIO, SCLK, MOTION, nRESET) is the reference for Task-3.1. J1 pin order differs (VIN first).
- J2 pin 8 only reaches the sensor reset when JP2 is closed. SideraKB ships it open.
- The datasheet text has no external capacitor values; the values above are SideraKB's, not independently confirmed by PixArt.
