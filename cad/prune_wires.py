"""Remove dangling wires left by deleting parts: python3 -I cad/prune_wires.py pod.kicad_sch
Runs ERC, reads every 'Unconnected wire endpoint' item and deletes the matching wire; repeats until none are left."""
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sch = Path(sys.argv[1])
WIRE = re.compile(r"\t\(wire\n\t\t\(pts\n\t\t\t\(xy ([-\d.]+) ([-\d.]+)\) \(xy ([-\d.]+) ([-\d.]+)\)\n\t\t\)[\s\S]*?\n\t\)\n")
for _ in range(10):
    with tempfile.TemporaryDirectory() as td:
        rpt = Path(td) / "e.rpt"
        subprocess.run(["kicad-cli", "sch", "erc", str(sch), "-o", str(rpt)], capture_output=True)
        txt = rpt.read_text()
    items = []
    for blk in re.split(r"\n(?=\[)", txt):
        if blk.startswith("[unconnected_wire_endpoint]"):
            items += re.findall(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): \w+ Wire, length ([\d.]+) mm", blk)
    labels = []
    for blk in re.split(r"\n(?=\[)", txt):
        if blk.startswith("[label_dangling]"):
            labels += re.findall(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): (?:Global )?Label '([^']+)'", blk)
    orphans = []
    for blk in re.split(r"\n(?=\[)", txt):
        if blk.startswith("[pin_not_connected]"):
            orphans += re.findall(r"Symbol (#PWR\w+)", blk)
    if not items and not labels and not orphans:
        break
    t = sch.read_text()
    for ref in orphans:  # power symbols that only served the removed parts
        for m in re.finditer(r"\t\(symbol\n\t\t\(lib_id \"power:[^\"]+\"\)[\s\S]*?\n\t\)\n", t):
            if f'(property "Reference" "{ref}"' in m.group(0):
                t = t[:m.start()] + t[m.end():]
                print("removed power symbol", ref)
                break
    for x, y, name in labels:  # dangling labels left by the removed header
        pat = re.compile(r'\t\((?:global_label|label) "' + re.escape(name) + r'"\n(?:\t\t[^\n]*\n|\t\t\t[^\n]*\n|\t\t\t\t[^\n]*\n|\t\t\t\t\t[^\n]*\n|\t\t\t\t\t\t[^\n]*\n)*?\t\t\(at ' + re.escape(f"{float(x):g}") + r' ' + re.escape(f"{float(y):g}") + r'[^\n]*\n[\s\S]*?\n\t\)\n')
        m = pat.search(t)
        if m:
            t = t[:m.start()] + t[m.end():]
            print("removed label", name)
    removed = 0
    for x, y, L in items:
        x, y, L = float(x), float(y), float(L)
        for m in WIRE.finditer(t):
            a, b, c, d = map(float, m.groups())
            ends = ((a, b), (c, d))
            if any(abs(ex - x) < 0.02 and abs(ey - y) < 0.02 for ex, ey in ends) and abs(math.hypot(c - a, d - b) - L) < 0.02:
                t = t[:m.start()] + t[m.end():]
                removed += 1
                break
    sch.write_text(t)
    print("removed", removed, "of", len(items))
    if not removed:
        break
