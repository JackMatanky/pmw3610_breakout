# PMW3610 pod PCB

Small PCB that carries a PixArt PMW3610DM-SUDU optical sensor and its support circuit
(copied from SideraKB), with an 8-way Hirose FH34SRJ 0.5 mm FFC connector as the only interface.
Target: smallest XY footprint, 2-layer 1.6 mm, all parts on the sensor side.

This folder is its own git repo (nested inside the keyboard workspace).

## Layout

- `docs/` specs, studies, reports (circuit, interface, mechanical, placement, fit, assembly)
- `lib/` copied symbols, footprints, STEP models, datasheets, CadQuery script; see `lib/SOURCES.md` for source paths and sha256
- `cad/` CAD scripts and fit-check outputs
- `fab/` Gerbers, drill, BOM, CPL
- `pod.kicad_pro`, `pod.kicad_sch`, `pod.kicad_pcb` KiCad 9 project

## Status

**v0.1** (2026-12-23): design complete on paper, not built. ERC and DRC are clean; Gerbers, BOM and assembly notes are in `fab/` and `docs/assembly.md`.
Board: 2 layers, 1.6 mm, about 19.4 x 23.5 mm (248 mm2 polygon area excluding the sensor slot), all parts on the sensor side.
Start with `docs/interface.md` (pins and cable), `docs/placement-study.md`, `docs/fit-report.md` and `docs/release-checklist.md` (differences from SideraKB and open items).

Derived from SideraKB pmw3610-pcb (commit 02658835, CERN-OHL-P-2.0); keep that notice with any copy.

Regenerate outputs: `kicad-cli pcb drc pod.kicad_pcb --refill-zones`, and the commands in `docs/assembly.md` (use `--check-zones` for Gerbers).
