> **Archive note (Task-14).** This is the text of `kb_builds/kb_jacked_berryline/docs/pod-plan.md`, which Task-10.2 deleted. That file was untracked in the outer workspace and was not archived before deletion, and no copy survives on disk (the only trace was `.aislop/session.jsonl` line 141, a file path with no content). This copy was **reconstructed from the terminal output of a `cat` of the file that was captured in the execution session just before the deletion**; it should be word for word, but nothing can prove it. The plan itself (PLAN_v2, Task-10.2) specified the deletion; there is no separate recorded user confirmation. The file is stale: it also planned the main-PCB connector and cable, which are out of scope for this pod repo.

# Detached trackball pod and main PCB link: plan

Scope: the pod PCB, the FFC cable, and the main PCB connector.
Out of scope: ball, bearings, pod housing, tenting, and firmware.

## Decisions to freeze

- Use Hirose FH34SRJ-8S-0.5SH on both boards. One part, one footprint.
- Use a 0.3 mm, 0.5 mm pitch, 8-way FFC.
- Replace the 12-pin VIK connector in `ergogen/config_tb.yaml`.
- Base the pod circuit on SideraKB. Change only what the pod needs.

## Interface (SideraKB order, unverified on main PCB)

| Pin | Signal | Main PCB source |
| --- | --- | --- |
| 1 | GND | GND |
| 2 | VIN | XIAO 3V3 |
| 3 | nCS | free GPIO |
| 4 | NC | none |
| 5 | SDIO | free GPIO |
| 6 | SCLK | free GPIO |
| 7 | MOTION | free GPIO |
| 8 | nRESET | free GPIO, optional |

Candidate free pads: D2, D3, D15, D17, D18, D19.
Keep nice!view on D8, D9, and D10.

## Tasks

### T1. Interface spec

- Fix the pin table and the GPIO assignment.
- Choose the exact FFC part. Check contact side and pin order at both ends.
- Pass: one table that lists signal, pin, GPIO, and pad.

### T2. Main PCB connector

- Add the Hirose footprint to `kb_footprints/ergogen`.
- Replace the VIK block in `config_tb.yaml`.
- Route nets to the chosen XIAO pads on both board faces.
- Pass: DRC clean. Every net traces to its pad.

### T3. Pod PCB

- Copy the SideraKB schematic. Keep the regulator and bypass parts.
- Place the PMW3610 footprint and the Hirose footprint.
- Draw the outline from the CadQuery assembly STEP.
- Pass: DRC clean. Lens-to-PCB distances match the CAD model.

### T4. Cable path

- Set the cable length and the minimum bend radius.
- Add strain relief and an actuator access path.
- Pass: the cable fits the tent joint in CAD with a service loop.

### T5. Gate before order

- Check continuity from each XIAO pad to each pod pin on the netlist.
- Load both boards and the cable STEP files in one CAD assembly.
- Order three boards of each type.
- Pass: no open or shorted net. No part collision.

## Risks

- Cable pin order mirrors if both connectors use the same contact side.
- The sensor draws about 0.6 mA when active. Check the battery drain.
- XIAO pad routing is not yet proven on the main PCB.
