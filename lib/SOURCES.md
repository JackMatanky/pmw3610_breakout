# lib sources

Copied 2026-12-23 from the parent keyboard workspace (paths relative to it). STEP files come from `output/` (newest, r4 script run of 2026-12-21 14:29); the older top-level STEP copies differ and were not used. The CadQuery model is unofficial; trust datasheet figures over it.

| Copied file | Source path | sha256 |
|---|---|---|
| `lib/hirose_fh34/datasheet.pdf` | `kb_parts/conn_ffc/hirose_fh34_8p_0_5mm_FH34SRJ_8S_0_5SH/datasheet.pdf` | `838454c1fe16894e41678bfb9d77b68fa50ad4979f4c35b3b673b32b0d7060ab` |
| `lib/hirose_fh34/FH34SRJ-8S-0.5SH_50_.kicad_sym` | `kb_parts/conn_ffc/hirose_fh34_8p_0_5mm_FH34SRJ_8S_0_5SH/FH34SRJ-8S-0.5SH_50_.kicad_sym` | `8348502c89da0c49d0f1f693a789c7896342df86495c3e42f48ded6b00820dcd` |
| `lib/hirose_fh34/FH34SRJ-8S-0.5SH_50_.step` | `kb_parts/conn_ffc/hirose_fh34_8p_0_5mm_FH34SRJ_8S_0_5SH/FH34SRJ-8S-0.5SH_50_.step` | `aa82644f8f7a6f13232e3b00b0bf37dd7655c4e9d0ab26a7cd34271688ede516` |
| `lib/hirose_fh34/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod` | `kb_parts/conn_ffc/hirose_fh34_8p_0_5mm_FH34SRJ_8S_0_5SH/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod` | `eeb1b2d95476852b95a24b74866e35a661a0c219305ac3f08efd823187a2c42b` |
| `lib/pmw3610/LM18-LSI_datasheet.pdf` | `kb_parts/pointing_device_trackball/PMW3610/LM18-LSI_datasheet.pdf` | `30d8284b0f96969e09567510510fdde00688d991259ae266160cf4dc3fe26ba8` |
| `lib/pmw3610/LM18-LSI.step` | `kb_parts/pointing_device_trackball/PMW3610/output/LM18-LSI.step` | `52525be23b4993b74e04da071991ace6a1b5dd45a49d1c247de05bff61ac13dc` |
| `lib/pmw3610/pmw3610_lm18_lsi_cadquery_r4.py` | `kb_parts/pointing_device_trackball/PMW3610/pmw3610_lm18_lsi_cadquery_r4.py` | `1d1b776acc0712a42ffdb6e92b6acf4b879c8f8bcaf278416cdd4c21c8b4104b` |
| `lib/pmw3610/PMW3610-PCB-reference.step` | `kb_parts/pointing_device_trackball/PMW3610/output/PMW3610-PCB-reference.step` | `867faa3d5e3ed0402c444ba09769d927a35d90a0a60333801ed26665c34475e4` |
| `lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf` | `kb_parts/pointing_device_trackball/PMW3610/PMW3610DM-SUDU_datasheet.pdf` | `214e671d8bae8c4904f7ee5f236c0d26194acb5e9a7eec511cc35cba38636fc5` |
| `lib/pmw3610/PMW3610DM-SUDU.kicad_mod` | `kb_parts/pointing_device_trackball/PMW3610/PMW3610DM-SUDU.kicad_mod` | `b6096caf554966b768a1759fa45656edbfd5a4a022c9f2ece2b51d10f295329e` |
| `lib/pmw3610/PMW3610DM-SUDU.step` | `kb_parts/pointing_device_trackball/PMW3610/output/PMW3610DM-SUDU.step` | `e21a1eeaa0dd09ebc7937597716d31067d72c3c6c45dd511e74f03d51f13d677` |

## Derived files

- `lib/pmw3610_breakout.pretty/PMW3610_breakout.kicad_mod`: made from `lib/pmw3610/PMW3610DM-SUDU.kicad_mod` with five edits. The footprint name and description changed. The courtyard in Y shrank from 6.5 to 6.2 mm. A lens outline went on Dwgs.User. Two STEP model references were added (sensor and lens).
- `lib/pmw3610_breakout.pretty/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod`: copy of `lib/hirose_fh34/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod`. The `solder_mask_margin` changed from 0.102 to 0.05 mm, so that the 0.3 mm pads at 0.5 mm pitch keep a mask web. A STEP model reference was added. The original under `lib/hirose_fh34/` is unchanged.
- `lib/pmw3610_breakout.kicad_sym`: the PMW3610, TLV74318 and Hirose symbols, taken from the SideraKB schematic libraries and the Hirose symbol.
- `lib/bias-curves/`: Samsung DC-bias data for the capacitors, saved from the Samsung product pages on 2026-12-23. See `docs/design.md`.
