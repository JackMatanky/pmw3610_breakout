"""Diff the breakout netlist against the SideraKB reference (cad/sidera-netlist.txt) and check
that every difference is on the allowed list. Exit code 1 if anything is unlisted.

Usage: kicad-cli sch export netlist pmw3610_breakout.kicad_sch --format kicadsexpr -o /tmp/breakout.net
       python3 -I cad/netlist_diff.py /tmp/breakout.net cad/sidera-netlist.txt > cad/netlist-diff.txt

Nets are compared by their member pins (REF.PIN), because auto-generated net names differ. Method:
1. Pins only in the reference / only in the breakout (parts removed, replaced, added).
2. For pins in both, the reference nets and the breakout nets are restricted to those pins and compared as partitions:
   a breakout net that holds pins from two reference nets is a MERGE, a reference net split over two breakout nets is a SPLIT.
3. Each difference is checked against the allowed lists below (the part removals and the connector swap).
"""

import re
import sys

REMOVED_PARTS = {
    "C10",
    "J1",
    "JP1",
    "JP2",
    "TP1",
    "TP2",
    "TP3",
}  # removed parts; JP2 removed in v0.2
REMOVED_PINS = {"J2.MP"}  # connector replaced: mount pin gone
ADDED_PINS = {"J2.S1", "J2.S2"}  # Hirose shield pads, tied to GND
ALLOWED_MERGES = [
    {"VDDIO", "VIN"},  # JP1 removed: VDDIO fixed to VIN
    {"Net-(J2-Pin_8)", "nRESET"},
]  # JP2 removed: cable pin 8 wired to nRESET (v0.2)
ALLOWED_NEW_ON_NET = {"GND": ADDED_PINS}


def parse_breakout(path):
    s = open(path).read()
    s = s[s.index("(nets") :]
    nets = {}
    for blk in re.split(r"\n\t\t\(net\n", s)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
        nets[name] = frozenset(
            f"{r}.{p}"
            for r, p in re.findall(
                r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk
            )
        )
    return nets


def parse_ref(path):
    nets = {}
    for line in open(path):
        if (
            line.startswith("#")
            or "|" not in line
            or line.startswith('"')
            or line.startswith("Reference")
        ):
            continue
        name, rest = [x.strip() for x in line.split("|", 1)]
        if rest:
            nets[name] = frozenset(
                re.sub(r"\(.*\)", "", t) for t in rest.split()
            )
    return nets


breakout, ref = parse_breakout(sys.argv[1]), parse_ref(sys.argv[2])
ref_pin_net = {p: n for n, ps in ref.items() for p in ps}
breakout_pin_net = {p: n for n, ps in breakout.items() for p in ps}
unlisted = []
print(f"reference nets: {len(ref)}   breakout nets: {len(breakout)}\n")

# 1. pin-level differences
only_ref = sorted(set(ref_pin_net) - set(breakout_pin_net))
only_breakout = sorted(set(breakout_pin_net) - set(ref_pin_net))
print("## Pins only in the reference (removed)")
for p in only_ref:
    ok = p.split(".")[0] in REMOVED_PARTS or p in REMOVED_PINS
    print(f"- {p} (net {ref_pin_net[p]})  [{'listed' if ok else 'UNLISTED'}]")
    if not ok:
        unlisted.append(f"removed pin {p}")
print("\n## Pins only in the breakout (added)")
for p in only_breakout:
    ok = p in ADDED_PINS
    print(
        f"- {p} (net {breakout_pin_net[p]})  [{'listed' if ok else 'UNLISTED'}]"
    )
    if not ok:
        unlisted.append(f"added pin {p}")
for n, pins in ALLOWED_NEW_ON_NET.items():
    for p in pins:
        if p in breakout_pin_net and not breakout_pin_net[p].upper().endswith(
            n
        ):
            print(
                f"- {p} is expected on GND but is on {breakout_pin_net[p]}  [UNLISTED]"
            )
            unlisted.append(f"{p} not on {n}")

# 2. partition comparison on common pins
common = set(ref_pin_net) & set(breakout_pin_net)
print("\n## Reference nets that vanish or merge")
ref_to_breakout = {}
for n, pins in sorted(ref.items()):
    c = pins & common
    targets = {breakout_pin_net[p] for p in c}
    ref_to_breakout[n] = targets
    if not c:
        print(f"- {n}: net removed (no pin survives)  {sorted(pins)}")
for pn in sorted(breakout):
    srcs = sorted(n for n, t in ref_to_breakout.items() if pn in t)
    if len(srcs) > 1:
        ok = any(set(srcs) == m for m in ALLOWED_MERGES)
        print(
            f"- MERGE: reference nets {srcs} -> breakout net {pn}  [{'listed' if ok else 'UNLISTED'}]"
        )
        if not ok:
            unlisted.append(f"merge {srcs}")
for n, t in sorted(ref_to_breakout.items()):
    if len(t) > 1:
        print(
            f"- SPLIT: reference net {n} -> breakout nets {sorted(t)}  [UNLISTED]"
        )
        unlisted.append(f"split {n}")

print("\n## Net-by-net result")
for n, pins in sorted(ref.items()):
    c = pins & common
    if not c:
        print(f"{n}: removed")
        continue
    pn = sorted(ref_to_breakout[n])[0]
    state = "same pins" if pins == breakout[pn] else "changed"
    print(
        f"{n} -> {pn}: {state}; lost {sorted(pins - breakout[pn])}, gained {sorted(breakout[pn] - pins)}"
    )

print("\n## Parts")
rp = {p.split(".")[0] for p in ref_pin_net}
pp = {p.split(".")[0] for p in breakout_pin_net}
print("only in reference:", sorted(rp - pp))
print("only in pmw3610_breakout:", sorted(pp - rp))
for r in sorted(rp - pp):
    if r not in REMOVED_PARTS:
        unlisted.append(f"part {r} missing")
for r in sorted(pp - rp):
    unlisted.append(f"new part {r}")

print(f"\nUNLISTED DIFFERENCES: {len(unlisted)}")
for u in unlisted:
    print("-", u)
sys.exit(1 if unlisted else 0)
