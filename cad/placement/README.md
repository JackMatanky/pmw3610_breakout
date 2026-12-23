# Placement study tools (Task-6)

Custom, study-grade layout tools: they build candidate boards as `.kicad_pcb` text, route them with a small grid router,
and check them with `kicad-cli pcb drc`. Run from this folder with `python3 -E` (not `-I`; the scripts import their neighbours).

| File | Role |
|---|---|
| `fplib.py`, `mkfp.sh`, `_fp.pretty/` | footprint loader and the KiCad-10 format copies it reads (regenerate with `sh mkfp.sh`) |
| `pcbgen.py` | board model, raster grid router (0.05 mm), outline tracing, `.kicad_pcb` writer |
| `cands.py` | candidate placements A, B, D, G and the optional-feature placements |
| `build.py` | builds, routes, measures the Edge.Cuts area and runs DRC: `python3 -E build.py A` |
| `shrink.py`, `shrink2.py` | greedy outline shrink for a candidate / for a feature variant |
| `view.sh`, `drcsum.py` | PNG render and DRC summary helpers |
| `summary.json` | numbers of every board in this folder |
| `logs/` | shrink logs |

Board folders: `A`, `D`, `G`, `B` are the candidates (core circuit, no optional features); `A_jp2`, `A_c10`, `A_tp` are routed feature
variants of A; `P_*` are placement-only variants (no routing, courtyards and DRC clean) used for the feature area costs.
