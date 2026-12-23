"""Task-7: build the release board from the A_jp2 study placement and write pod.kicad_pcb, pod.kicad_pro, pod.kicad_dru.
Run (from cad/placement):  python3 -E finalize.py
Steps: re-route A_jp2's outline/placement with the hole-spacing aware router, rename nets to the schematic names,
make references visible on F.Fab, add the 2-layer 1.6 mm stackup, write the project rules (JLCPCB 2-layer capability)."""
import json
import re
import uuid
import shutil
import subprocess
import tempfile
from pathlib import Path

import build

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
build.MAX_ATTEMPTS = 8
rects = [tuple(r) for r in json.loads((HERE / "A_jp2/shrink.json").read_text())["final"][1]]
with tempfile.TemporaryDirectory() as td:
    r = build.build("A", frozenset({"jp2"}), outdir=td, m=0.8, rects=rects)
    assert build.valid(r), r
    t = (Path(td) / "A.kicad_pcb").read_text()

ren = {"VCSEL": "Net-(U1-+VCSEL)", "VCSEL_N": "Net-(U1--VCSEL)", "VCP": "Net-(U1-VCP)", "CP": "Net-(U1-CP)", "CN": "Net-(U1-CN)", "Net-JP2B": "Net-(JP2-B)"}
for a, b in ren.items():
    t = re.sub(r'(\(net (?:\d+ )?)"%s"\)' % re.escape(a), lambda m: f'{m.group(1)}"{b}")', t)
t = re.sub(r'(\(property "Reference" "[^"]*"\n\t\t\t\(at [^\n]*\)\n\t\t\t\(layer )"F.SilkS"\)\n\t\t\t\(hide yes\)', r'\1"F.Fab")', t)
# --- sync Value / fields with the schematic and name the NC nets so schematic parity is clean
from fplib import sexp_blocks
with tempfile.TemporaryDirectory() as td:
    nl = Path(td) / "n.net"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", str(nl), str(ROOT / "pod.kicad_sch")], check=True, capture_output=True)
    net = nl.read_text()
comps = {}
for b in net[net.index("(components"):net.index("(libparts")].split("\n\t\t(comp")[1:]:
    ref = re.search(r'\(ref "([^"]+)"', b).group(1)
    val = re.search(r'\(value "([^"]*)"', b).group(1)
    props = dict(re.findall(r'\(property\n\t+\(name "([^"]+)"\)\n\t+\(value "([^"]*)"\)', b))
    desc = re.search(r'\(field\s+\(name "Description"\)\s*"((?:[^"\\]|\\.)*)"', b)
    comps[ref] = (val, props, desc.group(1) if desc else "")
nc = {("J2", "4"): "unconnected-(J2-Pad4)", ("U1", "4"): "unconnected-(U1-NC-Pad4)", ("U2", "4"): "unconnected-(U2-NC-Pad4)"}
maxid = max(int(i) for i in re.findall(r'^\t\(net (\d+) "', t, re.M))
decl, ncid = "", {}
for k, (key, name) in enumerate(nc.items()):
    ncid[key] = maxid + 1 + k
    decl += f'\t(net {ncid[key]} "{name}")\n'
t = t.replace('\t(net 0 "")\n', '\t(net 0 "")\n' + decl, 1) if False else re.sub(r'(\t\(net \d+ "[^"]*"\)\n)(?!\t\(net)', lambda m: m.group(1) + decl, t, count=1)
out, pos = [], 0
for b, e in sexp_blocks(t):
    blk = t[b:e]
    if not blk.startswith("(footprint "):
        continue
    ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
    val, props, desc = comps[ref]
    blk = re.sub(r'(\(property "Value" )"[^"]*"', lambda m: f'{m.group(1)}"{val}"', blk, count=1)
    add = ""
    for key in ("JLCPCB Part #", "MFR. Part #"):
        if key in props and f'(property "{key}"' not in blk:
            add += f'\n\t\t(property "{key}" "{props[key]}"\n\t\t\t(at 0 0 0)\n\t\t\t(layer "F.Fab")\n\t\t\t(hide yes)\n\t\t\t(uuid "{uuid.uuid4()}")\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)'
    if True:
        blk = re.sub(r'(\(property "Description" )"[^"]*"', lambda m: f'{m.group(1)}"{desc}"', blk, count=1)
    if add:
        i = blk.index('\n\t\t(attr ') if '\n\t\t(attr ' in blk else blk.index('\n\t\t(fp_')
        blk = blk[:i] + add + blk[i:]
    for (r2, pin), nid in ncid.items():
        if r2 == ref:
            blk = re.sub(r'(\(pad "%s" [^\n]*\n(?:(?!\n\t\t\(pad )[\s\S])*?)\n\t\t\)' % pin, lambda m: m.group(1) + f'\n\t\t\t(net {nid} "{nc[(r2, pin)]}")\n\t\t)', blk, count=1)
    out.append((b, e, blk))
for b, e, blk in reversed(out):
    t = t[:b] + blk + t[e:]
stack = '''(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (thickness 1.53) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "HASL(with lead)")
			(dielectric_constraints no)
		)
		(pad_to_mask_clearance 0)'''
assert "(pad_to_mask_clearance 0)" in t
t = t.replace("(pad_to_mask_clearance 0)", stack, 1)
(ROOT / "pod.kicad_pcb").write_text(t)

pro = {
    "meta": {"filename": "pod.kicad_pro", "version": 3},
    "board": {"design_settings": {
        "rules": {"min_clearance": 0.15, "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.25, "min_hole_to_hole": 0.25,
                  "min_through_hole_diameter": 0.3, "min_track_width": 0.15, "min_via_annular_width": 0.1, "min_via_diameter": 0.5,
                  "min_connection_width": 0.2, "min_microvia_diameter": 0.2, "min_microvia_drill": 0.1,
                  "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.08,
                  "solder_mask_to_copper_clearance": 0.0},
        "rule_severities": {"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore",
                            "text_height": "ignore", "text_thickness": "ignore", "lib_footprint_issues": "ignore",
                            "lib_footprint_mismatch": "ignore", "footprint_type_mismatch": "ignore"}}},
    "net_settings": {"classes": [{"name": "Default", "clearance": 0.15, "track_width": 0.2, "via_diameter": 0.6, "via_drill": 0.3,
                                  "diff_pair_width": 0.2, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25}], "meta": {"version": 3}},
    "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
    "sheets": [["a1b2c3d4-0000-4000-8000-000000000001", "Root"]],
}
(ROOT / "pod.kicad_pro").write_text(json.dumps(pro, indent=2))
(ROOT / "pod.kicad_dru").write_text('''(version 1)
# JLCPCB 2-layer: pad hole-to-hole 0.45 mm, via hole-to-hole 0.2 mm (the project minimum 0.25 mm applies to via-to-via)
(rule "pad hole to hole"
	(constraint hole_to_hole (min 0.45mm))
	(condition "A.Type == 'Pad' || B.Type == 'Pad'"))
''')
print("wrote pod.kicad_pcb", r["area_mm2"])
