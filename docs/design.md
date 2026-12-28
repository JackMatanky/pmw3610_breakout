# Design notes

This file is for people who change the board. It records where the design came from, what differs from the source, and the numbers behind each decision. For pins and cables, read `interface.md`. For ordering and assembly, read `assembly.md`.

## Origin and license

- The circuit comes from SideraKB `pmw3610-pcb`, Rev 2.1, pinned to commit `02658835a74cb683d0237ab21a1538de79452a9e`. See <https://github.com/siderakb/pmw3610-pcb>.
- The license is CERN-OHL-P-2.0 (permissive). Keep the copyright notice and state that this board derives from SideraKB. No share-alike duty applies.
- `cad/sidera-netlist.txt` is the exported netlist and BOM of that commit. It is the reference for the netlist check.

## Changes from SideraKB

`cad/netlist_diff.py` compares the schematic netlist with the reference by pin members. It reports 0 unlisted differences. Run it as shown in the README.

| Change | Reason |
|---|---|
| J2 is a Hirose FH34SRJ-8S-0.5SH(50). Its shield pads S1 and S2 join GND. | The chosen connector. See `interface.md`. |
| J1 (1x7 header) removed | Cost +79.8 mm2 in the v0.1 study, for a second connection that the interface does not define. |
| JP1 (VDDIO selector) removed. VDDIO joins VIN. | Only 3.3 V logic is supported. The jumper cost 2.2 mm2 and one more crossing of the slot web. |
| JP2 (reset jumper) removed. Cable pin 8 joins nRESET. | The v0.2 layout has no room for it. See "Reset jumper" below. |
| TP1 to TP3 removed | Cost +30 mm2. Probe on the capacitor and connector pads instead. |
| C10 removed | TLV74318 pin 4 is not connected. |
| H1 to H4 (M3 holes) replaced by two M2 holes | The new holes exist only on the PCB. They have no schematic symbol. |
| Capacitor part numbers, and the C6 dielectric | See "Capacitors". |
| U1 footprint is the datasheet footprint (1.10 mm pads, 0.70 mm drill) | SideraKB used 1.25 mm pads and a 0.75 mm drill. |

The ERC result is 0 errors and 0 warnings. The DRC result is 0 violations and 0 unconnected nets, with the board matched to the schematic.

## Parts

The table lists every part of v0.3 with the source of its value. "PixArt" is the PMW3610DM-SUDU datasheet (`lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf`) and "TI" is the TLV743P datasheet (`lib/tlv743p/TLV743P_datasheet.pdf`, printed page numbers). The Fig. 6 reference names (C10 to C17) are PixArt's. The datasheet gives nominal values and no minimum for any capacitor. The floor is the one defined under "Capacitors": 50 % of the Fig. 6 nominal after derating. A part with no quoted minimum or source stays needed.

**Status**
- *needed*: a quoted value or rule asks for it. The value stays.
- *reducible*: the quoted rule is met with a smaller value or package, shown by the derating study.
- *removable*: the function is already met by another part, shown by a quoted limit.

| Ref | v0.3 value, package | Quoted minimum or source | Reason for the value | Status |
|---|---|---|---|---|
| U1 | PMW3610DM-SUDU, 16-pin through-hole | PixArt p.1, p.2 | The sensor. VDD 1.7 to 2.1 V, VDDIO 1.7 to 3.3 V (p.6). | needed |
| U2 | TLV74318PDBVR, SOT-23-5 | PixArt p.6 (VDD 1.7 to 2.1 V). Host VIN is 3.0 to 3.3 V (`interface.md`). | The host supplies 3.3 V and the sensor core needs 1.8 V, so a regulator is needed. Its output accuracy of +/-1.4 % (TI p.6) fits the window. | needed |
| J2 | FH34SRJ-8S-0.5SH(50), 8-way FFC | `interface.md`, Hirose datasheet pp.6 to 9 | The only interface to the host. | needed |
| C1 | 3.3 uF, 0805 | PixArt Fig. 6, C17: 3.3 uF/16 V on VDD (p.5). TI: output 1 uF or larger (p.16). | Fig. 6 value. Effective 2.78 uF at 0805, floor 1.65 uF. A 0603 X5R 10 V part gives 2.08 uF and also passes. | needed (0603 is an option) |
| C2 | 100 nF, 0603 | PixArt Fig. 6, C16: 100 nF on VDD (p.5) | Fig. 6 value, at the VDD pin. Effective 85.8 nF at 0603 and 82.3 nF at 0402, floor 50 nF. | needed (0402 passes) |
| C3 | 100 nF, 0603 | PixArt Fig. 6, C15: 100 nF on VDDIO (p.5) | Fig. 6 value, at the VDDIO pin. Effective 85.8 nF at 0603 and 80.5 nF at 0402, floor 50 nF. | needed (0402 passes) |
| C4 | 100 nF, 0603 | PixArt Fig. 6, C13: 100 nF X7R between CP and CN, with rules a to d (p.5) | Charge pump flying capacitor. Effective 85.8 nF at 0603 and 82.3 nF at 0402, floor 50 nF. | needed (0402 passes) |
| C5 | 10 nF, 0603 | PixArt Fig. 6, C12: 10 nF on +VCSEL (p.5) | Fig. 6 value. Effective 8.3 nF at 0603 and at 0402, floor 5 nF. | needed (0402 passes) |
| C6 | 10 uF, 0805 | PixArt Fig. 6, C10: 10 uF X7R on VCP (p.5) | Charge pump reservoir. Effective 5.01 uF at 0805 and VCP 4.2 V, floor 5.00 uF. 0603 and 0402 fail at every VCP. | needed (0805 only) |
| C7 | 10 nF, 0603 | PixArt Fig. 6, C11: 10 nF X7R on VCP (p.5) | High-frequency bypass beside C6. Effective 8.3 nF, floor 5 nF. Dropping it leaves C6 alone at 5.01 uF against 5.005 uF for the VCP node (50 % of 10 uF + 10 nF). That is no margin, and no source gives the function a minimum. | needed (0402 passes) |
| C8 | 1 uF, 0603 | TI: "connect a 0.1-uF to 1-uF capacitor from IN to GND" and "Use an input capacitor if the source impedance is greater than 0.5 ohm" (p.16). TI p.18: use an input capacitor when the supply is inductive. | The cable is flexible and its impedance is not known. Effective 0.655 uF at 0603, 0.45 uF at 0402 25 V. | needed (0402 passes the floor of 0.1 uF) |
| C9 | 1 uF, 0603 | No PixArt counterpart. TI: output "1 uF or larger" (p.16). | Added in v0.3 for the regulator. C1 and C2 already give 2.86 uF effective on +1V8 (0805 C1), which meets the TI quote on its own. | removable |
| R1 | 10k, 0603 | None. PixArt Fig. 6 shows no pull-up (p.5). The datasheet quotes no internal pull-up value (pp.2, 5, 7). | Holds nRESET high when the host leaves the line open. See "Input lines". | needed |

13 of 13 parts have a status: 12 needed (U1, U2, J2, C1 to C8, R1) and 1 removable (C9). Several needed parts can use a smaller package (0402), as the variant lists show.

**Hypotheses tested for the reduced variant**

The floor for a merged node is 50 % of the sum of the Fig. 6 nominals on that net.

| Hypothesis | Math | Result |
|---|---|---|
| 0402 for the 100 nF and 10 nF parts (C2, C3, C4, C5, C7) | Effective 80.5 to 82.3 nF and 8.3 nF against floors of 50 nF and 5 nF. | **Accepted.** Subject to the 0.5 mm spacing rule in the layout step. |
| Merge C3 and C8 on VIN | The VIN node floor is 50 nF (C15). C8 alone gives 0.655 uF. | **Rejected.** C3 is a Fig. 6 element at the VDDIO pin, 6.5 mm from it on v0.3, and C8 sits 9.5 mm away. No source gives a distance, so the HF function of C3 has no quoted minimum. Margin wins. |
| Merge C2, C9 and C1 on +1V8 | The +1V8 floor is 1.7 uF (50 % of 3.3 uF + 100 nF). C1 alone gives 2.78 uF at 0805 and meets the TI 1 uF quote. | **Accepted for C9 only.** C9 has no Fig. 6 counterpart. C2 stays, because it is the Fig. 6 element at the VDD pin and has no quoted removal limit. |
| Drop C7 on VCP | C6 alone: 5.01 uF against a floor of 5.005 uF for the VCP node. | **Rejected.** No margin, and C6 itself has none at 4.2 V. |
| C8 in 0402 | Effective 0.45 uF at 3.3 V against the TI range of 0.1 to 1 uF. | **Accepted.** The floor of C8 is the TI quoted minimum of 0.1 uF (p.16), because C8 has no Fig. 6 nominal. 0.45 uF is 4.5 times that floor. Offered in `reduced`. `ref-values` keeps 0603 (no change from v0.3, 0.655 uF). |

**Placement note.** On v0.3 the output capacitors C1, C2 and C9 sit 16.6 to 17.4 mm from the U2 output pin, and TI asks for them "as close as possible to the device" (p.19). The input capacitor C8 is 4.4 mm from U2. This is a layout item for the size study.

## Variants

Both variants are separate board files. The floor is the 50 % rule of "Capacitors". Every cell is checked against the derating tables above. The part numbers are Samsung unless noted, and the final BOM step checks stock and second sources.

### Variant `ref-values`

Every v0.3 value is kept, including C8 and C9. Only packages change.

| Ref | v0.3 | `ref-values` | Part | Effective | Change |
|---|---|---|---|---|---|
| C1 | 3.3 uF 0805 | 3.3 uF 0805 | TDK C2012X7R1C335KT000N, as in v0.3 | 2.78 uF (stand-in curve) | none (0603 X5R passes at 2.08 uF, kept as a layout option) |
| C2 | 100 nF 0603 | 100 nF 0402 | CL05B104KB5NNN, X7R 50 V | 82.3 nF | package |
| C3 | 100 nF 0603 | 100 nF 0402 | CL05B104KB5NNN | 80.5 nF | package |
| C4 | 100 nF 0603 | 100 nF 0402 | CL05B104KB5NNN | 82.3 nF | package |
| C5 | 10 nF 0603 | 10 nF 0402 | CL05B103KB5NNN, X7R 50 V | 8.3 nF | package |
| C6 | 10 uF 0805 | 10 uF 0805 | CL21B106KOQNNN, X7R 16 V | 5.01 uF at 4.2 V | none |
| C7 | 10 nF 0603 | 10 nF 0402 | CL05B103KB5NNN | 8.3 nF | package |
| C8 | 1 uF 0603 | 1 uF 0603 | CL10A105KB8NNN, X5R 50 V | 0.655 uF | none (0402 also passes the 0.1 uF floor; it is used in `reduced`) |
| C9 | 1 uF 0603 | 1 uF 0402 | CL05A105KA5NNN, X5R 25 V | 0.61 uF | package |
| R1 | 10k 0603 | 10k 0402 | any 0402 10k 1 % | - | package |
| U1, U2, J2 | - | unchanged | - | - | none |

13 parts. 0 capacitors below the floor. Seven packages change (C2, C3, C4, C5, C7, C9, R1).

### Variant `reduced`

Values are cut only where the datasheet math allows it. The floor is fixed at 50 % of the Fig. 6 nominal. For C8 and C9, which have no Fig. 6 value, the floor is the same as in `ref-values`: the TI quoted minimum for the rail (VIN 0.1 uF, +1V8 1 uF), checked on the rail total. C8 in 0402 (0.45 uF) is above its floor.

| Ref | v0.3 | `reduced` | Part | Effective | Change |
|---|---|---|---|---|---|
| C1 | 3.3 uF 0805 | 3.3 uF 0805 | as in `ref-values` | 2.78 uF | none |
| C2 | 100 nF 0603 | 100 nF 0402 | CL05B104KB5NNN | 82.3 nF | package |
| C3 | 100 nF 0603 | 100 nF 0402 | CL05B104KB5NNN | 80.5 nF | package |
| C4 | 100 nF 0603 | 100 nF 0402 | CL05B104KB5NNN | 82.3 nF | package |
| C5 | 10 nF 0603 | 10 nF 0402 | CL05B103KB5NNN | 8.3 nF | package |
| C6 | 10 uF 0805 | 10 uF 0805, 16 V kept | CL21B106KOQNNN | 5.01 uF at 4.2 V | none |
| C7 | 10 nF 0603 | 10 nF 0402 | CL05B103KB5NNN | 8.3 nF | package |
| C8 | 1 uF 0603 | 1 uF 0402 | CL05A105KA5NNN, X5R 25 V | 0.45 uF at 3.3 V | package |
| C9 | 1 uF 0603 | **removed** | - | C1 and C2 give 2.86 uF on +1V8 | part removed |
| R1 | 10k 0603 | 10k 0402 | any 0402 10k 1 % | - | package |
| U1, U2, J2 | - | unchanged | - | - | none |

12 parts (one fewer than v0.3). 0 capacitors below the floor (C8 is at 0.45 uF against its 0.1 uF floor, which leaves less margin than 0603; switch C8 to 0603 CL10A105KB8NNN to regain it). C6 stays 0805 and 16 V, because 0603 and 0402 fail at every VCP and the 16 V X7R part is the best 0805 option found. No capacitor value is cut: each Fig. 6 value is kept, and the only part cut is C9, which has no Fig. 6 counterpart.

**Risks of `reduced`.** The +1V8 rail loses its capacitor nearest to U1 (C9 was 2.8 mm from VDD, C2 is 4.2 mm and C1 6.0 mm). Its output capacitors then come to 2.86 uF in total. C8 at 0402 keeps 45 % of its value at 3.3 V (0.45 uF), still inside the TI input range of 0.1 to 1 uF. Option for the user: keep C8 at 0603 for more margin.

## Reference circuit check

The reference is the PixArt PMW3610DM-SUDU datasheet (`lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf`). Fig. 6 on page 5 is the application schematic. The pin table is on page 2 and the limits are in Tables 1, 2 and 4 on pages 6 and 7. Fig. 6 names the sensor block capacitors C10 to C13 and C15 to C17. The notes under the figure give the capacitor rules and the layout rule. The check ran on 2026-12-24 against the schematic netlist and the board file.

Fig. 6 shows no capacitor value for the regulator side that applies here. Its regulator block is a different, adjustable 1.9 V part (R1 430k, R2 150k, 2 x 100 nF and 2 x 4.7 uF/10 V on the output). The sensor block is the reference for this board.

| # | Fig. 6 element | Page | This board | Result | Decision |
|---|---|---|---|---|---|
| 1 | +VCSEL (pin 1) and PASS_T (pin 10) joined, C12 10 nF to GND | 5 | Net +VCSEL joins U1.1 and U1.10. C5 is 10 nF X7R, 50 V. | match | - |
| 2 | -VCSEL (pin 16) joined to XYLASER (pin 15) | 5 | One net joins U1.15 and U1.16 | match | - |
| 3 | VDD (pin 14): C16 100 nF and C17 3.3 uF/16 V to GND | 5 | +1V8 has C2 100 nF and C1 3.3 uF. C9 1 uF is extra. | match, plus one extra part | C9 added for the TLV743P output capacitor guidance (regulator section below). C9 is removable: see "Parts". |
| 4 | VDDIO (pin 6) on the VDD_SENSOR rail with C15 100 nF | 5 | VDDIO is VIN (3.0 to 3.3 V) with C3 100 nF. Fig. 6 puts VDDIO on the 1.9 V rail. | difference | Accepted. VDDIO may be 1.7 to 3.3 V (Table 2, page 6). The host talks 3.3 V logic. |
| 5 | CP (12) to CN (13): C13 100 nF X7R | 5 | C4 100 nF X7R, 50 V | match | - |
| 6 | VCP (9): C10 10 uF X7R and C11 10 nF X7R | 5 | C6 10 uF X7R 16 V and C7 10 nF X7R 50 V | match | - |
| 7 | Capacitor rule (a): surface mount | 5 | All C1 to C9 are surface mount | match | - |
| 8 | Capacitor rule (b): X7R on C10, C11, C13 | 5 | C4, C6, C7 are X7R | match | - |
| 9 | Capacitor rule (c): tolerance +/-10 % | 5 | C4, C6, C7 are K grade (+/-10 %) | match | - |
| 10 | Capacitor rule (d): rated working voltage 6.3 V to 16 V | 5 | C6 is 16 V. C4 and C7 are 50 V. | difference (C4, C7) | Accepted. A higher rating gives less bias loss (C4 +1.1 %, C7 +1.0 % at the working voltage, `lib/bias-curves/`). The 16 V 0402 option for C4 is also listed in the study below. |
| 11 | NC (pin 4) marked with a cross | 5 | Pin 4 is not connected (`unconnected-(U1-NC-Pad4)`) | match | - |
| 12 | GND (pin 11) to ground | 5 | U1.11 on GND | match | - |
| 13 | SDIO, SCLK, NCS, NRESET, MOTION go straight to the host, with no pull-up and no series part | 5 | Same, except R1 10k from nRESET to VDDIO | difference | Accepted. Keep R1: the datasheet quotes no internal pull-up value (input study below). |
| 14 | Supply rise time 1 ms or longer, 0 to VDD | 6 | +1V8 rise is about 0.44 ms when VIN steps | difference | Open item (regulator section below). |
| 15 | VDD is 1.7 to 2.1 V, 1.8 V typical, with 100 mVpp noise included | 6 | TLV74318 output 1.8 V +/-1.4 % (1.775 to 1.825 V) | match | - |
| 16 | Load capacitance on SDIO and MOTION 100 pF maximum | 6 | The cable and J2 load these lines. No ESD part is fitted. | match | Re-check when an ESD array is chosen. |
| 17 | Pin 1 and package pin out, 16 pins | 2 | U1 footprint follows Fig. 5 of the datasheet (`lib/pmw3610/PMW3610DM-SUDU.kicad_mod`) | match | - |
| 18 | Layout note: CN, CP and VCP traces short and direct, less than 5 mm long | 5 | CN 3.10 mm, CP 4.50 mm, VCP 3.24 mm to C7 and 5.16 mm to C6 (measured pad centre to pad centre along the tracks) | difference (VCP to C6, 0.16 mm too long) | Fixed in both variants: the rule is a hard DRC rule and the nets are 1.7, 1.6 and 3.8 mm (see "Size study"). The root board keeps the difference. |
| 19 | Layout note: CN, CP and VCP traces wider than 20 mil (0.508 mm) | 5 | All three are 0.20 mm (7.9 mil) | difference | Fixed in both variants: 0.508 mm tracks, a hard DRC rule (see "Size study"). The root board keeps the difference. |
| 20 | Fig. 5 cutout and pad drawing | 4 | Slot and 16 pin holes differ by 0.000 mm from the PixArt reference model (see "Footprint check") | match | - |

Not in Fig. 6 and added on this board: C8 1 uF on VIN, C9 1 uF on +1V8, R1 and the regulator U2. C8 and C9 follow the TLV743P guidance (regulator section).

**Layout note measurements** (baseline v0.3, `pmw3610_breakout.kicad_pcb`, 141 track segments, read on 2026-12-24):

| Net | Pads | Track length | Width | Layers |
|---|---|---|---|---|
| CN | U1.13 to C4.2 | 3.10 mm | 0.20 mm | F.Cu |
| CP | U1.12 to C4.1 | 4.50 mm | 0.20 mm | B.Cu, one via, F.Cu |
| VCP | U1.9 to C7.1 | 3.24 mm | 0.20 mm | F.Cu |
| VCP | U1.9 through C7.1 to C6.1 | 5.16 mm | 0.20 mm | F.Cu |

Length counts the track from pad centre to pad centre and ignores the pad itself and the via barrel.

**Pad gap for the width rule.** Adjacent U1 pads are 1.10 mm wide on a 1.78 mm pitch, so the gap between them is 0.68 mm. A 0.508 mm track plus 0.15 mm clearance on both sides needs 0.808 mm, so a track of that width cannot pass between two U1 pads. CN and CP each start on their own pad and leave straight away from the row, so the rule can hold. The track must be 0.508 mm wide from the pad edge on. A 0402 pad is 0.50 mm wide, so the 0.508 mm track is a little wider than the pad it joins and needs a short neck. The size study shows that the rule holds on both variants.

## Capacitors

**Requirements**
- Fig. 6 asks for X7R, +/-10 % parts, rated 6.3 V to 16 V, on C4, C6 and C7 (page 5).
- The datasheet gives nominal values and no minimum. The floor used here is my own: the effective capacitance, after DC bias, tolerance, temperature and aging, must be 50 % or more of the Fig. 6 nominal. PixArt does not state it. The floor does not scale with a new value.
- The TLV743P datasheet recommends an output capacitor of 1 uF or more and an input capacitor of 0.1 to 1 uF, both X5R or X7R (page 16).
- C8 and C9 have no Fig. 6 nominal. One rule covers both: the floor is the TI quoted minimum for the rail the part sits on, checked on the rail total after derating. VIN (C8 + C3) must reach 0.1 uF (input range, p.16). +1V8 (C1 + C2 + C9) must reach 1 uF (output, p.16). No capacitor is judged against a floor of its own making. The rail totals are below.

**Derating method.** Effective value = nominal x (1 + bias change) x tolerance factor x temperature factor x aging factor.
- Bias change: read from the Samsung curve for the part at the working voltage. The curves are typical data at 25 C and 1 kHz, linear between points.
- Tolerance factor: 0.90 for +/-10 %. The 0402 10 uF X5R part is +/-20 %, so it uses 0.80.
- Temperature factor: the worst change of the Samsung temperature chart (0 V bias) between 0 C and 40 C, the operating range in Table 2 of the PixArt datasheet. It is between -0.6 % and -4.4 %, and each curve file stores it as `tcc_worst_0_40C_percent`.
- Aging factor: 0.95 for X7R and 0.90 for X5R. These two numbers are assumptions (about 2 % per decade-hour for X7R and 4 % for X5R, over roughly 300 hours after soldering). The Samsung pages do not state an aging rate.
- Every curve file in `lib/bias-curves/` has a source URL, a retrieval date and a rated voltage. A file without a rated voltage is rejected.

**Working voltages used:** VIN 3.3 V, +1V8 up to 2.1 V (the sensor limit, Table 2), VDDIO 3.3 V, CP to CN 2.1 V, and VCP and +VCSEL up to 4.2 V. The 4.2 V figure is my estimate: twice the 2.1 V sensor limit. PixArt gives no VCP voltage. The regulator holds +1V8 at 1.825 V at most (1.8 V +1.4 %), so an ideal doubler would give 3.65 V. I use 4.2 V as the design basis because I have no PixArt source for the pump.

**Results.** One row per capacitor and size. "Pass" means the effective value is at or above the floor. The row marked BOM is the part on the board, and 0805, 0603 and 0402 rows are the size candidates. The C1 part on the board is the TDK C2012X7R1C335KT000N (X7R, 16 V). TDK publishes its bias curve only in an interactive tool, so no file is saved for it. The Samsung 10 V curve of the same size and value stands in. A 16 V part loses no more at the same voltage, so the stand-in is the safer figure.

| Ref | Fig. 6 nominal | Working V | Floor (50 %) | Size and part | Rated V, dielectric | Bias change | Derated total | Effective | Result |
|---|---|---|---|---|---|---|---|---|---|
| C1 | 3.3 uF | 2.1 V | 1.65 uF | 0805 CL21B335KPFNNN **BOM size** (TDK part, Samsung 10 V curve used as proxy) | 10.0 V, X7R | -0.2 % | 84.2 % | 2.78 uF | pass |
| C1 | 3.3 uF | 2.1 V | 1.65 uF | 0603 CL10A335KP8NNN | 10.0 V, X5R | -21.5 % | 62.9 % | 2.08 uF | pass |
| C1 | 3.3 uF | 2.1 V | 1.65 uF | 0402: no 3.3 uF part found in the Samsung catalogue | - | - | - | - | **fail** (no part) |
| C2 | 100 nF | 2.1 V | 50.0 nF | 0603 CL10B104KB8NNN **BOM** | 50.0 V, X7R | +1.1 % | 85.8 % | 85.8 nF | pass |
| C2 | 100 nF | 2.1 V | 50.0 nF | 0805 CL21B104KBCNNN | 50.0 V, X7R | +2.0 % | 84.0 % | 84.0 nF | pass |
| C2 | 100 nF | 2.1 V | 50.0 nF | 0402 CL05B104KB5NNN | 50.0 V, X7R | -1.2 % | 82.3 % | 82.3 nF | pass |
| C2 | 100 nF | 2.1 V | 50.0 nF | 0402 CL05B104KO5NNN | 16.0 V, X7R | -1.0 % | 84.2 % | 84.2 nF | pass |
| C3 | 100 nF | 3.3 V | 50.0 nF | 0603 CL10B104KB8NNN **BOM** | 50.0 V, X7R | +1.1 % | 85.8 % | 85.8 nF | pass |
| C3 | 100 nF | 3.3 V | 50.0 nF | 0805 CL21B104KBCNNN | 50.0 V, X7R | +2.4 % | 84.3 % | 84.3 nF | pass |
| C3 | 100 nF | 3.3 V | 50.0 nF | 0402 CL05B104KB5NNN | 50.0 V, X7R | -3.3 % | 80.5 % | 80.5 nF | pass |
| C3 | 100 nF | 3.3 V | 50.0 nF | 0402 CL05B104KO5NNN | 16.0 V, X7R | -3.9 % | 81.7 % | 81.7 nF | pass |
| C4 | 100 nF | 2.1 V | 50.0 nF | 0603 CL10B104KB8NNN **BOM** | 50.0 V, X7R | +1.1 % | 85.8 % | 85.8 nF | pass |
| C4 | 100 nF | 2.1 V | 50.0 nF | 0805 CL21B104KBCNNN | 50.0 V, X7R | +2.0 % | 84.0 % | 84.0 nF | pass |
| C4 | 100 nF | 2.1 V | 50.0 nF | 0402 CL05B104KB5NNN | 50.0 V, X7R | -1.2 % | 82.3 % | 82.3 nF | pass |
| C4 | 100 nF | 2.1 V | 50.0 nF | 0402 CL05B104KO5NNN | 16.0 V, X7R | -1.0 % | 84.2 % | 84.2 nF | pass |
| C5 | 10 nF | 4.2 V | 5.0 nF | 0603 CL10B103KB8NNN **BOM** | 50.0 V, X7R | +1.0 % | 83.2 % | 8.3 nF | pass |
| C5 | 10 nF | 4.2 V | 5.0 nF | 0805 CL21B103KBANNN | 50.0 V, X7R | +2.4 % | 83.8 % | 8.4 nF | pass |
| C5 | 10 nF | 4.2 V | 5.0 nF | 0402 CL05B103KB5NNN | 50.0 V, X7R | +0.1 % | 83.1 % | 8.3 nF | pass |
| C7 | 10 nF | 4.2 V | 5.0 nF | 0603 CL10B103KB8NNN **BOM** | 50.0 V, X7R | +1.0 % | 83.2 % | 8.3 nF | pass |
| C7 | 10 nF | 4.2 V | 5.0 nF | 0805 CL21B103KBANNN | 50.0 V, X7R | +2.4 % | 83.8 % | 8.4 nF | pass |
| C7 | 10 nF | 4.2 V | 5.0 nF | 0402 CL05B103KB5NNN | 50.0 V, X7R | +0.1 % | 83.1 % | 8.3 nF | pass |
| C8 | 1 uF (none in Fig. 6) | 3.3 V | 0.10 uF (TI) | 0603 CL10A105KB8NNN **BOM** | 50.0 V, X5R | -18.4 % | 65.5 % | 0.65 uF | pass |
| C8 | 1 uF (none in Fig. 6) | 3.3 V | 0.10 uF (TI) | 0805 CL21B105KBFNNN | 50.0 V, X7R | -0.2 % | 84.5 % | 0.84 uF | pass |
| C8 | 1 uF (none in Fig. 6) | 3.3 V | 0.10 uF (TI) | 0402 CL05A105KA5NNN | 25.0 V, X5R | -43.5 % | 45.3 % | 452.8 nF | pass |
| C8 | 1 uF (none in Fig. 6) | 3.3 V | 0.10 uF (TI) | 0402 CL05A105KO5NNN | 16.0 V, X5R | -52.6 % | 37.7 % | 377.4 nF | pass |
| C9 | 1 uF (none in Fig. 6) | 2.1 V | 1 uF (TI, rail total) | 0603 CL10A105KB8NNN **BOM** | 50.0 V, X5R | -7.2 % | 74.5 % | 0.74 uF | pass |
| C9 | 1 uF (none in Fig. 6) | 2.1 V | 1 uF (TI, rail total) | 0805 CL21B105KBFNNN | 50.0 V, X7R | +0.8 % | 85.3 % | 0.85 uF | pass |
| C9 | 1 uF (none in Fig. 6) | 2.1 V | 1 uF (TI, rail total) | 0402 CL05A105KA5NNN | 25.0 V, X5R | -24.2 % | 60.8 % | 0.61 uF | pass |
| C9 | 1 uF (none in Fig. 6) | 2.1 V | 1 uF (TI, rail total) | 0402 CL05A105KO5NNN | 16.0 V, X5R | -31.9 % | 54.2 % | 0.54 uF | pass |

- No 0402 part of 3.3 uF X7R or X5R was found in the Samsung catalogue (searched 2026-12-24 by part number). C1 in 0402 is not available.
- C1 at 0603 is X5R 10 V and passes at 62.9 %. The policy to keep C1 at 0805 stays a decision for the part list.
- C8 at 0402 passes its 0.1 uF floor at 3.3 V (0.45 uF, 45.3 % of nominal). C9 at 0402 (0.61 uF) keeps the +1V8 total at 3.47 uF with C1 and C2, above the 1 uF rail floor.
- 100 nF and 10 nF parts pass in all three sizes at the working voltages.

**C6 (VCP reservoir, 10 uF, floor 5 uF)**

C6 is the one sensitive part. The sweep below uses the same derating, with VCP at 3.65 V (ideal doubler on the regulator's upper limit), 4.2 V (design basis), 5.0 V, 6.3 V and the rated voltage of each part.

| Size and part | Rated V, dielectric | VCP | Bias change | Derated total | Effective | Result |
|---|---|---|---|---|---|---|
| 0805 CL21B106KOQNNN **BOM** | 16 V, X7R | 3.65 V | -33.8 % | 55.5 % | 5.55 uF | pass |
| 0805 CL21B106KOQNNN **BOM** | 16 V, X7R | 4.2 V | -40.2 % | 50.1 % | 5.01 uF | pass, no margin |
| 0805 CL21B106KOQNNN **BOM** | 16 V, X7R | 5.0 V | -48.4 % | 43.2 % | 4.32 uF | **fail** |
| 0805 CL21B106KOQNNN **BOM** | 16 V, X7R | 6.3 V | -58.8 % | 34.6 % | 3.46 uF | **fail** |
| 0805 CL21B106KOQNNN **BOM** | 16 V, X7R | 16 V (rated) | -86.6 % | 11.2 % | 1.12 uF | **fail** |
| 0805 CL21A106KOQNNN | 16 V, X5R | 3.65 V | -36.3 % | 51.3 % | 5.13 uF | pass |
| 0805 CL21A106KOQNNN | 16 V, X5R | 4.2 V | -43.2 % | 45.8 % | 4.58 uF | **fail** |
| 0805 CL21A106KOQNNN | 16 V, X5R | 5.0 V | -51.6 % | 39.0 % | 3.90 uF | **fail** |
| 0805 CL21B106KPQNNN | 10 V, X7R | 3.65 V | -36.8 % | 52.9 % | 5.29 uF | pass |
| 0805 CL21B106KPQNNN | 10 V, X7R | 4.2 V | -43.7 % | 47.1 % | 4.71 uF | **fail** |
| 0805 CL21B106KPQNNN | 10 V, X7R | 10 V (rated) | -77.8 % | 18.6 % | 1.86 uF | **fail** |
| 0603 CL10A106KP8NNN | 10 V, X5R | 3.65 V | -60.0 % | 31.7 % | 3.17 uF | **fail** |
| 0603 CL10A106KP8NNN | 10 V, X5R | 4.2 V | -65.4 % | 27.4 % | 2.74 uF | **fail** |
| 0603 CL10A106KP8NNN | 10 V, X5R | 5.0 V | -71.7 % | 22.4 % | 2.24 uF | **fail** |
| 0603 CL10A106KP8NNN | 10 V, X5R | 10 V (rated) | -88.8 % | 8.9 % | 0.89 uF | **fail** |
| 0402 CL05A106MP5NUN (NRND, +/-20 %) | 10 V, X5R | 3.65 V | -66.3 % | 24.0 % | 2.40 uF | **fail** |
| 0402 CL05A106MP5NUN (NRND, +/-20 %) | 10 V, X5R | 4.2 V | -71.0 % | 20.7 % | 2.07 uF | **fail** |
| 0402 CL05A106MP5NUN (NRND, +/-20 %) | 10 V, X5R | 10 V (rated) | -90.3 % | 6.9 % | 0.69 uF | **fail** |

- **C6 in 0603 and 0402 fails at every VCP**, even at 3.65 V, as expected. C6 stays 0805.
- The BOM part passes up to a VCP of 4.21 V. At 4.2 V the effective value is 5.01 uF against a floor of 5.00 uF. There is no margin there, and the result depends on my aging assumption. With tolerance alone (no temperature or aging) the part keeps 53.8 % at 4.2 V.
- It fails at 5.0 V and 6.3 V. PixArt gives no VCP voltage, so I cannot rule those out. Decision: keep the 0805 X7R 16 V part. It is the best part found in that size (the X5R 16 V and X7R 10 V parts lose more). The risk is open until a source for VCP exists, and the remedy is a second 10 uF in parallel.
- No part with a higher rating in 0805 was found that loses less. The 25 V X5R part that SideraKB used loses about the same (41.8 % at 4.2 V, no derating).
- The original 10 uF X7R curve gives 48.4 % loss at 5.0 V and 58.8 % at 6.3 V. These two numbers match the earlier study of this board.

**Rail totals after derating.** +1V8 holds C1 (2.78 uF with the stand-in curve) + C2 (0.086 uF) + C9 (0.745 uF), which is 3.61 uF. VIN holds C8 (0.655 uF) + C3 (0.086 uF), which is 0.74 uF. Both meet the TLV743P guidance (output 1 uF or more, input 0.1 to 1 uF).

**Notes**
- The orderable parts add a packaging letter: `...NNNC` for 0603, `...NNNE` for 0805.
- `lib/bias-curves/<part>.json` stores each curve: the change in percent against DC volts. The three curves of the earlier study (CL10A105KB8NNN, CL10B103KB8NNN, CL10B104KB8NNN, CL21B106KOQNNN, CL21B335KPFNNN) keep their points from 2026-12-23. The new files are from 2026-12-24.
- The 0402 100 nF part is listed twice (50 V and 16 V) because the 16 V part is also made in 0402. Both pass.

## Input lines

This section studies the five host lines: nCS, SCLK, SDIO, MOTION and nRESET. It checks each line in four host states against the absolute maximum input voltage of VDDIO + 0.5 V (Table 1, page 6). The limit is 3.5 V at VIN = 3.0 V and 3.8 V at VIN = 3.3 V. VDDIO is VIN.

**Assumptions about the host** (stated here because the board has no other source for them):
- The host logic level is 3.3 V at most.
- The SPI clock is 2 MHz at most (Table 2, page 6).
- The host keeps VIN on, while its GPIOs may float, for example during boot or after a reset.
- VIN and the host logic supply are the same 3.3 V rail.

**The four states**
1. VIN on, GPIO driven.
2. VIN on, GPIO high impedance.
3. VIN off, GPIO driven high.
4. Power ramp (VIN rising, GPIO following the host supply).

**Findings that apply to all lines**
- Page 2 and Table 4 (page 7) give no internal pull-up or pull-down for any input. The datasheet quotes input leakage only: +/-1 uA typical and +/-10 uA maximum at 0.7 x VDDIO for SCLK and SDIO. The earlier statement that the sensor has an internal nRESET pull-up has no quoted source in this datasheet. R1 stays.
- The datasheet has no power-up sequence for VDD against VDDIO and no value for the clamp current of the input pins. State 3 and the ramp cannot be bounded in current.
- The sensor's outputs (SDIO when it reads, MOTION) swing to VDDIO (VOH 0.8 x VDDIO or more at -1 mA, Table 4). They are push-pull.

| Line | 1. VIN on, driven | 2. VIN on, high impedance | 3. VIN off, host high | 4. Power ramp | Decision |
|---|---|---|---|---|---|
| nCS (input) | High 3.3 V is under 3.5 V. Pass. | **Floats.** No pull-up on the board or in the sensor. A floating nCS can sit between the logic levels, so the sensor may take part in the SPI traffic of other signals and draw shoot-through current. | 3.3 V on a pin whose limit is 0.5 V (VDDIO = 0). Limit exceeded. The clamp current is limited only by the host driver. The current also back-powers VIN, U2 and the sensor. | The host rail ramps with VIN, so the pin follows VDDIO. Pass, as long as the host keeps nCS low or high impedance while its own rail is below the sensor rail. | Pull-up needed: **yes, recommended.** Listed as an item for the user. Not added. |
| SCLK (input) | Pass | Floats, but the sensor ignores the clock while nCS is high (assumed, the datasheet text has no serial port timing section). Shoot-through current when the pin sits mid-rail is not quoted. | Limit exceeded, as for nCS | Pass | No pull-up. Rule for the host: drive SCLK low or leave it high impedance only while nCS is high. |
| SDIO (bidirectional) | Pass. The sensor drives it only during a read. | Floats while idle. Same note as SCLK. | Limit exceeded, as for nCS | Pass | No pull-up. A pull-up on a push-pull data wire would load the read. |
| MOTION (output) | The sensor drives it to VDDIO at most. The host input must tolerate 3.3 V. Pass. | The sensor drives the line, so nothing floats on the sensor side. | The sensor is off, so the line is low or open. The host input sees no voltage above the host rail. Pass. | Pass, no extra stress | No pull-up. Push-pull output. |
| nRESET (input) | Pass. R1 10k is 0.33 mA when the host drives low. | R1 holds the line high. Pass. | 3.3 V into R1 (10k) and then VDDIO: about 0.33 mA, current limited by R1. The input pin limit is still exceeded. | R1 follows VDDIO. Pass. | **R1 stays.** No quoted value for an internal pull-up allows its removal. |

**Decisions**
- nCS is the only line with a real risk in state 2. A pull-up to VDDIO (about 100k, one part) on nCS removes it. The part is not added now, because it costs board area. The item goes to the user. A host that sets nCS high in its boot code, or that enables the internal pull-up of its GPIO, gives the same result with no part.
- State 3 exceeds the absolute maximum on every host-driven line (nCS, SCLK, SDIO, nRESET). A pull-up does not change that. The fix is a host rule: switch the GPIOs to low or high impedance before VIN is removed, and keep VIN on whenever a GPIO can be high. The board adds no part for it.
- Floating SCLK and SDIO in state 2 may draw shoot-through current. The quantity is not quoted. It is a measurement for the bring-up, which is not part of this work.
- Cable capacitance counts toward the 100 pF load limit on SDIO and MOTION (Table 2, page 6). An ESD array adds to it.

## Regulator and rise time

Source: `lib/tlv743p/TLV743P_datasheet.pdf` (SBVS310C, June 2019). Page numbers are the printed page numbers. See `lib/tlv743p/SOURCE.md`.

**Capacitor limits, quoted.**
- Output: "An output capacitance of 1 uF or larger generally provides good dynamic response", X5R or X7R (page 16). The first page lists stable operation with a 1 uF ceramic output capacitor. No maximum output capacitance is quoted, and no minimum for stability.
- Input: "connect a 0.1-uF to 1-uF capacitor from IN to GND" (page 16). An input capacitor is not required for stability.
- The test conditions use CIN = COUT = 1 uF (pages 6 and 7).
- Effective values on this board: output 3.61 uF (C1 + C2 + C9, after derating), input 0.74 uF (C8 + C3). Both are in range. The nominal input value of 1.1 uF is a little over the 1 uF guidance. It is a recommendation, not a limit, and the effective value is inside it.

**What the 1 ms rule applies to.** Table 2 (page 6) lists the supply rise time with a minimum of 1 ms and the note "0 to VDD". So it applies to VDD, which is +1V8 on this board. The table gives no rise time for VDDIO. VDDIO follows VIN, which the host controls. The check below is for VDD, and VDDIO is stated as not specified.

**Start-up with C1, C2 and C9 on the output.**
- Startup time from EN to 98 % of the output: typical 250 us for a 1 V output and 800 us for 3.3 V, at 1 uF and no load (page 7).
- Linear interpolation to 1.8 V gives about 440 us to 98 % (1.76 V). Fig. 28 (page 12), the TLV74318 startup with EN, shows the same order of time, about 0.4 to 0.5 ms.
- EN is tied to IN on this board, so the start is set by the VIN ramp. If VIN steps fast, the rise of +1V8 is about 0.44 ms.
- More output capacitance does not slow the start. The start is a controlled ramp. At 3.6 uF and 4 V/ms the charge current is about 15 mA, much lower than the minimum current limit of 360 mA (page 7). A rise of 1 ms or more would need about 100 uF or a VIN ramp slower than about 1.8 V per ms.
- Result: **the 1 ms rule fails** for a stepped VIN (0.44 ms against 1 ms). It passes only if the host supply rises through VDD in 1 ms or more. The reference regulator in Fig. 6 gives no rise time either, so the rule is not shown to hold there.
- Decision: recorded as a difference and left open. No part is added. The question to the user, whether the host rail rises slowly enough (a measurement on the host), is open and goes to the final report.

**Dropout at VIN = 3.0 V.**
- The output is 1.8 V, so the headroom is 1.2 V. The dropout at 300 mA is 300 mV maximum for a 1.8 to 2.5 V output over -40 to 125 C (page 6). The sensor draws 0.6 mA (Table 4, page 7), far below that.
- The datasheet notes that the dropout is not valid at room temperature because the undervoltage lock-out engages first: it releases at 1.4 V and drops out at 1.25 V (page 6).
- Output accuracy is +/-1.4 % over temperature (page 6): 1.775 V to 1.825 V. The sensor VDD window is 1.7 to 2.1 V including 100 mVpp noise (Table 2, page 6). The margin is 75 mV below and 275 mV above.
- Result: **pass.** Even at the 300 mA rating, VIN could fall to about 2.1 V (1.8 V + 0.3 V) before the output leaves regulation. At the sensor's own load the output stays above 1.7 V while VIN is above about 1.75 V.

## Mechanical constraints

**Sources.** The PixArt datasheet (`lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf`, Fig. 5 on page 4) and the LM18-LSI datasheet (`lib/pmw3610/LM18-LSI_datasheet.pdf`, Figs. 1 to 3). The CadQuery model in `lib/pmw3610/` is unofficial. The datasheet figures win where they differ.

**Frame.** The footprint origin is the midpoint of the two pad rows in Y. Pin 1 is at (6.168, -5.35) in KiCad coordinates, with Y pointing down. The origin is 2.988 mm left of the optical centre. In the CAD frame the PCB top is Z = 0, the PCB is 1.6 mm thick, the lens faces down, and CAD Y = -KiCad Y.

| Item | Value | Source |
|---|---|---|
| Pad rows | 2 rows of 8 at Y = -5.35 and +5.35 | Fig. 5 |
| Pad pitch | 1.78 mm. Row 2 shifts 0.89 mm. | Fig. 5 |
| Holes | 16 x 0.70 mm drill with a 1.10 mm pad | Fig. 5 |
| Slot (through cutout) | 16.96 x 8.60 mm. X from -8.012 to 8.948, Y from -4.30 to +4.30. | Fig. 5 |
| Pad copper to slot | 0.50 mm in Y | derived |
| Lens outline | 12.90 x 8.25 mm | LM18 Fig. 1 |
| Lens reference plane | 5.00 mm below the PCB top | CAD, LM18 Fig. 2 |
| Lead tip depth | 1.21 mm below the PCB bottom face | CAD |
| Sensor leads | 0.5 x 0.2 mm | CAD |

**No PCB holes for the lens posts.** The lens locates on the housing base plate, and the posts end in the sensor package. Evidence:
1. Fig. 5 of the PMW3610 shows only the 16 pin holes and one cutout.
2. LM18-LSI Fig. 1 puts the posts on the sensor side, 0.95 to 2.70 mm above the PCB top. A hole in the PCB would catch nothing.
3. LM18-LSI Fig. 2 shows the lens passing through the cutout from the base plate.
4. LM18-LSI Fig. 3 shows a customer base plate that carries the locating features.

The remaining risk is the mating geometry inside the sensor package. PixArt does not publish it.

**The board does not depend on the ball size.** Window A runs from the ball surface to the lens reference plane. It is 2.2 to 2.6 mm, typical 2.40 mm (LM18 Fig. 2). So the navigation surface is 7.2 to 7.6 mm below the PCB top. The housing must set this gap. Any ball works if the closest ball surface point lies in that window.

**Footprint check.** The footprint comes from `lib/pmw3610/PMW3610DM-SUDU.kicad_mod`. Five edits were made: the footprint name, the description, a 6.2 mm courtyard in Y (instead of 6.5 mm), a lens outline on Dwgs.User, and the two STEP model references. `cad/fit-check.py` compares the slot and the 16 pin holes with the PixArt reference model. Both differ by 0.000 mm.

## Layout

| Item | Value |
|---|---|
| Outline (v0.3) | Rectangle 18.75 x 20.78 mm with 1.0 mm corner radius |
| Net area (outline minus the slot) | 242.9 mm2 |
| Box area | 389.6 mm2 |
| Sides | Two layers, 1.6 mm. All parts on the sensor side. |
| Mounting | Two M2 holes (2.2 mm, non-plated), top right and bottom left |
| Position | Outline centre at the centre of the A5 sheet (105, 74) |
| Rules | 0.15 mm clearance, 0.3 mm copper to edge |

The badjeff PMW3610 board is 15.5 x 30 mm (465 mm2 box). It has a different circuit and connector. The box of this board is 16 % smaller. That is context only.

**Placement.** The top strip holds, from left to right, C3 over R1, the connector J2, the regulator U2, C8 and a mounting hole. The bottom strip holds one row under the pad row: a mounting hole, C7, C6, C5, C4, C9, C2 and C1. Each decoupling cap sits near the sensor pad it serves. Nothing sits on the ball side.

**Slot webs.** The end walls beside the slot are 0.8 mm wide. They carry the +1V8 and +VCSEL tracks and a ground strip from the top strip to the bottom strip.

**Connector direction.** The Hirose model has the cable slot on the side of its hold-down tabs. The signal tails are on the other side. J2 sits at rotation 180 degrees, so the slot faces the top board edge and the tails face the sensor. The v0.1 board had it the other way round. The fit check now probes the model and reports the slot direction. A control run on the old board gave "faces the sensor".

**Corner radius.** 1.0 mm is an assumption. A radius of 1.5 mm also passes DRC. A radius of 2.0 mm fails, because the C3 pad is too close to the arc.

**Reset jumper.** The v0.1 study measured JP2 at +0.97 mm2 in a different layout. In v0.2 I removed JP2 because I estimated a cost of about 30 mm2. That estimate came from the courtyard width. I did not route a v0.2 layout with the jumper. To restore it, add JP2 between nRESET and J2 pin 8 in the schematic, then place the top strip again.

**Smallest board.** A sweep in steps of 0.05 mm found the smallest clean outline. One step narrower or shorter left one net open or one DRC error. The sweep ran with the 1.25 mm pads. The 1.10 mm pads give the router a little more room, and I did not re-run the sweep.

**How it was made.** A script placed the parts and Freerouting 2.6.0 routed the board. A second script rounded the corners. The scripts are not in the repo. Edit the board in KiCad.

### Size study

The study ran on both variants. A trial is a copy of the variant board with a new placement and outline, routed again with Freerouting 2.6.0 (GND routed as a net, then poured), and measured with the same scripts as the baseline: `cad/net_area.py` (outline minus the slot), `mise run drc` (with the layout rules below), the netlist diff and `cad/fit-check.py`. The trial scripts are not in the repo, and the trial copies are deleted. The root board (v0.3) is not changed by the study: the Layout table above and the placement text below describe v0.3.

**Layout rules** (in `variants/<name>/<name>.kicad_dru`, both variants):

| Rule | Value | Type |
|---|---|---|
| 0402 pad edge to the pad edge of any other part | 0.5 mm | `physical_clearance` |
| U2 and J2 pad edge to the pad edge of any other part (U1 pads included) | 1.0 mm | `physical_clearance` |
| M2 screw head keep-out: a 4.0 mm circle around each 2.2 mm hole, so 0.9 mm from the hole edge to any pad, track or via (copper pour and silkscreen are allowed) | 0.9 mm | `physical_clearance` |
| M2 hole edge to the board edge (KiCad does not check a non-plated hole against the outline) | 0.3 mm | `physical_clearance` |
| CN, CP and VCP track width (PixArt layout note, 20 mil) | at least 0.508 mm | `track_width` |
| CN, CP and VCP net length (PixArt layout note, 5 mm) | at most 5 mm per net | `length` |

The 4.0 mm screw head keep-out is read as the diameter of an M2 screw head. The length rule counts every track of the net, so VCP (U1 to C7 and to C6) must fit in 5 mm in total, which is stricter than the datasheet note. The pad gap allows the width rule: a 0.508 mm track leaves a 1.1 mm U1 pad straight on, and a 0402 pad is 0.62 mm wide across the part. Both variants carry a `ChargePump` net class of 0.508 mm so that the router uses the width. A condition that uses `matches` makes KiCad ignore the whole rules file without any message, so the conditions use `==` only.

**Rule tests.** Each rule was tested with a pair on a temporary copy of the final board (other parts removed so that only the pair counts). A violation was never seen at the limit, and one violation was seen 0.001 mm past it:

| Rule | Past the limit | At the limit |
|---|---|---|
| 0402 spacing | 0.499 mm: 1 violation | 0.500 mm: 0 |
| U2 and J2 spacing | 0.999 mm: 1 violation | 1.000 mm: 0 |
| M2 keep-out | 0.899 mm: 1 violation | 0.900 mm: 0 |
| M2 hole to edge | hole 0.001 mm closer: 1 violation | at the limit: 0 |
| CN, CP, VCP width | 0.507 mm: 9 violations (all segments) | 0.508 mm: 0 |
| CN, CP, VCP length | one 5.01 mm track: 1 violation | one 5.00 mm track: 0 |

The same results came out for both variants. The test boards were deleted.

**Baseline** (the boards as made in the variant step, before any trial):

| | `ref-values` | `reduced` |
|---|---|---|
| Outline | 18.75 x 20.78 mm, 1.0 mm corner radius | same |
| Net area (`cad/net_area.py`) | 242.9 mm2 | 242.9 mm2 |
| ERC | 0 violations | 0 violations |
| DRC with the old rules | 0 violations | 0 violations |
| DRC with the layout rules | 29 violations: U2/J2 spacing 14, width 13, length 2 | 26 violations: U2/J2 spacing 11, width 13, length 2 |
| Fit check | no interference, closest passive to the sensor 1.32 mm | same |

The baseline fails the layout rules, so a trial has to pass them to count.

**What limits the size.** The width is the slot plus two end walls: 16.96 mm + 2 x 0.8 mm at least. The top strip is set by J2 (the mouth at the edge, tails 1.0 mm from the U1 pad row). The bottom strip is set by the M2 hole: the U1 courtyard ends 6.2 mm below the origin and the hole courtyard has a radius of 1.35 mm, so a hole centre cannot be above 7.55 mm, and the board must reach 1.43 mm past it. With the hole in the bottom strip, the passives (0402 parts standing up, 0805 parts lying down) have room to spare. Two holes in the top strip do not fit with J2, U2, C8 and C3 between them (it needs 0.05 mm more width and then R1 has to move to the bottom strip), and the router could not finish that trial.

**Trials**, net area against 242.9 mm2 (all with 0402 passives packed under the pad row, C6 and C1 lying down, and GND routed as a net):

| Trial | Variant | Change | Net area | DRC with the layout rules | Fit check |
|---|---|---|---|---|---|
| T1 | `reduced` | Hole top-right and bottom-right, J2 at the left, U2, C8, C3 and R1 in a row at the right | 219.5 mm2 (-9.6 %) | 0 | ok |
| T2 | `reduced` | Hole top-left and bottom-right, J2 near the centre, parts at the right | 219.5 mm2 (-9.6 %) | 0 | ok |
| T3 | `reduced` | T1 with 0.8 mm end walls (18.61 mm wide) | 216.8 mm2 (-10.7 %) | 0 | ok |
| T4 | `reduced` | J2 on the right edge, turned 90 degrees, cable to +X | 256.5 mm2 (+5.6 %) | 1 (hole too near the edge) | ok (cable +X) |
| T5 | `reduced` | T3 with a corner radius of 2.0 mm at the bottom left | **216.1 mm2 (-11.0 %)** | 0 | ok |
| T6 | `reduced` | Two holes on top, C3 and C8 stacked beside U2, R1 at the bottom | 209.9 mm2 (-13.6 %) | 2, and R1 stays unconnected | ok |
| RT2 | `ref-values` | Hole top-left and bottom-right, C3 and R1 stacked at the right | 219.5 mm2 (-9.6 %) | 0 | ok |
| RT3 | `ref-values` | RT2 with 0.8 mm end walls | **216.8 mm2 (-10.7 %)** | 0 | ok |
| RT4 | `ref-values` | J2 on the right edge, turned 90 degrees | 256.5 mm2 (+5.6 %) | 3 | ok |
| RT5 | `ref-values` | RT3 with a corner radius of 2.0 mm at the bottom left | 216.1 mm2 (-11.0 %) | 2 (the router came too near the arc) | ok |

A J2 turned the wrong way is caught: the first T4 run had the cable leaving toward -X, and the fit check failed it on `connector_slot_faces_board_edge` and the cable path. A J2 on the side edge costs 3.7 mm of width and gains only 1.5 mm of height, so it loses. A radius above 1.0 mm at the other corners is blocked by the hole at the bottom right (its edge would cross the arc) and by the J2 shield pad at the top left. T6 is the smallest result, but it does not route, and it moves C3 and R1 away from the pins they serve, so it was not kept.

**Decision.** The smallest trial that passes every check is applied to each variant: T5 to `reduced` and RT3 to `ref-values`. RT5 has the same outline as T5 but fails DRC, so RT3 (0.7 mm2 larger) is the best passing trial of `ref-values`.

| After the trial | `ref-values` (RT3) | `reduced` (T5) |
|---|---|---|
| Outline | 18.61 x 19.53 mm | 18.61 x 19.53 mm, bottom-left radius 2.0 mm |
| Net area | 216.8 mm2 (-10.7 %) | 216.1 mm2 (-11.0 %) |
| DRC with the layout rules, ERC | 0 violations, 0 unconnected, 0 parity issues | same |
| Netlist diff, value check, pin audit | 0 unlisted, 13 parts, 16 pads 0 differences | 0 unlisted, 12 parts, 16 pads 0 differences |
| Fit check | no interference, cable direction +Y, negative test passes | same |
| CN / CP / VCP length (mm) | 1.68 / 1.56 / 3.83, all 0.508 mm wide | same |
| Baseline CN / CP / VCP length | 3.40 / 4.79 / 5.45, 0.15 to 0.20 mm wide | same |

The charge pump traces are now within both layout notes in both variants (the baseline failed them).

**Costs of the shrink, measured** (distance in a straight line from the cap pad to the pin it serves, baseline against applied):

| Cap | Pin | Baseline | `reduced` | `ref-values` |
|---|---|---|---|---|
| C3 | VDDIO (pad 6) | 6.3 mm | 8.1 mm | 11.2 mm |
| C2 | VDD (pad 14) | 4.4 mm | 2.6 mm | 2.6 mm |
| C1 | VDD (pad 14) | 6.1 mm | 1.9 mm | 1.9 mm |
| C9 | VDD (pad 14) | 3.0 mm | removed | 4.0 mm |
| C5 | +VCSEL (pad 10) | 5.0 mm | 3.6 mm | 3.6 mm |
| C6, C7 | VCP (pad 9) | 4.8, 3.2 mm | 2.3, 2.3 mm | 2.3, 2.3 mm |
| C4 | CP, CN | 3.4, 2.7 mm | 1.5, 1.6 mm | 1.5, 1.6 mm |
| C8 | U2 pin 1 | 4.2 mm (`reduced`), 4.4 mm (`ref-values`) | 4.5 mm | 4.7 mm |

Every cap but C3 gets closer to its pin. C3 gets farther, because the 1.0 mm clearance to U2 and J2 and the hole keep-out push it to the right end of the top strip. No source gives a distance for C3. The VDDIO bypass loop grows from about 6 nH to 8 nH (`reduced`) or 11 nH (`ref-values`) at 1 nH per mm, which puts the self-resonance of 100 nF at 5.6 MHz and 4.8 MHz, against a 2 MHz clock. This is recorded as an accepted difference with that reason. Moving C3 closer would cost the area the shrink gained (the top strip has no free spot within 6 mm), and the trial that kept it near (T7: U2 at the left, J2 at the right) left the +1V8 net unrouted, because the hole keep-out blocks the left wall.

### ESD protection and test pads

The ESD study ran after the layout study, on the shrunk boards (216.1 mm2 for `reduced`, 216.8 mm2 for `ref-values`). The five cable signals are nCS, SCLK, SDIO, MOTION and nRESET. The datasheets are the TI TPD4E02B04 (SLVSD85B, 2016) and TPD6E05U06 (SLVSBO7O, 2024), both read on 2026-12-24.

**Candidates.** One 4-channel array (TPD4E02B04DQA, USON-10, `Package_SON:USON-10_2.5x1.0mm_P0.5mm`), one 6-channel array (TPD6E05U06RVZ, USON-14, `Package_SON:Texas_R-PUSON-N14`), and two 4-channel arrays. A 4-channel array takes SCLK, SDIO, nCS and nRESET (a second one takes MOTION). The 6-channel array takes all five.

**Where they fit.** The top strip has no free room next to J2: J2 and U2 keep 1.0 mm from other pads, and the hole keep-out sits next to them. Each trial widens the board at the left edge instead, in a new strip next to J2 (outside the U1 courtyard, which ends at x = -9.0 mm), keeps the connector side of the array facing J2, and routes again. The trials are the same method as the size study: Freerouting, DRC with the layout rules, the fit check, `cad/net_area.py`. A trial counts only with 0 DRC violations and 0 unconnected nets; all six passed.

| Variant (baseline) | Candidate | Net area | Growth | Growth in % | DRC | Fit check |
|---|---|---|---|---|---|---|
| `reduced` (216.1 mm2) | one 4-way | 254.0 mm2 | +37.9 mm2 | **+17.5 %** | 0 | ok |
| | one 6-way | 268.6 mm2 | +52.5 mm2 | +24.3 % | 0 | ok |
| | two 4-way | 258.9 mm2 | +42.8 mm2 | +19.8 % | 0 | ok |
| `ref-values` (216.8 mm2) | one 4-way | 267.3 mm2 | +50.5 mm2 | **+23.3 %** | 0 | ok |
| | one 6-way | 282.0 mm2 | +65.2 mm2 | +30.1 % | 0 | ok |
| | two 4-way | 267.3 mm2 | +50.5 mm2 | **+23.3 %** | 0 | ok |

`ref-values` needs a wider strip because its hole sits at the top left and the keep-out pushes the array 0.65 mm further out. The two 4-way arrays cost nothing extra there, because the second one stands in the same strip under the first (the strip is as tall as the board).

**Part check against the host assumptions (see "Input lines") and the PMW3610 limits** (PixArt datasheet pages 6 and 7):

| Item | Limit or need | TPD4E02B04 (4-way) | TPD6E05U06 (6-way) |
|---|---|---|---|
| Working voltage | Host logic 3.3 V at most (host assumptions in "Input lines"). Sensor input limit VDDIO + 0.5 V = 3.8 V at VIN 3.3 V (Table 1, p.6) | VRWM 3.6 V (TI p.5). Breakdown 5.5 V at least, so nothing conducts up to 3.8 V. Leakage above 3.6 V is not quoted. | VRWM 5.5 V (TI p.7). Breakdown 6.5 V at least. |
| Leakage | Sensor input leakage +/-10 uA maximum (Table 4, p.7). nRESET holds R1 = 10k. | 10 nA maximum at 2.5 V (TI p.5): 0.1 % of the sensor figure, 0.1 mV across R1 | 10 nA maximum at 2.5 V (TI p.7): same |
| Capacitance | 100 pF load limit on SDIO and MOTION (Table 2, p.6). SPI clock 2 MHz at most. | 0.25 pF typical, 0.33 pF maximum per line (TI p.5): 0.3 % of the limit | 0.47 pF typical, no maximum quoted (TI p.7): 0.5 % |
| Clamp | Sensor input limit 3.8 V, sensor HBM rating 2 kV on all pins (p.6) | 8.8 V at 5 A (TLP, TI p.5) | 14 V at 5 A (TLP, TI p.7) |
| ESD rating | Cable pins are exposed | IEC 61000-4-2 level 4, +/-12 kV contact, +/-15 kV air (TI p.1) | Rated for IEC 61000-4-2 (TI p.1) |

Both parts pass the voltage, leakage and capacitance checks. Neither clamp keeps the sensor pin below 3.8 V during a strike, because no array can; the array takes most of the energy and the sensor keeps its own 2 kV protection for what is left. The TPD4E02B04 has the lower clamp, the lower capacitance and the smaller footprint, so it is the part used. Its 0.3 V of margin above 3.3 V is the one weak point; a host that drives a line above 3.6 V (not allowed by the host assumptions) would see more leakage.

**Decision against the 5 % rule** (growth of 5 % or less, or an array that covers both nRESET and SDIO):

| Variant | Smallest growth | Within 5 %? | Covers nRESET and SDIO? | Applied | Excess over 5 % (named for the user) |
|---|---|---|---|---|---|
| `reduced` | one 4-way, +17.5 % | no | yes | one TPD4E02B04: SCLK, SDIO, nCS, nRESET | +12.5 points, 37.9 mm2 |
| `ref-values` | one or two 4-way, +23.3 % | no | yes | two TPD4E02B04 (D1 as above, D2 on MOTION): all five lines | +18.3 points, 50.5 mm2 |

No array is within 5 %, so both variants use the exception. The rule is the smallest growth that covers both lines. In `reduced` the 4-way is smallest, and MOTION stays unprotected (a second array would add 4.9 mm2, +2.3 points). In `ref-values` the second array costs no area, so it protects all five lines. The part count rises by one in `reduced` and by two in `ref-values`.

**Distances.** The straight-line distance from J2 to the array pad of each line is 3.9 to 6.4 mm in `reduced` (SCLK 5.0, SDIO 4.6, nCS 3.9, nRESET 6.4) and 7.0 to 9.5 mm in `ref-values` (MOTION 9.5). The array is a stub on the line, and the lines are slow (2 MHz at most), so the stub length does not matter electrically, but the array is not at the connector pins. A closer array needs board area that the top strip does not have.

**Test pads for VIN and +1V8.** A `TestPoint_Pad_D1.0mm` pad is 0.79 mm2 of copper with a 1.0 mm courtyard radius. The pads go into free space only if the outline does not grow.

| Variant | Free space | Net area cost | Result |
|---|---|---|---|
| `ref-values` | The new left strip is 2.4 mm wide and has room below the arrays | 0.0 mm2 | Added: TP4 (VIN) and TP5 (+1V8) |
| `reduced` | The strip is 1.75 mm wide, and a pad courtyard needs 0.05 mm more to stay clear of the U1 courtyard | +1.0 mm2 (+0.4 %) | Not added |

The test pads use references TP4 and TP5, because the SideraKB reference netlist already uses TP1 to TP3 for other nets.

**After the step**

| | `reduced` | `ref-values` |
|---|---|---|
| Outline | 20.55 x 19.53 mm | 21.20 x 19.53 mm |
| Net area | 254.0 mm2 (+17.5 % against the shrunk 216.1 mm2, 4.6 % above v0.3) | 267.3 mm2 (+23.3 % against 216.8 mm2, 10.0 % above v0.3) |
| Parts | 13 (adds D1) | 17 (adds D1, D2, TP4, TP5) |
| DRC with layout rules, ERC, netlist diff, value check, pin audit, fit check | all pass (0 violations, 0 unlisted, ESD pins on cable lines) | all pass |

The ESD boards are 4.6 % (`reduced`) and 10.0 % (`ref-values`) above the 242.9 mm2 of v0.3. The trial copies were deleted after the boards were applied.

## 3D fit check

Run `cad/fit-check.py` as shown in the README. The script reads every part position from the board file. It uses the project STEP files for U1, the lens and J2. It uses boxes for the passives and U2. The check ran on 2026-12-23.

| Check | Result |
|---|---|
| Slot and 16 pin holes against the PixArt reference model | 0.000 mm difference |
| Mounting holes | Two openings of 2.2 mm, no other openings |
| Cable slot direction | Opens toward the top board edge (outward) |
| Sensor and lens, lens and board, sensor and board | 0 mm3 |
| Connector and board, sensor or lens | 0 mm3. The gap to the sensor is 1.10 mm. |
| Passive and U2 boxes against sensor, lens and connector | 0 mm3. Closest to the sensor: 1.17 mm. To the lens: 2.67 mm. |
| FFC path against board, sensor and lens | 0 mm3 |
| Actuator swing 0 to 100 degrees | 0 mm3. Closest approach to the sensor: 0.60 mm. |
| Actuator swing to 180 degrees | 3.015 mm3 against the sensor |

**Limits**
1. The board edge runs 0.2 mm past the connector mouth. A 0.2 mm strip of board lies under the cable tail (1.561 mm3). The cable runs above it at Z 0.35 to 0.65. No part or pad sits in the strip. The 0.3 mm copper-to-edge rule for the hold-down pads sets it.
2. The actuator lid shape is an assumption. The Hirose drawing gives no opened shape. The lid is a 5.8 x 3.8 x 0.5 mm plate hinged at the rear top edge. A fully flat swing would touch the sensor. Open the actuator no more than vertical.
3. The passives are boxes in the check. KiCad shows the stock 3D models.
4. The sensor and lens models are the unofficial CadQuery model. Their contact geometry is provisional. The sensor and lens overlap by 0 mm3.

## Variant choice

**Status: pending.** The user has not chosen yet. Both variants stay in `variants/`, the root board is still v0.3, and no `v0.4` tag exists. To choose, copy the files of the winning variant over the root project (`pmw3610_breakout.*`, the library tables and `.kicad_dru`), rename the project, delete the other variant, and tag `v0.4`. The git history keeps the one that is deleted.

Both variants were checked and exported before this table was written (2026-12-24). The numbers come from the scripts and from `fab/<variant>/bom.csv`.

| | v0.3 (root, unchanged) | `reduced` | `ref-values` |
|---|---|---|---|
| Parts | 13 | 13 (12 plus one ESD array) | 17 (13 plus two ESD arrays and two test pads) |
| Outline | 18.75 x 20.78 mm | 20.55 x 19.53 mm | 21.20 x 19.53 mm |
| Net area (`cad/net_area.py`) | 242.9 mm2 | **254.0 mm2** (+4.6 % on v0.3) | 267.3 mm2 (+10.0 % on v0.3) |
| Net area before the ESD step | - | 216.1 mm2 | 216.8 mm2 |
| ESD growth on the shrunk board | - | +17.5 % (+37.9 mm2, 12.5 points over the 5 % rule) | +23.3 % (+50.5 mm2, 18.3 points over) |
| ESD cover | none | SCLK, SDIO, nCS, nRESET (MOTION open) | all five lines |
| Capacitors | 0603 and 0805 | 0402 and 0805, C9 removed, C8 1 uF in 0402 (0.45 uF effective at 3.3 V; above the 0.1 uF floor) | 0402 and 0805, every Fig. 6 value kept, C8 in 0603, C9 kept |
| Test pads VIN, +1V8 | TP1 to TP3 on the reference only | not added (would grow the board by 1.0 mm2) | added, no area cost |
| Cost of parts without U1 (JLCPCB, 1 piece, 2026-12-24) | about 0.4 USD without ESD (estimate, the 0603 prices were not read again) | **0.68 USD** | 0.97 USD |
| U1 (both) | hand-fit, gray market only, 8.50 USD at one seller | same | same |
| Stock risk | | Single-source: U1 and J2. D1 is one maker. | Same, and the 1 uF 0603 part (C8) has 28700 at LCSC (12.2 million at JLCPCB). One more ESD array. |
| DRC, ERC, netlist diff, value check, pin audit, fit check, fit negative test | pass | **all pass** | **all pass** |

Which one to keep: `reduced` is 13.3 mm2 smaller, has 4 parts fewer and costs 0.29 USD less. `ref-values` keeps every PixArt Fig. 6 value and the regulator output capacitor, protects all five lines, and has the test pads. The size difference is 5 %. Margin was set as the first rule, so the choice leans to `ref-values`, unless the board must be as small as possible.

Open points that apply to either choice: U1 has no stocked source (`sourcing.md`), C3 sits farther from its pin than on v0.3 (see "Size study"), and the ESD arrays are 4 to 9 mm from J2.

## Open items

- Nobody has built a prototype.
- C6 has no margin at a VCP of 4.2 V (5.01 uF effective against a 5.00 uF floor) and fails at 5.0 V. PixArt gives no VCP voltage. See "Capacitors".
- The PixArt rule of 1 ms supply rise time fails for a stepped VIN (about 0.44 ms on +1V8). See "Regulator and rise time". Check the host rail rise.
- `reduced` leaves MOTION without an ESD diode, and the ESD arrays sit 4 to 9 mm from J2. See "ESD protection and test pads".
- nCS has no pull-up. A host that leaves the pin floating at boot is a risk. See "Input lines".
- Applies to v0.3 only: the board had CN, CP and VCP tracks 0.20 mm wide and VCP to C6 at 5.16 mm. The variants use 0.508 mm tracks (lengths 1.68, 1.56 and 3.83 mm), which meets the layout note (wider than 20 mil, 0.508 mm; see the layout table).
- The host connector orientation is not fixed. Check the cable pin mapping when you place the host connector. See `interface.md`.
- The stock numbers in `fab/bom.csv` (v0.3) are from 2026-12-23. Those in `fab/reduced/bom.csv` and `fab/ref-values/bom.csv` are from 2026-12-24. C1 was out of stock and is now the TDK C2012X7R1C335KT000N (3.3 uF X7R, 16 V). U1 had no stock at JLCPCB and no alternative part.
- The saved PCB file does not store the ground pour as filled. Run DRC with `--refill-zones` and export Gerbers with `--check-zones`.
- Check the annular ring of the 1.10 mm pad on a 0.70 mm drill (0.20 mm) against the rules of your fabricator.
