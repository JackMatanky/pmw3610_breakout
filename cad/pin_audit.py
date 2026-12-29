"""Check the 16 PMW3610DM-SUDU pads in the exported netlist against the PixArt datasheet.

Usage: kicad-cli sch export netlist BOARD/pmw3610.kicad_sch --format kicadsexpr -o /tmp/breakout.net
       python3 -I cad/pin_audit.py /tmp/breakout.net > cad/pin-audit.txt
       python3 -I cad/pin_audit.py NETLIST BOARD/spec.json   (BOARD = pmw3610 or pmw3610-s)

The pad rules are the datasheet and apply to every variant. A variant spec (JSON) adds one check: every part in "esd_refs" must be in the
netlist, and each of its pins must sit on a cable line (a net with a J2 signal pin), on GND or VIN, or be left open (an unconnected net). The cable lines are J2 pins 2 to 8.

Prints one line per pad (OK or DIFF) and then the checks for supply decoupling and pull-up.
Exit code 1 if any line is DIFF.

Datasheet: lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf
  page 2   pin table (pad number, name, direction)
  page 5   Figure 6, reference circuit (capacitors, tied pins)
"""

import json
import re
import sys
from typing import cast

U = "U1"  # the sensor
# pad: (name, datasheet page, connections that must hold)
#   "net":  a net name the pad must be on
#   "tie":  other pads of U1 that must be on the same net
#   "pins": other pins (REF.PIN) that must be on the same net
#   "alone": nothing else may be on the net
#   "caps": capacitors (value, ...) required between the net and GND
PADS = {
    1: ("+VCSEL", 2, {"tie": [10], "caps": ["10nF"]}),
    2: ("SDIO", 2, {"net": "SDIO", "pins": ["J2.5"]}),
    3: ("SCLK", 2, {"net": "SCLK", "pins": ["J2.6"]}),
    4: ("NC", 2, {"alone": True}),
    5: ("NCS", 2, {"net": "nCS", "pins": ["J2.3"]}),
    6: ("VDDIO", 2, {"net": "VIN", "pins": ["J2.2"], "caps": ["100nF"]}),
    7: ("NRESET", 2, {"net": "nRESET", "pins": ["J2.8", "R1.2"]}),
    8: ("MOTION", 2, {"net": "MOTION", "pins": ["J2.7"]}),
    9: ("VCP", 2, {"caps": ["10uF", "10nF"]}),
    10: ("PASS_T", 2, {"tie": [1]}),
    11: ("GND", 2, {"net": "GND", "pins": ["J2.1"]}),
    12: ("CP", 2, {"pins": ["C4.1"]}),
    13: ("CN", 2, {"pins": ["C4.2"]}),
    14: (
        "VDD",
        2,
        {"net": "+1V8", "pins": ["U2.5"], "caps": ["100nF", "3.3uF"]},
    ),
    15: ("XYLASER", 2, {"tie": [16]}),
    16: ("-VCSEL", 2, {"tie": [15]}),
}
# Figure 6 on page 5: CP-CN capacitor 100 nF (C13).
CP_CN_CAP = "100nF"
# R1 pulls nRESET up to VDDIO. The datasheet gives no value; 10k is the SideraKB design value.
PULLUP = "10k"

UNITS = {"p": 1e-12, "n": 1e-9, "u": 1e-6}


def farads(v):
    m = re.fullmatch(r"([\d.]+)\s*([pnu])F(?:/.*)?", v)
    return float(m.group(1)) * UNITS[m.group(2)] if m else None


def parse(path):
    try:
        with open(path) as f:
            s = f.read()
    except OSError as e:
        sys.exit(f"cannot read netlist {path}: {e}")
    values = dict(
        re.findall(r'\(comp\s*\(ref "([^"]+)"\)\s*\(value "([^"]*)"\)', s)
    )
    s = s[s.index("(nets") :]
    nets = {}
    for blk in re.split(r"\n\t\t\(net\n", s)[1:]:
        m = re.search(r'\(name "([^"]*)"\)', blk)
        if not m:
            continue
        nets[m.group(1)] = {
            f"{r}.{p}"
            for r, p in re.findall(
                r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk
            )
        }
    return values, nets


def has_cap(values, nets, net, value, other="GND"):
    want = farads(value)
    for ref in {p.split(".")[0] for p in nets[net]}:
        near = ref.startswith("C") and farads(values.get(ref, "")) == want
        if near and any(p.startswith(ref + ".") for p in nets[other]):
            return ref
    return None


def main(path, spec):
    values, nets = parse(path)
    pin_net = {p: n for n, ps in nets.items() for p in ps}
    bad = 0
    for pad, (name, page, rule) in PADS.items():
        net = pin_net.get(f"{U}.{pad}")
        errs = []
        if net is None:
            errs.append("pad not in netlist")
        else:
            members = nets[net]
            if "net" in rule and net != rule["net"]:
                errs.append(f"net is {net}, want {rule['net']}")
            for p in cast(list, rule.get("pins") or []):
                if p not in members:
                    errs.append(f"{p} not on net")
            for t in cast(list, rule.get("tie") or []):
                if f"{U}.{t}" not in members:
                    errs.append(f"pad {t} not tied")
            if rule.get("alone") and len(members) != 1:
                errs.append(f"net shares {sorted(members - {f'{U}.{pad}'})}")
            found = []
            for c in cast(list, rule.get("caps") or []):
                ref = has_cap(values, nets, net, c)
                if ref:
                    found.append(f"{ref}={c}")
                else:
                    errs.append(f"no {c} to GND")
        status = "DIFF" if errs else "OK  "
        bad += bool(errs)
        extra = f" caps {', '.join(found)}" if not errs and found else ""
        print(
            f"{status} pad {pad:2d} {name:8s} net {net}  (datasheet p.{page}{', 5' if {'tie', 'caps'} & rule.keys() else ''}){extra}"
            + (f"  <- {'; '.join(errs)}" if errs else "")
        )
    print()
    ref = has_cap(
        values, nets, pin_net[f"{U}.12"], CP_CN_CAP, pin_net[f"{U}.13"]
    )
    print(
        f"{'OK  ' if ref else 'DIFF'} CP-CN capacitor {CP_CN_CAP}: {ref} (datasheet p.5, Figure 6)"
    )
    bad += not ref
    r1 = values.get("R1")
    ok = r1 == PULLUP and "R1.1" in nets[pin_net[f"{U}.6"]]
    print(
        f"{'OK  ' if ok else 'DIFF'} nRESET pull-up R1 = {r1} to VDDIO (value is the SideraKB design value, not in the datasheet)"
    )
    bad += not ok
    for esd in spec.get("esd_refs", []):
        pins = {p: n for p, n in pin_net.items() if p.split(".")[0] == esd}
        cable = {n for p, n in pin_net.items() if re.fullmatch(r"J2\.[2-8]", p)}
        off = {
            p: n
            for p, n in pins.items()
            if n not in cable | {"GND", "VIN"}
            and not n.startswith("unconnected-")
        }
        ok = bool(pins) and not off
        print(
            f"{'OK  ' if ok else 'DIFF'} ESD {esd}: {len(pins)} pins, nets {sorted(set(pins.values()))}"
            + (f"  <- off the cable lines: {off}" if off else "")
        )
        bad += not ok
    print(f"\n{len(PADS)} pads checked, {bad} differences")
    return 1 if bad else 0


spec = {}
if len(sys.argv) > 2:
    try:
        with open(sys.argv[2]) as f:
            spec = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"cannot read spec {sys.argv[2]}: {e}")
sys.exit(main(sys.argv[1], spec))
