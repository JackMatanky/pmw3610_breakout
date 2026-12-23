"""Copy fresh KiCad fab exports from SRC over DST, but only the files whose content changed.

KiCad writes a creation date into every Gerber and drill file. Lines with a date are ignored in the
comparison, so a board that did not change leaves the tracked files untouched.

Usage: python3 -I cad/fab_sync.py SRC DST
"""

import re
import shutil
import sys
from pathlib import Path

DATE = re.compile(rb"CreationDate|date \d{4}-\d\d-\d\d|DRILL file|Created by|Generation")


def body(p):
    return [ln for ln in p.read_bytes().splitlines() if not DATE.search(ln)]


src, dst = Path(sys.argv[1]), Path(sys.argv[2])
for f in sorted(src.rglob("*")):
    if not f.is_file():
        continue
    out = dst / f.relative_to(src)
    if out.exists() and body(out) == body(f):
        continue
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(f, out)
    print("updated", out)
