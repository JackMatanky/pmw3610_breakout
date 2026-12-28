"""Remove the Edge.Cuts shapes of footprint U1 from a .kicad_pcb text file (layout C opens the slot)."""
import re
import sys
from pathlib import Path

try:
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
except (IndexError, OSError) as err:
    raise SystemExit(f"usage: strip_slot.py BOARD.kicad_pcb ({err})")
start = text.index('(footprint "') if '(footprint "' in text else -1
pos = text.find('(property "Reference" "U1"')
if pos < 0:
    raise SystemExit("U1 not found")
fp = text.rfind("(footprint ", 0, pos)
depth, i = 0, fp
while True:
    ch = text[i]
    if ch == "(":
        depth += 1
    elif ch == ")":
        depth -= 1
        if depth == 0:
            break
    i += 1
block = text[fp : i + 1]
out, j, n = [], 0, 0
for m in re.finditer(r"\((fp_rect|fp_line)\b", block):
    if m.start() < j:
        continue
    d, k = 0, m.start()
    while True:
        if block[k] == "(":
            d += 1
        elif block[k] == ")":
            d -= 1
            if d == 0:
                break
        k += 1
    item = block[m.start() : k + 1]
    if '(layer "Edge.Cuts")' in item:
        out.append(block[j : m.start()])
        j = k + 1
        n += 1
out.append(block[j:])
try:
    path.write_text(text[:fp] + "".join(out) + text[i + 1 :], encoding="utf-8")
except OSError as err:
    raise SystemExit(f"cannot write {path}: {err}")
print("removed", n)
