"""Feature-variant shrink: python3 -E shrink2.py NAME FEATS OUTNAME
FEATS: comma list of optional features (header,jp1,jp2,tp,c10) or '-' for none.
Starts from the shrunk base outline of NAME (NAME/shrink.json) plus the feature rectangles, then shrinks again.
Output goes to OUTNAME/ (board + result.json + shrink.json)."""
import contextlib
import io
import json
import sys
from pathlib import Path

import build
import cands

name, feats, out = sys.argv[1], sys.argv[2], sys.argv[3]
NOROUTE = len(sys.argv) > 4 and sys.argv[4] == "noroute"
feat = frozenset() if feats == "-" else frozenset(feats.split(","))
HERE = Path(__file__).resolve().parent
build.MAX_ATTEMPTS = 1
m = float(json.loads((HERE / name / "shrink.json").read_text())["margin"])
base_rects = json.loads((HERE / name / "shrink.json").read_text())["final"][1]
spec = cands.CANDS[name](feat, m)
n_base = len(cands.CANDS[name](frozenset(), m)["rects"])
rects = [list(r) for r in base_rects] + [list(r) for r in spec["rects"][n_base:]]
scratch = Path("/tmp") / f"shrink_{out}"


def trial(rs, outdir, attempts=1):
    build.MAX_ATTEMPTS = attempts
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = build.build(name, feat, outdir=outdir, m=m, rects=[tuple(x) for x in rs], route=not NOROUTE)
    except ValueError:
        return None
    if NOROUTE:
        return r if (r["drc_errors"] == 0 and not r["issues"]) else None
    return r if build.valid(r) else None


cur = None
nb = len(base_rects)
fx0, fx1 = base_rects[0][0], base_rects[0][2]
for web in (0.0, 0.9, 1.8):
    for delta in (0.0, 1.0, 2.0):
        rs = [list(r) for r in rects[:nb]]
        for r in rs:  # widen the side webs (room for more nets crossing from the top side to the bottom side)
            if abs(r[0] - fx0) < 1.2:
                r[0] -= web
            if abs(r[2] - fx1) < 1.2:
                r[2] += web
        rs += [[r[0] - delta, r[1] - delta, r[2] + delta, r[3] + delta] for r in rects[nb:]]
        cur = trial(rs, scratch, 4)
        print(out, "web +", web, "feature rect delta", delta, "valid" if cur else "invalid", flush=True)
        if cur:
            rects = rs
            break
    if cur:
        break
if cur is None:
    sys.exit(1)
print(out, "start", cur["area_mm2"], flush=True)
for step in (0.5, 0.25, 0.1):
    improved = True
    while improved:
        improved = False
        for i in range(len(rects)):
            for edge in range(4):
                new = [list(r) for r in rects]
                if edge == 0: new[i][0] += step
                if edge == 1: new[i][1] += step
                if edge == 2: new[i][2] -= step
                if edge == 3: new[i][3] -= step
                if new[i][2] - new[i][0] < 1 or new[i][3] - new[i][1] < 1:
                    continue
                r = trial(new, scratch)
                if r is not None and r["area_mm2"] < cur["area_mm2"] - 1e-6:
                    rects, cur, improved = new, r, True
                    print(f"  step {step} rect {i} edge {edge}: {cur['area_mm2']}", flush=True)
final = trial(rects, HERE / out, 8)
print(out, "final", final["area_mm2"] if final else None, flush=True)
(HERE / out).mkdir(exist_ok=True)
(HERE / out / "shrink.json").write_text(json.dumps(dict(margin=m, features=sorted(feat), final=[final["area_mm2"], rects]), indent=1))
