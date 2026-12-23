"""Footprint loading helpers for the placement study (text based, no pcbnew needed)."""
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STOCK = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")

SOURCES = {
    "C0603": STOCK / "Capacitor_SMD.pretty/C_0603_1608Metric.kicad_mod",
    "C0805": STOCK / "Capacitor_SMD.pretty/C_0805_2012Metric.kicad_mod",
    "R0603": STOCK / "Resistor_SMD.pretty/R_0603_1608Metric.kicad_mod",
    "SOT23-5": STOCK / "Package_TO_SOT_SMD.pretty/SOT-23-5.kicad_mod",
    "PMW": ROOT / "lib/pod.pretty/PMW3610_pod.kicad_mod",
    "HIROSE": ROOT / "lib/pod.pretty/HRS_FH34SRJ-8S-0.5SH_50_.kicad_mod",
    "HDR7": STOCK / "Connector_PinHeader_2.54mm.pretty/PinHeader_1x07_P2.54mm_Vertical.kicad_mod",
    "SJ3": STOCK / "Jumper.pretty/SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm_NumberLabels.kicad_mod",
    "SJ2": STOCK / "Jumper.pretty/SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm.kicad_mod",
    "TP": STOCK / "TestPoint.pretty/TestPoint_Pad_D1.5mm.kicad_mod",
}
LIBNAME = {"PMW": "pod", "HIROSE": "pod"}


def sexp_blocks(text, start=0):
    """Depth-1 child forms of the form starting at `start` (returns (b, e) pairs)."""
    out, depth, i, in_str, b = [], 0, start, False, None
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


def num(s):
    return float(s)


class Footprint:
    def __init__(self, key):
        self.key = key
        self.text = (Path(__file__).resolve().parent / "_fp.pretty" / f"{key}.kicad_mod").read_text()
        self.name = re.match(r'\(footprint "([^"]+)"', self.text).group(1)
        self.pads = []
        for b, e in sexp_blocks(self.text):
            blk = self.text[b:e]
            if blk.startswith("(pad "):
                self.pads.append(self._pad(blk))

    @staticmethod
    def _pad(blk):
        m = re.match(r'\(pad "?([^"\s]*)"? (\w+) (\w+)', blk)
        num_, ptype, shape = m.groups()
        at = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        size = re.search(r"\(size ([\d.]+) ([\d.]+)\)", blk)
        drill = re.search(r"\(drill (?:oval )?([\d.]+)", blk)
        layers = re.search(r"\(layers ([^)]*)\)", blk).group(1)
        w, h = float(size.group(1)), float(size.group(2))
        cx, cy = float(at.group(1)), float(at.group(2))
        if shape == "custom":  # use the bounding box of anchor + primitives
            xs, ys = [-w / 2, w / 2], [-h / 2, h / 2]
            for c in re.finditer(r"\(gr_circle\s+\(center ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)", blk):
                a, b, e1, e2 = map(float, c.groups())
                r = math.hypot(e1 - a, e2 - b)
                xs += [a - r, a + r]; ys += [b - r, b + r]
            for pl in re.finditer(r"\(gr_poly\s+\(pts\s+((?:\(xy [-\d.]+ [-\d.]+\)\s*)+)\)", blk):
                for a, b in re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", pl.group(1)):
                    xs.append(float(a)); ys.append(float(b))
            cx += (min(xs) + max(xs)) / 2
            cy += (min(ys) + max(ys)) / 2
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            shape = "rect"
        return dict(num=num_, type=ptype, shape=shape, x=cx, y=cy,
                    rot=float(at.group(3) or 0), w=w, h=h,
                    drill=float(drill.group(1)) if drill else 0.0,
                    cu=("*.Cu" in layers or "F.Cu" in layers, "*.Cu" in layers or "B.Cu" in layers))

    def courtyard(self):
        m = re.search(r'\(fp_rect\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(layer)[\s\S])*?\(layer "F.CrtYd"\)', self.text)
        if m:
            x0, y0, x1, y1 = map(float, m.groups())
            return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)
        xs, ys = [], []
        for ln in re.finditer(r'\(fp_(?:line|poly)[\s\S]*?\(layer "F.CrtYd"\)', self.text):
            for a, b in re.findall(r"\((?:xy|start|end) ([-\d.]+) ([-\d.]+)\)", ln.group(0)):
                xs.append(float(a)); ys.append(float(b))
        return min(xs), min(ys), max(xs), max(ys)


if __name__ == "__main__":
    for k in SOURCES:
        f = Footprint(k)
        print(k, f.name, "pads", len(f.pads), "crtyd", [round(v, 2) for v in f.courtyard()])
