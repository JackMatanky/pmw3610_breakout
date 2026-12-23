"""Greedy outline shrink: python3 -E shrink.py NAME [margin]
Starts from the candidate's rectangles and moves every rectangle edge inward in steps (0.5, 0.25, 0.1 mm)
while the board stays fully routed and DRC-clean. Writes NAME/ (final board) and NAME/shrink.json."""
import json
import sys
import io
import contextlib
from pathlib import Path

import build
import cands

name = sys.argv[1]
m = float(sys.argv[2]) if len(sys.argv) > 2 else cands.M
build.MAX_ATTEMPTS = 1
HERE = Path(__file__).resolve().parent
scratch = Path("/tmp") / f"shrink_{name}"


def trial(rects, outdir):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = build.build(name, outdir=outdir, m=m, rects=[tuple(x) for x in rects])
    except ValueError:
        return None
    return r if build.valid(r) else None


rects = [list(r) for r in cands.CANDS[name](frozenset(), m)["rects"]]
cur = trial(rects, scratch)
if cur is None:
    print(name, "start not valid"); sys.exit(1)
print(name, "start", cur["area_mm2"], flush=True)
history = [(cur["area_mm2"], [list(r) for r in rects])]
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
                    history.append((cur["area_mm2"], [list(x) for x in rects]))
                    print(f"  step {step} rect {i} edge {edge}: {cur['area_mm2']}", flush=True)
build.MAX_ATTEMPTS = 8
final = build.build(name, outdir=HERE / name, m=m, rects=[tuple(x) for x in rects])
print(name, "final", final["area_mm2"], "valid", build.valid(final), flush=True)
(HERE / name / "shrink.json").write_text(json.dumps(dict(margin=m, start=history[0], final=[final["area_mm2"], rects], steps=len(history)), indent=1))
