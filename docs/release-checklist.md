# Release checklist: v0.1

Date: 2026-12-23. Tools: kicad-cli 10.0.9, CadQuery 2.8.0.

## 10.1 Netlist diff against SideraKB

Reference: `docs/sidera-netlist.txt` (SideraKB commit 02658835, CERN-OHL-P-2.0). Pod: `kicad-cli sch export netlist pod.kicad_sch`.
Script: `cad/netlist_diff.py`; raw output: `docs/reports/netlist-diff.txt`. Nets are compared by pin members.

| # | Difference | Cause | Listed in |
|---|---|---|---|
| 1 | J2 AFC01-S08FCA-00 replaced by Hirose FH34SRJ-8S-0.5SH(50); its mount pin MP is gone and its shield pads S1 and S2 join GND | connector choice | `docs/interface.md` |
| 2 | J1 (1x7 header) removed: J1.1 to J1.7 leave VIN, GND, SDIO, SCLK, nCS, MOTION, nRESET | Task-6.4: +79.8 mm2 | `docs/placement-study.md` 6.4 |
| 3 | JP1 (VDDIO selector) removed; VDDIO is merged into VIN (C3.1, R1.1, U1.6 now on VIN); the +1V8 net loses JP1.3 | Task-6.4, 3.3 V logic only | 6.4, `docs/interface.md` |
| 4 | TP1, TP2, TP3 removed (GND, VIN, +1V8 lose a test point each) | Task-6.4: +30 mm2 | 6.4 |
| 5 | C10 removed (U2 pin 4 is now an unconnected NC) | Task-6.4: TLV74318 pin 4 is NC | 6.4 |
| 6 | H1 to H4 mounting holes dropped (mechanical only, no nets) | Task-5 | `docs/circuit-spec.md` |

Parts only in the reference: C10, J1, JP1, TP1, TP2, TP3 (plus H1 to H4, no nets). Parts only in the pod: none. JP2 (reset jumper) is kept with the same nets.
Every other net (VCSEL, CP, CN, VCP, SCLK, SDIO, nCS, MOTION, nRESET, NC pins) has the same pins as the reference apart from the removed parts above. **Unlisted differences: 0.**

The values of C1 and C6 and the capacitor part numbers differ from SideraKB by design (Task-5.3); they are not netlist differences.

## 10.2 Research copied

- `docs/pmw3610-breakout-research.md` copied from `kb_builds/kb_jacked_berryline/docs/`. It is background research from before the pod design: it assumes a Molex 5034800800 connector, which the pod does not use (the pod uses the Hirose FH34SRJ).
- `kb_builds/kb_jacked_berryline/docs/pod-plan.md` deleted (stale: planned the main-PCB link as well and pre-dated this plan). The file was untracked in the outer workspace and was **not archived before deletion**; there is no git copy. A reconstruction from the captured `cat` output is in `docs/archive/pod-plan-deleted.md` (see the note at its top). The deletion was specified by PLAN_v2 Task-10.2; no separate user confirmation is recorded. `trackball-options.md` and the other originals were left in place; `trackball-options.md` is about the main board, so it was not copied.

## Final checks (run 2026-12-23)

| Check | Result | Evidence |
|---|---|---|
| ERC | 0 errors, 0 warnings | `docs/reports/erc-final.rpt` |
| DRC (`--refill-zones`) | 0 violations, 0 unconnected, 0 footprint errors | `docs/reports/drc-final.rpt` |
| Board | 2 layers, 1.6 mm, slot on Edge.Cuts, 251.16 mm2 polygon area (outline cleaned in Task-16; 248.19 mm2 before) | `docs/placement-study.md` |
| Lib file hashes | 0 mismatches | `lib/SOURCES.md` |
| Gerbers | F/B Cu, mask, paste, silk, Edge.Cuts, drill | `fab/gerbers/`, `docs/assembly.md` |
| BOM | 9 lines, no passive below 0603 | `fab/bom.csv` |
| Fit | slot and holes match the reference STEP; 0 mm3 interference | `docs/fit-report.md` |

## Known open items (not blockers for v0.1)

- Supplier numbers are LCSC numbers (looked up 2026-12-23). C1 and U1 had 0 stock at LCSC that day; see `docs/assembly.md`.
- The saved `pod.kicad_pcb` has an unfilled ground zone: always export with `--check-zones` and run DRC with `--refill-zones`.
- Host-side pin order and connector orientation are not verified (`docs/interface.md`).
- The actuator lid shape in the fit check is an assumption; a fully flat 180 degree swing would touch the sensor (`docs/fit-report.md`).
- The board edge runs 0.225 mm past the connector mouth under the cable tail (`docs/fit-report.md` note 1).
- Hole-to-hole and mask-bridge warnings from the study boards, and the C6 bias margin (54 % of nominal), are noted in `docs/placement-study.md` and `docs/circuit-spec.md`.
- No physical prototype has been built.

## Repair round 1 (2026-12-23)

After the first execution review the following were fixed and the release was re-tagged: LCSC supplier numbers and matching schematic fields (F-102); `cad/netlist_diff.py` now reports merged and removed nets and checks the allowed list itself (F-001); stale wording in `docs/interface.md` and `docs/circuit-spec.md` (F-002); saved bias curves in `lib/bias-curves/` (F-003); reconstructed archive of the deleted plan, `docs/archive/pod-plan-deleted.md` (F-101); keep-out and actuator wording (F-103); outline jogs removed, area now 251.16 mm2 (F-104; one deliberate 0.25 mm step remains at the lower-left lobe corner, KiCad X -9.175 to -9.425 at Y 5.875); stale lock file removed (F-105); superseded-connector banner on the research file (F-106).

Release hygiene (F-105): no KiCad process was running; the stale `~pod.kicad_pro.lck` (dated 03:15) was deleted and is covered by `.gitignore`. `git status --short --ignored` showed a clean tree before tagging (only the ignored `cad/placement/__pycache__/`). The tag `v0.1` (first set on commit 54d3684, local repo, no remote) was moved to the final commit.
