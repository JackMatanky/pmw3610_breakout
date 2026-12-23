"""Generate a candidate .kicad_pcb (parts + outline + GND zone) and stub/route it with a small grid router.

Frame: U1 (PMW3610_pod) origin = footprint origin, KiCad Y down, mm.
Run through build.py (python3 -E -s build.py).
"""
import heapq
import math
import re
import uuid
from array import array
from pathlib import Path

import numpy as np

from fplib import Footprint

G = 0.05  # raster pitch, mm
CLR = 0.15  # copper clearance
EDGE_CLR = 0.36  # router copper to Edge.Cuts (rule is 0.30; margin for raster error)
VIA_D, VIA_DRILL = 0.6, 0.3
INF = float("inf")
BCU_COST = 1.6  # B.Cu carries the ground pour, keep signals on F.Cu where possible

LIBNAME = {"PMW": "pod", "HIROSE": "pod"}
FPNAME = {"C0603": "Capacitor_SMD:C_0603_1608Metric", "C0805": "Capacitor_SMD:C_0805_2012Metric",
          "R0603": "Resistor_SMD:R_0603_1608Metric", "SOT23-5": "Package_TO_SOT_SMD:SOT-23-5",
          "PMW": "pod:PMW3610_pod", "HIROSE": "pod:HRS_FH34SRJ-8S-0.5SH_50_",
          "HDR7": "Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical",
          "SJ3": "Jumper:SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm_NumberLabels",
          "SJ2": "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "TP": "TestPoint:TestPoint_Pad_D1.5mm"}

WIDTH = {"GND": 0.3, "VIN": 0.3, "+1V8": 0.3, "VCSEL": 0.3, "VCSEL_N": 0.3, "VCP": 0.5, "CP": 0.5, "CN": 0.5}
DEFAULT_WIDTH = 0.2
# width options tried in order when a connection cannot be routed
WIDTH_OPTIONS = {"VCP": [0.5, 0.3, 0.2], "CP": [0.5, 0.3, 0.2], "CN": [0.5, 0.3, 0.2], "GND": [0.3, 0.2],
                 "VIN": [0.3, 0.2], "+1V8": [0.3, 0.2], "VCSEL": [0.3, 0.2, 0.15], "VCSEL_N": [0.3, 0.2]}
DEFAULT_OPTIONS = [0.2, 0.15]


def uid():
    return str(uuid.uuid4())


def rot_pt(x, y, rot):
    t = math.radians(rot)
    c, s = round(math.cos(t), 10), round(math.sin(t), 10)
    return x * c + y * s, -x * s + y * c


class Part:
    def __init__(self, ref, key, x, y, rot=0, value="", courtyard=None):
        self.ref, self.key, self.x, self.y, self.rot, self.value = ref, key, x, y, rot, value or key
        self.fp = Footprint(key)
        self.court_override = courtyard
        self.pads = []  # world pads
        for p in self.fp.pads:
            wx, wy = rot_pt(p["x"], p["y"], rot)
            w, h = (p["w"], p["h"]) if rot % 180 == 0 else (p["h"], p["w"])
            self.pads.append(dict(p, wx=self.x + wx, wy=self.y + wy, ww=w, wh=h, ref=ref))

    def court(self):
        x0, y0, x1, y1 = self.court_override or (self._tp_court() if self.key == "TP" else self.fp.courtyard())
        pts = [rot_pt(a, b, self.rot) for a in (x0, x1) for b in (y0, y1)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return self.x + min(xs), self.y + min(ys), self.x + max(xs), self.y + max(ys)

    def _tp_court(self):
        return -1.3, -1.3, 1.3, 1.3

    def text(self, netid):
        t = self.fp.text
        t = re.sub(r'^\(footprint "[^"]*"', f'(footprint "{FPNAME[self.key]}"', t, count=1)
        t = re.sub(r'\n\t\(version \d+\)\n\t\(generator "[^"]*"\)\n\t\(generator_version "[^"]*"\)', "", t, count=1)
        at = f"(at {self.x:.4f} {self.y:.4f}{' ' + str(self.rot) if self.rot else ''})"
        t = t.replace('\n\t(layer "F.Cu")', f'\n\t(layer "F.Cu")\n\t(uuid "{uid()}")\n\t{at}', 1)
        if self.court_override:
            cx0, cy0, cx1, cy1 = self.court_override
            t = re.sub(r'(\(fp_rect\s+\(start )[-\d.]+ [-\d.]+(\)\s+\(end )[-\d.]+ [-\d.]+(\)(?:(?!\(layer)[\s\S])*?\(layer "F.CrtYd"\))',
                       lambda m: f"{m.group(1)}{cx0} {cy0}{m.group(2)}{cx1} {cy1}{m.group(3)}", t, count=1)
        t = re.sub(r'(\(property "Reference" )"[^"]*"', rf'\1"{self.ref}"', t, count=1)
        t = re.sub(r'(\(property "Value" )"[^"]*"', rf'\1"{self.value}"', t, count=1)
        # hide Reference/Value text (placement study; silk is not evaluated)
        t = re.sub(r'(\(property "(?:Reference|Value)" "[^"]*"\n\t\t\(at [^\n]*\)\n\t\t\(layer "[^"]*"\))', r"\1\n\t\t(hide yes)", t)
        # pad nets and rotation
        from fplib import sexp_blocks
        out, last = [], 0
        for b, e in sexp_blocks(t):
            blk = t[b:e]
            if not blk.startswith("(pad "):
                continue
            num = re.match(r'\(pad "?([^"\s]*)"?', blk).group(1)
            if self.rot:
                def fix(m):
                    ang = float(m.group(3) or 0) + self.rot
                    return f"(at {m.group(1)} {m.group(2)} {ang:g})"
                blk = re.sub(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", fix, blk, count=1)
            net = netid.get((self.ref, num))
            if net:
                blk = blk[:-1] + f'\n\t\t\t(net {net[0]} "{net[1]}")\n\t\t)'
            out.append((b, e, blk))
        for b, e, blk in reversed(out):
            t = t[:b] + blk + t[e:]
        t = re.sub(r'\(uuid "[^"]*"\)', lambda m: f'(uuid "{uid()}")', t)
        return "\t" + t.rstrip().replace("\n", "\n\t")


def _hdil(mask, dx):
    if dx == 0:
        return mask
    c = np.cumsum(mask, axis=1, dtype=np.int32)
    c = np.concatenate([np.zeros((mask.shape[0], 1), np.int32), c], axis=1)
    W = mask.shape[1]
    hi = np.minimum(np.arange(W) + dx + 1, W)
    lo = np.maximum(np.arange(W) - dx, 0)
    return (c[:, hi] - c[:, lo]) > 0


def dil(mask, r):
    """Disk dilation of a bool array by radius r (cells)."""
    R = int(math.ceil(r))
    H, W = mask.shape
    out = np.zeros_like(mask)
    hd = {}
    for dy in range(-R, R + 1):
        dx = int(math.floor(math.sqrt(max(r * r - dy * dy, 0))))
        if dx not in hd:
            hd[dx] = _hdil(mask, dx)
        h = hd[dx]
        ys0, ys1 = max(0, dy), min(H, H + dy)
        out[ys0:ys1] |= h[ys0 - dy:ys1 - dy]
    return out


class Board:
    def __init__(self, parts, rects, slot, nets, gnd="GND"):
        self.parts = {p.ref: p for p in parts}
        self.rects, self.slot, self.nets = rects, slot, nets  # nets: (ref,pin)->name
        names = sorted({n for n in nets.values()})
        self.netid = {n: i + 1 for i, n in enumerate(names)}
        self.pad_net = {(r, p): (self.netid[n], n) for (r, p), n in nets.items()}
        xs = [r[0] for r in rects] + [r[2] for r in rects]
        ys = [r[1] for r in rects] + [r[3] for r in rects]
        self.x0, self.y0 = min(xs) - 1.0, min(ys) - 1.0
        self.W = int((max(xs) - self.x0 + 1.0) / G) + 2
        self.H = int((max(ys) - self.y0 + 1.0) / G) + 2
        self.cu = [np.zeros((self.H, self.W), np.int16) for _ in range(2)]
        self.area_mask = self._board_mask()
        self.tracks, self.vias = [], []
        self.holeblk = np.zeros((self.H, self.W), bool)  # via centres closer than 0.25 mm hole-to-hole to a drill
        self.padcells = {}
        self.padcore = {}
        self.failures = []
        self.bcu_cost = BCU_COST
        for p in self.parts.values():
            for pad in p.pads:
                self._paint_pad(pad)
        for p in self.parts.values():
            for pad in p.pads:
                if pad.get('drill'):
                    self._hole(pad['wx'], pad['wy'], pad['drill'] / 2, 0.45)  # JLCPCB pad hole-to-hole 0.45 mm
        self.cache = {}

    # ---- raster helpers
    def ix(self, x):
        return int(round((x - self.x0) / G))

    def iy(self, y):
        return int(round((y - self.y0) / G))

    def px(self, i):
        return self.x0 + i * G

    def py(self, j):
        return self.y0 + j * G

    def _hole(self, x, y, r, gap=0.25):
        R = (r + VIA_DRILL / 2 + gap + 0.05) / G
        i, j = self.ix(x), self.iy(y)
        n = int(math.ceil(R))
        for dj in range(-n, n + 1):
            for di in range(-n, n + 1):
                if di * di + dj * dj <= R * R and 0 <= j + dj < self.H and 0 <= i + di < self.W:
                    self.holeblk[j + dj, i + di] = True

    def _board_mask(self):
        m = np.zeros((self.H, self.W), bool)
        for (a, b, c, d) in self.rects:
            m[self.iy(b):self.iy(d), self.ix(a):self.ix(c)] = True
        a, b, c, d = self.slot
        m[self.iy(b):self.iy(d), self.ix(a):self.ix(c)] = False
        return m

    def _shape_mask(self, pad):
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        X, Y = self.x0 + xx * G, self.y0 + yy * G
        if pad["shape"] in ("circle", "oval") and abs(pad["ww"] - pad["wh"]) < 1e-6:
            return (X - pad["wx"]) ** 2 + (Y - pad["wy"]) ** 2 <= (pad["ww"] / 2) ** 2
        return (abs(X - pad["wx"]) <= pad["ww"] / 2 + 1e-9) & (abs(Y - pad["wy"]) <= pad["wh"] / 2 + 1e-9)

    def _paint_pad(self, pad):
        net = self.pad_net.get((pad["ref"], pad["num"]))
        key = (pad["ref"], pad["num"])
        # local window for speed
        i0, i1 = self.ix(pad["wx"] - pad["ww"] / 2 - 0.1), self.ix(pad["wx"] + pad["ww"] / 2 + 0.1)
        j0, j1 = self.iy(pad["wy"] - pad["wh"] / 2 - 0.1), self.iy(pad["wy"] + pad["wh"] / 2 + 0.1)
        ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
        X, Y = self.x0 + ii * G, self.y0 + jj * G
        if pad["shape"] in ("circle", "oval") and abs(pad["ww"] - pad["wh"]) < 1e-6:
            m = (X - pad["wx"]) ** 2 + (Y - pad["wy"]) ** 2 <= (pad["ww"] / 2) ** 2
        else:
            m = (abs(X - pad["wx"]) <= pad["ww"] / 2 + 1e-9) & (abs(Y - pad["wy"]) <= pad["wh"] / 2 + 1e-9)
        nid = net[0] if net else 9999  # unnetted pads are obstacles for everyone
        layers = [0] if pad["type"] == "smd" else [0, 1]
        cells = []
        for L in layers:
            self.cu[L][jj[m], ii[m]] = nid
            cells += [(L, int(a), int(b)) for a, b in zip(ii[m], jj[m])]
        self.padcells[key] = cells
        # core cells (inset) are used as route start/goal so tracks end well inside the pad copper
        inset = 0.075
        if pad["shape"] in ("circle", "oval") and abs(pad["ww"] - pad["wh"]) < 1e-6:
            core = (X - pad["wx"]) ** 2 + (Y - pad["wy"]) ** 2 <= max(pad["ww"] / 2 - inset, 0.04) ** 2
        else:
            core = (abs(X - pad["wx"]) <= max(pad["ww"] / 2 - inset, 0.03)) & (abs(Y - pad["wy"]) <= max(pad["wh"] / 2 - inset, 0.03))
        self.padcore[key] = [(L, int(a), int(b)) for L in layers for a, b in zip(ii[core], jj[core])]

    def blocked(self, L, net, halfw, extra=0.0):
        k = (L, net, round(halfw, 3), round(extra, 3))
        if k not in self.cache:
            other = (self.cu[L] != 0) & (self.cu[L] != net)
            r = (CLR + halfw + extra) / G + 0.5
            b = dil(other, r)
            outside = ~self.area_mask
            b |= dil(outside, (EDGE_CLR + halfw + extra) / G + 0.5)
            self.cache[k] = bytearray(b.astype(np.uint8).ravel().tobytes())
        return self.cache[k]

    # ---- routing
    def route_net(self, name, pads, width, force_tracks=False):
        """pads: list of (ref, pin). Connect all with tracks/vias. Returns number of failed connections."""
        nid = self.netid[name]
        W, H = self.W, self.H
        hw = width / 2
        blk = [self.blocked(0, nid, hw), self.blocked(1, nid, hw)]
        viablk = [self.blocked(0, nid, VIA_D / 2 - hw + hw), self.blocked(1, nid, VIA_D / 2)]
        viablk = [self.blocked(0, nid, VIA_D / 2), self.blocked(1, nid, VIA_D / 2)]
        pad_cells = {p: set(self.padcore[p]) for p in pads}
        if name == "GND" and not force_tracks:
            fails = 0
            main = self._main_pour(nid, pads)
            for pk in pads:
                if any(c[0] == 1 for c in self.padcells[pk]):
                    continue  # through-hole pad already touches the B.Cu pour
                path = self._astar(nid, set(pad_cells[pk]), set(), (0, 0), blk, viablk, True, main)
                if path is None:
                    fails += 1
                    self.failures.append((name, pk))
                    continue
                self._commit(nid, path, width)
            return fails
        # tree = first pad
        tree = set(pad_cells[pads[0]])
        tree_pads = [pads[0]]
        todo = pads[1:]
        fails = 0
        cuF, cuB = self.cu[0], self.cu[1]
        while todo:
            cx = np.mean([next(pd["wx"] for pd in self.parts[r].pads if pd["num"] == n) for r, n in tree_pads])
            cy = np.mean([next(pd["wy"] for pd in self.parts[r].pads if pd["num"] == n) for r, n in tree_pads])
            def d(p):
                pd = next(q for q in self.parts[p[0]].pads if q["num"] == p[1])
                return math.hypot(pd["wx"] - cx, pd["wy"] - cy)
            tgt = min(todo, key=d)
            todo.remove(tgt)
            tpad = next(q for q in self.parts[tgt[0]].pads if q["num"] == tgt[1])
            targets = pad_cells[tgt]
            path, width_used = None, width
            opts = [w for w in WIDTH_OPTIONS.get(name, DEFAULT_OPTIONS) if w <= width + 1e-9] or [width]
            for w in opts:
                bl = [self.blocked(0, nid, w / 2), self.blocked(1, nid, w / 2)]
                path = self._astar(nid, tree, targets, (self.ix(tpad["wx"]), self.iy(tpad["wy"])), bl, viablk, name == "GND" and not force_tracks)
                if path is not None:
                    width_used = w
                    break
            if path is None:
                fails += 1
                self.failures.append((name, tgt))
                continue
            self._commit(nid, path, width_used)
            tree |= {n for n in path if n[0] != 'via'} | targets
            tree_pads.append(tgt)
            if name == "GND":
                pass
        return fails

    def _main_pour(self, nid, pads):
        """Flood the free B.Cu area from the through-hole GND pad; returns a bytearray mask of the main pour."""
        from collections import deque
        blkB = np.frombuffer(self.blocked(1, nid, 0.15), np.uint8)
        W, H = self.W, self.H
        seen = bytearray(W * H)
        dq = deque()
        ys, xs = np.nonzero(self.cu[1] == nid)
        for j, i in zip(ys.tolist(), xs.tolist()):
            if not blkB[j * W + i]:
                seen[j * W + i] = 1
                dq.append(j * W + i)
        # also own tracks/vias on B.Cu count as connected copper
        while dq:
            k = dq.popleft()
            for d in (1, -1, W, -W):
                n = k + d
                if 0 <= n < W * H and not seen[n] and not blkB[n] and (d not in (1, -1) or n // W == k // W):
                    seen[n] = 1
                    dq.append(n)
        return seen

    def _astar(self, nid, tree, targets, tcenter, blk, viablk, gnd_mode, main=None):
        W, H = self.W, self.H
        N = W * H
        gscore = [array("d", [INF]) * N, array("d", [INF]) * N]
        came = {}
        heap = []
        cuF, cuB = self.cu[0].ravel(), self.cu[1].ravel()
        hb = self.holeblk.ravel()
        tgt = {(L, i, j) for (L, i, j) in targets}
        tc_i, tc_j = tcenter
        VIA_COST = 80.0

        def h(i, j):
            return math.hypot(i - tc_i, j - tc_j)

        for (L, i, j) in tree:
            n = (L, i, j)
            gscore[L][j * W + i] = 0.0
            heapq.heappush(heap, (0.0 if gnd_mode else h(i, j), 0.0, n))
        moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
        cus = (cuF, cuB)
        expanded = 0
        while heap:
            f, g, node = heapq.heappop(heap)
            L, i, j = node
            if g > gscore[L][j * W + i] + 1e-6:
                continue
            if gnd_mode:
                # goal: a free via site (no copper on either layer, via-clear on both) reached on F.Cu
                idx = j * W + i
                if node not in tree and not viablk[0][idx] and not viablk[1][idx] and cuF[idx] == 0 and cuB[idx] == 0 and main[idx] and not hb[idx]:
                    return self._unwind(came, node, via_end=True)
            elif node in tgt:
                return self._unwind(came, node)
            expanded += 1
            if expanded > 400000:
                return None
            for dx, dy, c in moves:
                ni, nj = i + dx, j + dy
                if ni < 0 or nj < 0 or ni >= W or nj >= H:
                    continue
                idx = nj * W + ni
                if blk[L][idx]:
                    continue
                if dx and dy and (blk[L][j * W + ni] or blk[L][nj * W + i]):
                    continue
                ng = g + c * (self.bcu_cost if L == 1 else 1.0)
                if ng < gscore[L][idx]:
                    gscore[L][idx] = ng
                    came[(L, ni, nj)] = node
                    heapq.heappush(heap, (ng + (0 if gnd_mode else h(ni, nj)), ng, (L, ni, nj)))
            # via
            if not gnd_mode:
                idx = j * W + i
                ownpad = cuF[idx] == nid and cuB[idx] == nid
                if ownpad or (not viablk[0][idx] and not viablk[1][idx] and cuF[idx] in (0, nid) and cuB[idx] in (0, nid) and not hb[idx]):
                    nl = 1 - L
                    ng = g + (0.0 if ownpad else VIA_COST)
                    if not blk[nl][idx] and ng < gscore[nl][idx]:
                        gscore[nl][idx] = ng
                        came[(nl, i, j)] = node
                        heapq.heappush(heap, (ng + h(i, j), ng, (nl, i, j)))
        return None

    def _unwind(self, came, node, via_end=False):
        path = [node]
        while node in came:
            node = came[node]
            path.append(node)
        path.reverse()
        if via_end:
            path.append(("via", path[-1][1], path[-1][2]))
        return path

    def _commit(self, nid, path, width):
        hw = width / 2
        rc = hw / G
        pts = []
        for n in path:
            if n[0] == "via":
                x, y = self.px(n[1]), self.py(n[2])
                self.vias.append((x, y, nid))
                self._hole(x, y, VIA_DRILL / 2)
                self._disk(0, n[1], n[2], VIA_D / 2 / G, nid)
                self._disk(1, n[1], n[2], VIA_D / 2 / G, nid)
                continue
            pts.append(n)
        # split into runs by layer; vias at layer changes
        run = [pts[0]]
        runs = []
        for a, b in zip(pts, pts[1:]):
            if a[0] != b[0]:
                runs.append(run)
                x, y = self.px(a[1]), self.py(a[2])
                if self.cu[0][a[2], a[1]] == nid and self.cu[1][a[2], a[1]] == nid:
                    run = [b]  # layer change on own through-hole copper: no new via
                    continue
                self.vias.append((x, y, nid))
                self._hole(x, y, VIA_DRILL / 2)
                self._disk(0, a[1], a[2], VIA_D / 2 / G, nid)
                self._disk(1, a[1], a[2], VIA_D / 2 / G, nid)
                run = [b]
            else:
                run.append(b)
        runs.append(run)
        for r in runs:
            L = r[0][0]
            # merge collinear moves
            segs, start, prev, dirv = [], r[0], r[0], None
            for q in r[1:]:
                dv = (q[1] - prev[1], q[2] - prev[2])
                if dirv is None:
                    dirv = dv
                elif dv != dirv:
                    segs.append((start, prev))
                    start, dirv = prev, dv
                prev = q
            if prev != start:
                segs.append((start, prev))
            for a, b in segs:
                self.tracks.append((self.px(a[1]), self.py(a[2]), self.px(b[1]), self.py(b[2]), width, L, nid))
            for q in r:
                self._disk(L, q[1], q[2], rc, nid)
        self.cache.clear()

    def _disk(self, L, i, j, r, nid):
        R = int(math.ceil(r))
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                if dx * dx + dy * dy <= r * r + 0.25:
                    jj, ii = j + dy, i + dx
                    if 0 <= jj < self.H and 0 <= ii < self.W and self.cu[L][jj, ii] == 0:
                        self.cu[L][jj, ii] = nid


def outline_polygon(board):
    """Trace the outer boundary of the union of rects (rectilinear), return list of (x,y) corner points (mm)."""
    m = board.area_mask.copy()
    a, b, c, d = board.slot
    m[board.iy(b):board.iy(d), board.ix(a):board.ix(c)] = True  # fill slot for outer trace
    H, W = m.shape
    edges = {}
    for j in range(H):
        for i in range(W):
            if not m[j, i]:
                continue
            if j == 0 or not m[j - 1, i]:
                edges[(i, j)] = (i + 1, j)
            if i == W - 1 or not m[j, i + 1]:
                edges.setdefault((i + 1, j), None)
                edges[(i + 1, j)] = (i + 1, j + 1)
            if j == H - 1 or not m[j + 1, i]:
                edges[(i + 1, j + 1)] = (i, j + 1)
            if i == 0 or not m[j, i - 1]:
                edges[(i, j + 1)] = (i, j)
    start = next(iter(edges))
    loop, cur = [start], edges[start]
    while cur != start:
        loop.append(cur)
        cur = edges[cur]
    if len(loop) != len(edges):
        raise ValueError('outline is not a single loop')
    # drop collinear
    pts = []
    n = len(loop)
    for k in range(n):
        p0, p1, p2 = loop[k - 1], loop[k], loop[(k + 1) % n]
        if (p1[0] - p0[0]) * (p2[1] - p1[1]) - (p1[1] - p0[1]) * (p2[0] - p1[0]) != 0:
            pts.append(p1)
    return [(board.x0 + i * G - G / 2, board.y0 + j * G - G / 2) for i, j in pts]


def pcb_text(board, nets_in_use, outline, keepouts=()):
    P = []
    P.append('(kicad_pcb\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(general\n\t\t(thickness 1.6)\n\t\t(legacy_teardrops no)\n\t)\n\t(paper "A4")')
    P.append('\t(layers\n\t\t(0 "F.Cu" signal)\n\t\t(2 "B.Cu" signal)\n\t\t(9 "F.Adhes" user "F.Adhesive")\n\t\t(11 "B.Adhes" user "B.Adhesive")\n\t\t(13 "F.Paste" user)\n\t\t(15 "B.Paste" user)\n\t\t(5 "F.SilkS" user "F.Silkscreen")\n\t\t(7 "B.SilkS" user "B.Silkscreen")\n\t\t(1 "F.Mask" user)\n\t\t(3 "B.Mask" user)\n\t\t(17 "Dwgs.User" user "User.Drawings")\n\t\t(19 "Cmts.User" user "User.Comments")\n\t\t(25 "Edge.Cuts" user)\n\t\t(27 "Margin" user)\n\t\t(31 "F.CrtYd" user "F.Courtyard")\n\t\t(29 "B.CrtYd" user "B.Courtyard")\n\t\t(35 "F.Fab" user)\n\t\t(33 "B.Fab" user)\n\t)')
    P.append('\t(setup\n\t\t(pad_to_mask_clearance 0)\n\t\t(pcbplotparams\n\t\t\t(layerselection 0x00000000_00000000_55555555_5755f5ff)\n\t\t\t(outputdirectory "")\n\t\t)\n\t)')
    P.append('\t(net 0 "")')
    for n, i in sorted(board.netid.items(), key=lambda kv: kv[1]):
        P.append(f'\t(net {i} "{n}")')
    for p in board.parts.values():
        P.append(p.text(board.pad_net))
    for (x0, y0, x1, y1, w, L, nid) in board.tracks:
        P.append(f'\t(segment\n\t\t(start {x0:.4f} {y0:.4f})\n\t\t(end {x1:.4f} {y1:.4f})\n\t\t(width {w})\n\t\t(layer "{"F.Cu" if L == 0 else "B.Cu"}")\n\t\t(net {nid})\n\t\t(uuid "{uid()}")\n\t)')
    for (x, y, nid) in board.vias:
        P.append(f'\t(via\n\t\t(at {x:.4f} {y:.4f})\n\t\t(size {VIA_D})\n\t\t(drill {VIA_DRILL})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net {nid})\n\t\t(uuid "{uid()}")\n\t)')
    n = len(outline)
    for k in range(n):
        a, b = outline[k], outline[(k + 1) % n]
        P.append(f'\t(gr_line\n\t\t(start {a[0]:.3f} {a[1]:.3f})\n\t\t(end {b[0]:.3f} {b[1]:.3f})\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type default)\n\t\t)\n\t\t(layer "Edge.Cuts")\n\t\t(uuid "{uid()}")\n\t)')
    for (x0, y0, x1, y1) in keepouts:
        P.append(f'\t(gr_rect\n\t\t(start {x0:.3f} {y0:.3f})\n\t\t(end {x1:.3f} {y1:.3f})\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type dash)\n\t\t)\n\t\t(fill no)\n\t\t(layer "Dwgs.User")\n\t\t(uuid "{uid()}")\n\t)')
    gid = board.netid.get("GND")
    if gid:
        pts = " ".join(f"(xy {x:.3f} {y:.3f})" for x, y in outline)
        P.append(f'\t(zone\n\t\t(net {gid})\n\t\t(net_name "GND")\n\t\t(layer "B.Cu")\n\t\t(uuid "{uid()}")\n\t\t(hatch edge 0.5)\n\t\t(connect_pads yes\n\t\t\t(clearance 0.15)\n\t\t)\n\t\t(min_thickness 0.2)\n\t\t(filled_areas_thickness no)\n\t\t(fill yes\n\t\t\t(thermal_gap 0.2)\n\t\t\t(thermal_bridge_width 0.3)\n\t\t)\n\t\t(polygon\n\t\t\t(pts {pts})\n\t\t)\n\t)')
    P.append(")")
    return "\n".join(P) + "\n"
