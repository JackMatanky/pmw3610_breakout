"""Task-10.1: diff the pod netlist against the SideraKB reference (docs/sidera-netlist.txt).

Usage: kicad-cli sch export netlist pod.kicad_sch --format kicadsexpr -o /tmp/pod.net
       python3 -I cad/netlist_diff.py /tmp/pod.net docs/sidera-netlist.txt
Prints markdown. Net names differ between the two (auto names), so nets are compared by their member pins (REF.PIN).
"""
import re
import sys

def parse_pod(path):
    s = open(path).read()
    s = s[s.index("(nets"):]
    nets = {}
    for blk in re.split(r"\n\t\t\(net\n", s)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
        pins = frozenset(f"{r}.{p}" for r, p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk))
        nets[name] = pins
    return nets

def parse_ref(path):
    nets = {}
    for line in open(path):
        if line.startswith("#") or "|" not in line or line.startswith("\"") or line.startswith("Reference"):
            continue
        name, rest = [x.strip() for x in line.split("|", 1)]
        if not rest or name.startswith("#"):
            continue
        pins = frozenset(re.sub(r"\(.*\)", "", t) for t in rest.split())
        nets[name] = pins
    return nets

pod, ref = parse_pod(sys.argv[1]), parse_ref(sys.argv[2])
print("pod nets:", len(pod), " reference nets:", len(ref))
# Part-level differences
rp = {p.split(".")[0] for v in ref.values() for p in v}
pp = {p.split(".")[0] for v in pod.values() for p in v}
print("parts only in reference:", sorted(rp - pp))
print("parts only in pod:", sorted(pp - rp))
print()
# Net-level: match each reference net to the pod net with the largest overlap
for n, pins in sorted(ref.items()):
    best = max(pod.items(), key=lambda kv: len(kv[1] & pins), default=(None, frozenset()))
    bn, bp = best
    if bp == pins:
        print(f"SAME  {n} == {bn}")
    else:
        print(f"DIFF  {n} -> {bn}: removed {sorted(pins - bp)}; added {sorted(bp - pins)}")
matched = set()
for n, pins in ref.items():
    matched |= {k for k, v in pod.items() if v & pins}
for n, pins in sorted(pod.items()):
    if n not in matched:
        print(f"POD-ONLY net {n}: {sorted(pins)}")
