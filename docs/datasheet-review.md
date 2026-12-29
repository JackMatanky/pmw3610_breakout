# Datasheet cross-check

Checked on 2026-12-29. This note compares the docs and both boards against the component datasheets in `lib/`. It records findings only. No board file changed.

## Sources

| Source | File | Pages |
|---|---|---|
| PixArt PMW3610DM-SUDU | `lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf` | 1 to 8 |
| PixArt LM18-LSI lens | `lib/pmw3610/LM18-LSI_datasheet.pdf` | 1 to 3 |
| TI TLV743P LDO | `lib/tlv743p/TLV743P_datasheet.pdf` | all |
| Hirose FH34SRJ-8S | `lib/hirose_fh34/datasheet.pdf` | 1 to 15 |
| TI TPD4E02B04 | TI SLVSD85B, web | 1 to 6 |

The PMW3610 PDF carries no text layer. Every page went through image reads. Trace lengths and widths come from the two PCB files, measured with a script. Net lists come from KiCad.

## Findings

### F1. The C6 source citation is wrong

`docs/design.md` line 48 credits `C6 10 uF, 0805` to "PixArt Fig. 6, C10: 10 uF X7R on VCP (p.5)". Figure 6 shows C10 and C11 as two 10 nF X7R capacitors on VCP. No 10 uF part appears on VCP anywhere in the figure. C6 comes from the project sizing study, not from PixArt. Fix: change the source cell to "design addition", and keep the C7 link to C10 and C11.

### F2. The lens reference plane has two conflicting values

`docs/design.md` line 329 puts the lens reference plane 5.00 mm below the PCB top. It cites "CAD, LM18 Fig. 2". Line 341 turns that into a navigation window of 7.2 to 7.6 mm below the PCB top.

The LM18-LSI datasheet gives another chain. B is 8.35 mm from the object surface to the sensor pin reference plane. A is 2.2 to 2.6 mm from the object surface to the lens reference plane. The pin plane must touch the lens housing surface. The chain puts the lens reference plane 5.75 to 6.15 mm below that plane. The typical value is 5.95 mm.

The doc window says 7.2 to 7.6 mm. The two readings differ by 0.75 to 1.15 mm. The 5.00 value fits only if PixArt measures from the lead-tip plane. That plane sits about 0.95 mm below the PCB top (PMW3610 p.3). Check the LM18 CAD model and the drawing again before the next housing cut. The fit check verifies the slot only.

### F3. The PixArt 0603 note is not recorded as a deviation

PixArt p.5 fixes the VCP and charge-pump capacitors as 0603 X7R. The note also asks for 10 % tolerance and a 6.3 V to 16 V rating. The small board maps C7 to C10 and C11, and C4 to C13, both in 0402. The sizing study covers the capacitance and lists the package change, but no row quotes the 0603 note. The base board uses 0603 and complies. Fix: add one sentence to the capacitor section.

### F4. The MOTION protection study never looks at single-channel parts

The ESD study compares the 4-channel and 6-channel arrays. It accepts an unprotected MOTION on the small board, because a second 4-channel array adds 4.9 mm2. A single-channel part closes the gap at about a tenth of that area. Candidates are the TI TPD1E10B06 (about 0.3 mm2, 0.6 pF) and TPD2E001 (about 0.7 mm2, 1 pF). Both stay far below the 100 pF load limit on MOTION (PMW3610 Table 2). Re-run the study with a single-channel candidate before the next board spin.

### F5. Two assembly cautions from the datasheets are missing

LM18-LSI p.2 warns that cyanoacrylate adhesive deforms the polycarbonate lens. Hirose p.15 warns not to close the FH34 actuator without the cable inserted. Neither `docs/assembly.md` nor any README carries these two lines. They cost two sentences and prevent two real mistakes.

## Checked and correct

| Claim | Datasheet evidence | Verdict |
|---|---|---|
| SCLK maximum 2 MHz | PMW3610 Table 2, p.6 | matches `interface.md` |
| VIN 3.0 V to 3.3 V | VDDIO 3.3 V typical rail, 3.4 V absolute | matches |
| Supply noise 150 mVp-p, rise time 1 ms | PMW3610 Table 2, p.6 | matches |
| VIH 0.8 x VDDIO, R1 pull-up to VIN | PMW3610 Table 4, p.7 | legal |
| Push-pull outputs need no pull-up | PMW3610 Table 4, p.7 | matches |
| LDO needs 1 uF in and out | TLV743 datasheet | C8 1 uF, C1 and C2 and C9 give 3.4 uF |
| LDO output caps far from U2 | TI p.19 asks for nearby caps | deviation recorded in design.md |
| ESD line capacitance 0.25 pF | TI SLVSD85B p.5 | 0.3 % of the 100 pF limit |
| TPD4E02B04 DQA pinout and NC pins | TI SLVSD85B | matches the small board |
| FH34 0.5 A per pin, 0.3 mm FFC | Hirose p.5 to 7 | compliant |
| Stencil 0.1 mm, opening 0.25 by 0.65 mm | Hirose p.8 | matches `assembly.md` |
| Slot 16.96 by 8.60 mm, 0.70 mm drills, 1.10 mm ring | PMW3610 p.3 and p.4 | footprint matches, fit check 0.000 |
| Charge-pump width on the small board | PixArt p.5 note | 0.508 mm, meets the note. See F3 for the package |
| v0.3 charge-pump width and length deviation | PixArt p.5 note | known and recorded in design.md |
| Lens post holes absent | PMW3610 Fig. 5, LM18 Fig. 1 to 3 | evidence chain in design.md holds |

## Suggested actions

1. Fix the C6 source cell in design.md (F1). One line.
2. Re-check the 5.00 mm value against the LM18 CAD model and the drawing. Align the navigation window with the result (F2). Blocks the next housing.
3. Add the 0603 note as a recorded deviation for the small board (F3). One line.
4. Add a single-channel ESD candidate to the ESD study (F4). A small re-run.
5. Add the two assembly cautions (F5). Two lines.
