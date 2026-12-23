"""Derive pod.kicad_sch from the SideraKB schematic (CERN-OHL-P-2.0, commit 02658835).

Changes (Task-5.1/5.2): J2 becomes the Hirose FH34SRJ-8S-0.5SH symbol (lib/hirose_fh34) with
two added shield pins S1/S2 tied to GND; mounting holes H1-H4 dropped; footprints point at
the pod library (lib/pod.pretty); U2 uses the standard SOT-23-5 land pattern; project name set.
Usage: python3 -I cad/make_schematic.py <path to SideraKB clone at 02658835>
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1], "pmw3610_pcb.kicad_sch").read_text()


def split_top(text, start):
    """Return list of (begin, end) of depth-1 forms inside the form that begins at index `start`."""
    out, depth, i, in_str = [], 0, start, False
    b = None
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
            if depth == 2:
                b = i
        elif c == ")":
            if depth == 2:
                out.append((b, i + 1))
            depth -= 1
            if depth == 0:
                break
        i += 1
    return out


forms = split_top(src, 0)
parts = [src[b:e] for b, e in forms]
head = [p for p in parts if "(at 248.92 81.28)" not in p and not p.startswith("(symbol") and not p.startswith("(sheet_instances") and not p.startswith("(embedded_fonts") and not p.startswith("(lib_symbols")]
libsyms = [p for p in parts if p.startswith("(lib_symbols")][0]
instances = [p for p in parts if p.startswith("(symbol")]

# ---- Hirose symbol, converted to the KiCad 9 schematic syntax ----
with tempfile.TemporaryDirectory() as td:
    f = Path(td) / "h.kicad_sym"
    f.write_bytes((root / "lib/hirose_fh34/FH34SRJ-8S-0.5SH_50_.kicad_sym").read_bytes())
    subprocess.run(["kicad-cli", "sym", "upgrade", str(f)], check=True, capture_output=True)
    h = f.read_text()
hs = split_top(h, 0)
hsym = [h[b:e] for b, e in hs if h[b:e].startswith("(symbol")][0]
for junk in ("(show_name no)", "(do_not_autoplace no)", "(in_pos_files yes)", "(duplicate_pin_numbers_are_jumpers no)"):
    hsym = re.sub(r"\n\t*" + re.escape(junk), "", hsym)
hsym = hsym.replace('(pin_names\n\t\t\t(offset 1.016)\n\t\t)', '(pin_names\n\t\t\t(offset 1.016)\n\t\t\t(hide yes)\n\t\t)')
name = "FH34SRJ-8S-0.5SH_50_"
hsym = hsym.replace(f'(symbol "{name}"', f'(symbol "{name}:{name}"', 1)
pin = lambda n, x: (f'\t\t\t(pin passive line\n\t\t\t\t(at {x} -17.78 90)\n\t\t\t\t(length 5.08)\n'
                    f'\t\t\t\t(name "{n}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.016 1.016)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n'
                    f'\t\t\t\t(number "{n}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.016 1.016)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')
# insert shield pins at the end of the pin unit (before its closing paren)
m = re.search(rf'\(symbol "{name}_1_1"', hsym)
close = hsym.index("\n\t\t(embedded_fonts")
unit_end = hsym.rindex("\t\t\t)\n\t\t)", 0, close) + len("\t\t\t)\n")
hsym = hsym[:unit_end] + pin("S1", -5.08) + pin("S2", -2.54) + hsym[unit_end:]
hsym = "\n".join(("\t" + l if l else l) for l in hsym.split("\n"))
hsym = hsym.lstrip("\t")

# U1: charge-pump / laser nodes are passive interconnects, not power inputs
def fix_u1(sym):
    return re.sub(r'\(pin (power_in|input) line(\s+\(at [^\n]*\n\s*\(length [\d.]+\)\n\s*\(name "(?:CP|CN|PASS_T|VCP|XYLASER)")',
                  lambda m: "(pin passive line" + m.group(2), sym)

PWR_FLAG = '''(symbol "power:PWR_FLAG"
\t\t\t(power)
\t\t\t(pin_numbers
\t\t\t\t(hide yes)
\t\t\t)
\t\t\t(pin_names
\t\t\t\t(offset 0)
\t\t\t\t(hide yes)
\t\t\t)
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom yes)
\t\t\t(on_board yes)
\t\t\t(property "Reference" "#FLG"
\t\t\t\t(at 0 1.905 0)
\t\t\t\t(effects
\t\t\t\t\t(font
\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t)
\t\t\t\t\t(hide yes)
\t\t\t\t)
\t\t\t)
\t\t\t(property "Value" "PWR_FLAG"
\t\t\t\t(at 0 3.81 0)
\t\t\t\t(effects
\t\t\t\t\t(font
\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t)
\t\t\t\t)
\t\t\t)
\t\t\t(property "Footprint" ""
\t\t\t\t(at 0 0 0)
\t\t\t\t(effects
\t\t\t\t\t(font
\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t)
\t\t\t\t\t(hide yes)
\t\t\t\t)
\t\t\t)
\t\t\t(property "Datasheet" "~"
\t\t\t\t(at 0 0 0)
\t\t\t\t(effects
\t\t\t\t\t(font
\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t)
\t\t\t\t\t(hide yes)
\t\t\t\t)
\t\t\t)
\t\t\t(property "Description" "Special symbol for telling ERC where power comes from"
\t\t\t\t(at 0 0 0)
\t\t\t\t(effects
\t\t\t\t\t(font
\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t)
\t\t\t\t\t(hide yes)
\t\t\t\t)
\t\t\t)
\t\t\t(symbol "PWR_FLAG_0_0"
\t\t\t\t(pin power_out line
\t\t\t\t\t(at 0 0 90)
\t\t\t\t\t(length 0)
\t\t\t\t\t(name "pwr"
\t\t\t\t\t\t(effects
\t\t\t\t\t\t\t(font
\t\t\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t\t\t)
\t\t\t\t\t\t)
\t\t\t\t\t)
\t\t\t\t\t(number "1"
\t\t\t\t\t\t(effects
\t\t\t\t\t\t\t(font
\t\t\t\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t\t\t\t)
\t\t\t\t\t\t)
\t\t\t\t\t)
\t\t\t\t)
\t\t\t)
\t\t\t(symbol "PWR_FLAG_0_1"
\t\t\t\t(polyline
\t\t\t\t\t(pts
\t\t\t\t\t\t(xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)
\t\t\t\t\t)
\t\t\t\t\t(stroke
\t\t\t\t\t\t(width 0)
\t\t\t\t\t\t(type default)
\t\t\t\t\t)
\t\t\t\t\t(fill
\t\t\t\t\t\t(type none)
\t\t\t\t\t)
\t\t\t\t)
\t\t\t)
\t\t\t(embedded_fonts no)
\t\t)'''

# ---- lib_symbols: drop unused generic MountingPin and MountingHole, add Hirose ----
lforms = split_top(libsyms, 0)
keep = [libsyms[b:e] for b, e in lforms if not (libsyms[b:e].startswith('(symbol "Connector_Generic_MountingPin:') or libsyms[b:e].startswith('(symbol "Mechanical:MountingHole'))]
# Use the installed KiCad library copies of the stock symbols (the SideraKB copies came from another KiCad version and trigger lib_symbol_mismatch)
STOCK_SYMS = Path("/Users/jack/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols")  # the libraries kicad-cli 10 uses
def stock(lib, name):
    txt = (STOCK_SYMS / f"{lib}.kicad_sym").read_text()
    for b, e in split_top(txt, 0):
        if txt[b:e].startswith(f'(symbol "{name}"'):
            return txt[b:e].replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)
    raise KeyError(name)
SWAP = {"Device:C_Small": stock("Device", "C_Small"), "Jumper:SolderJumper_2_Open": stock("Jumper", "SolderJumper_2_Open")}
keep = [SWAP.get(re.match(r'\(symbol "([^"]+)"', k).group(1), k) for k in keep]
keep = [fix_u1(k) if "PMW3610DM-SUDU" in k[:60] else k for k in keep]
PWR_FLAG = stock("power", "PWR_FLAG")
new_lib = "(lib_symbols\n\t\t" + "\n\t\t".join(k.strip() for k in keep) + "\n\t\t" + hsym + "\n\t\t" + PWR_FLAG + "\n\t)"

# ---- instances ----
def prop(block, key, val):
    return re.sub(rf'(\(property "{re.escape(key)}" )"[^"]*"', lambda m: f'{m.group(1)}"{val}"', block, count=1)

# Task-5.3: pod capacitor parts (Samsung MLCC with published DC-bias curves; see docs/circuit-spec.md)
CAPS = {
    "C1": ("3.3uF", "CL21B335KPFNNNE", "C159775"),
    "C2": ("100nF", "CL10B104KB8NNNC", "C1591"),
    "C3": ("100nF", "CL10B104KB8NNNC", "C1591"),
    "C4": ("100nF", "CL10B104KB8NNNC", "C1591"),
    "C5": ("10nF", "CL10B103KB8NNNC", "C1589"),
    "C6": ("10uF", "CL21B106KOQNNNE", "C95841"),
    "C7": ("10nF", "CL10B103KB8NNNC", "C1589"),
    "C8": ("1uF", "CL10A105KB8NNNC", "C15849"),
    "C9": ("1uF", "CL10A105KB8NNNC", "C15849"),
    "C10": ("22nF", "CL10B223KB8NNNC", "C21122"),
}
out_inst = []
for blk in instances:
    ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
    if ref.startswith("H") or ref in ("J1", "JP1", "C10") or ref.startswith("TP"):
        continue  # removed by the Task-6.4 decision (mounting holes, header, VDDIO jumper, C10, test points)
    # keep only the pod project instance
    blk = re.sub(r'\n\t\t\t\(project "pmw3360_pcb_ffc"[\s\S]*?\n\t\t\t\)(?=\n\t\t\)\n\t\))', "", blk)
    blk = blk.replace('(project "pmw3610_pcb"', '(project "pod"')
    if '(property "Value" "VDDIO"' in blk:
        blk = blk.replace('(property "Value" "VDDIO"', '(property "Value" "VIN"')  # VDDIO fixed to VIN (JP1 removed)
    if ref == "J2":
        blk = blk.replace('(lib_id "Connector_Generic_MountingPin:Conn_01x08_MountingPin")', f'(lib_id "{name}:{name}")')
        blk = blk.replace("\t\t(unit 1)\n", "\t\t(mirror y)\n\t\t(unit 1)\n", 1)
        blk = prop(blk, "Value", "FH34SRJ-8S-0.5SH(50)")
        blk = prop(blk, "Footprint", "pod:HRS_FH34SRJ-8S-0.5SH_50_")
        blk = prop(blk, "JLCPCB Part #", "C88372")
        blk = prop(blk, "MFR. Part #", "FH34SRJ-8S-0.5SH(50)")
        blk = re.sub(r'\(pin "MP"\n\t\t\t\(uuid "[^"]*"\)\n\t\t\)', '(pin "S1"\n\t\t\t(uuid "5a1e0001-0000-4000-8000-0000000000a1")\n\t\t)\n\t\t(pin "S2"\n\t\t\t(uuid "5a1e0001-0000-4000-8000-0000000000a2")\n\t\t)', blk)
    elif ref in CAPS:
        val, mpn, jlc = CAPS[ref]
        blk = prop(blk, "Value", val)
        blk = prop(blk, "MFR. Part #", mpn)
        blk = prop(blk, "JLCPCB Part #", jlc)
    elif ref == "U1":
        blk = prop(blk, "Footprint", "pod:PMW3610_pod")
        blk = prop(blk, "MFR. Part #", "PMW3610DM-SUDU")
        blk = prop(blk, "JLCPCB Part #", "C42442560")
    elif ref == "U2":
        blk = prop(blk, "Footprint", "Package_TO_SOT_SMD:SOT-23-5")
        blk = prop(blk, "MFR. Part #", "TLV74318PDBVR")
        blk = prop(blk, "JLCPCB Part #", "C485152")
    out_inst.append(blk)

# ---- shield pins to GND, plus power flags (GND at J2, VIN at the VDD symbol of U2) ----
def wire(a, b, k):
    return (f'(wire\n\t\t(pts\n\t\t\t(xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n'
            f'\t\t(uuid "5a1e0002-0000-4000-8000-0000000000b{k}")\n\t)')

def power_inst(lib, ref, val, x, y, rot, k):
    return (f'(symbol\n\t\t(lib_id "{lib}")\n\t\t(at {x} {y} {rot})\n\t\t(unit 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n'
            f'\t\t(uuid "5a1e0004-0000-4000-8000-0000000000d{k}")\n'
            f'\t\t(property "Reference" "{ref}"\n\t\t\t(at {x} {y} 0)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(hide yes)\n\t\t\t)\n\t\t)\n'
            f'\t\t(property "Value" "{val}"\n\t\t\t(at {x} {y} 0)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(hide yes)\n\t\t\t)\n\t\t)\n'
            f'\t\t(pin "1"\n\t\t\t(uuid "5a1e0005-0000-4000-8000-0000000000e{k}")\n\t\t)\n'
            f'\t\t(instances\n\t\t\t(project "pod"\n\t\t\t\t(path "/0a24e726-7b2f-42a2-8e64-ccc5f26dfd32"\n\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)')

nc = '(no_connect\n\t\t(at 64.77 148.59)\n\t\t(uuid "5a1e0006-0000-4000-8000-0000000000f0")\n\t)'
# the stock SolderJumper_2_Open pins are 1.27 mm longer than the SideraKB copy: stub wires keep JP2 connected
extra = [nc, wire((224.79, 76.2), (226.06, 76.2), 6), wire((233.68, 76.2), (234.95, 76.2), 7), wire((254.0, 83.82), (254.0, 86.36), 0), wire((251.46, 83.82), (251.46, 86.36), 1),
         wire((251.46, 86.36), (252.73, 86.36), 2), wire((252.73, 86.36), (254.0, 86.36), 3), wire((254.0, 86.36), (256.54, 86.36), 4),
         power_inst("power:GND", "#PWR040", "GND", 252.73, 86.36, 0, 0),
         power_inst("power:PWR_FLAG", "#FLG01", "PWR_FLAG", 256.54, 86.36, 270, 1)]
# VDDIO flag at #PWR012 (101.6, 45.72) and VIN flag at #PWR014 (190.5, 59.69) of the source schematic
extra.append(power_inst("power:PWR_FLAG", "#FLG03", "PWR_FLAG", 190.5, 59.69, 90, 3))

head_txt = "\n\t".join(head)
head_txt = re.sub(r'\(title_block[\s\S]*?\n\t\)', '(title_block\n\t\t(title "PMW3610 pod PCB")\n\t\t(rev "0.1")\n\t\t(company "Derived from SideraKB pmw3610-pcb 02658835, CERN-OHL-P-2.0")\n\t\t(comment 1 "Open Source Hardware, CERN-OHL-P v2")\n\t\t(comment 2 "PMW3610DM-SUDU pod with Hirose FH34SRJ 8-way FFC")\n\t)', head_txt, count=1)
sheet = '(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)'
body = "\n\t".join([new_lib] + [i.strip() for i in out_inst] + extra)
text = "(kicad_sch\n\t" + head_txt + "\n\t" + body + "\n\t" + sheet + "\n\t(embedded_fonts no)\n)\n"
# ---- project libraries: nickname "pod" for the three non-stock symbols and the two footprints ----
text = text.replace("pmw3610_pcb:PMW3610DM-SUDU", "pod:PMW3610DM-SUDU").replace("pmw3610_pcb:TLV74318PDBVR", "pod:TLV74318PDBVR")
text = text.replace(f"{name}:{name}", f"pod:{name}")
lf = split_top(text, text.index("(lib_symbols"))
syms = [text[b:e] for b, e in lf if text[b:e].startswith('(symbol "pod:')]
syms = [re.sub(r'^\(symbol "pod:', '(symbol "', s) for s in syms]
(root / "lib/pod.kicad_sym").write_text('(kicad_symbol_lib\n\t(version 20241209)\n\t(generator "kicad_symbol_editor")\n\t(generator_version "9.0")\n\t'
                                       + "\n\t".join(s.replace("\n\t", "\n") if False else s for s in syms) + "\n)\n")
pretty = root / "lib/pod.pretty"
pretty.mkdir(exist_ok=True)
for srcf in ("lib/PMW3610_pod.kicad_mod", "lib/hirose_fh34/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod"):
    data = (root / srcf).read_bytes()
    if "FH34SRJ" in srcf:  # Task-7: 0.05 mm mask expansion so the 0.5 mm pitch pads keep a mask web (was 0.102)
        data = data.replace(b"(solder_mask_margin 0.102)", b"(solder_mask_margin 0.05)")
    (pretty / Path(srcf).name).write_bytes(data)
(root / "fp-lib-table").write_text('(fp_lib_table\n  (version 7)\n  (lib (name "pod")(type "KiCad")(uri "${KIPRJMOD}/lib/pod.pretty")(options "")(descr "Pod footprints (copies of lib/PMW3610_pod.kicad_mod and the Hirose footprint)"))\n)\n')
(root / "sym-lib-table").write_text('(sym_lib_table\n  (version 7)\n  (lib (name "pod")(type "KiCad")(uri "${KIPRJMOD}/lib/pod.kicad_sym")(options "")(descr "PMW3610, TLV74318, Hirose FH34SRJ symbols"))\n)\n')
(root / "pod.kicad_sch").write_text(text)
print("wrote pod.kicad_sch", len(text))
