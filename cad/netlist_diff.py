"""Diff the breakout netlist against the SideraKB reference (cad/sidera-netlist.txt) and check
that every difference is on the allowed list. Exit code 1 if anything is unlisted.

Usage: kicad-cli sch export netlist BOARD/pmw3610.kicad_sch --format kicadsexpr -o /tmp/breakout.net
       python3 -I cad/netlist_diff.py /tmp/breakout.net cad/sidera-netlist.txt > cad/netlist-diff.txt
       python3 -I cad/netlist_diff.py NETLIST cad/sidera-netlist.txt BOARD/spec.json   (BOARD = pmw3610 or pmw3610-s)

The root board has no spec and the lists below are its spec. A variant spec (JSON) adds to them: "removed_parts" (reference parts the
variant may drop), "added_parts" (parts only in the variant, such as ESD arrays; their pins are listed) and "parts" (expected value
and footprint of every part, which turns on the value check). Exit code 1 on any unlisted or value difference.

Nets are compared by their member pins (REF.PIN), because auto-generated net names differ. Method:
1. Pins only in the reference / only in the breakout (parts removed, replaced, added).
2. For pins in both, the reference nets and the breakout nets are restricted to those pins and compared as partitions:
   a breakout net that holds pins from two reference nets is a MERGE, a reference net split over two breakout nets is a SPLIT.
3. Each difference is checked against the allowed lists below (the part removals and the connector swap).
"""

import json
import re
import sys
from pathlib import Path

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
    try:
        with open(path) as f:
            s = f.read()
    except OSError as e:
        sys.exit(f"cannot read netlist {path}: {e}")
    s = s[s.index("(nets") :]
    nets = {}
    for blk in re.split(r"\n\t\t\(net\n", s)[1:]:
        m = re.search(r'\(name "([^"]*)"\)', blk)
        if not m:
            continue
        nets[m.group(1)] = frozenset(
            f"{r}.{p}"
            for r, p in re.findall(
                r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk
            )
        )
    return nets


def parse_ref(path):
    nets = {}
    try:
        lines = Path(path).read_text().splitlines()
    except OSError as e:
        sys.exit(f"cannot read reference netlist {path}: {e}")
    for line in lines:
        if line.startswith(("#", '"', "Reference")) or "|" not in line:
            continue
        name, rest = [x.strip() for x in line.split("|", 1)]
        if rest:
            nets[name] = frozenset(
                re.sub(r"\(.*\)", "", t) for t in rest.split()
            )
    return nets


def parse_comps(path):
    try:
        with open(path) as f:
            s = f.read()
    except OSError as e:
        sys.exit(f"cannot read netlist {path}: {e}")
    return {
        r: (v, f)
        for r, v, f in re.findall(
            r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*(?:\(footprint "([^"]*)"\))?', s
        )
    }


spec = None
if len(sys.argv) > 3:
    try:
        with open(sys.argv[3]) as f:
            spec = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"cannot read spec {sys.argv[3]}: {e}")
if spec:
    REMOVED_PARTS = REMOVED_PARTS | set(spec.get("removed_parts", []))
ADDED_PARTS = set(spec.get("added_parts", [])) if spec else set()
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
    ok = p in ADDED_PINS or p.split(".")[0] in ADDED_PARTS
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
    pn = min(ref_to_breakout[n])
    state = "same pins" if pins == breakout[pn] else "changed"
    print(
        f"{n} -> {pn}: {state}; lost {sorted(pins - breakout[pn])}, gained {sorted(breakout[pn] - pins)}"
    )

print("\n## Parts")
rp = {p.split(".")[0] for p in ref_pin_net}
pp = {p.split(".")[0] for p in breakout_pin_net}
print("only in reference:", sorted(rp - pp))
print("only in the breakout:", sorted(pp - rp))
for r in sorted(rp - pp):
    if r not in REMOVED_PARTS:
        unlisted.append(f"part {r} missing")
for r in sorted(pp - rp):
    if r not in ADDED_PARTS:
        unlisted.append(f"new part {r}")

if spec and "parts" in spec:
    print("\n## Values and footprints against the variant spec")
    comps = parse_comps(sys.argv[1])
    for r, want in sorted(spec["parts"].items()):
        have = comps.get(r)
        if have is None:
            print(f"{r}: MISSING (spec {want['value']}, {want['footprint']})")
            unlisted.append(f"value check: {r} missing")
            continue
        errs = []
        if have[0] != want["value"]:
            errs.append(f"value {have[0]!r}, spec {want['value']!r}")
        if have[1] != want["footprint"]:
            errs.append(f"footprint {have[1]!r}, spec {want['footprint']!r}")
        print(f"{r}: {'DIFF ' + '; '.join(errs) if errs else 'ok'} ({have[0]}, {have[1]})")
        unlisted += [f"value check: {r} {e}" for e in errs]
    for r in sorted(set(comps) - set(spec["parts"]) - ADDED_PARTS):
        if not r.startswith("H"):  # mounting holes carry no value
            print(f"{r}: not in the spec")
            unlisted.append(f"value check: {r} not in the spec")
    print(f"{len(spec['parts'])} parts checked")

print(f"\nUNLISTED DIFFERENCES: {len(unlisted)}")
for u in unlisted:
    print("-", u)
sys.exit(1 if unlisted else 0)
