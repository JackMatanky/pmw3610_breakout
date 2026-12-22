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

Skeleton only (Task-1). See the plan `2026-12-22-pmw3610-pod-pcb` for the remaining tasks.
