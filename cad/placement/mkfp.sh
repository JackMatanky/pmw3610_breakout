#!/bin/sh
# Regenerates _fp.pretty (KiCad 10 format copies of every footprint used by the study).
# Run from this directory:  sh mkfp.sh
rm -rf _fp.pretty && mkdir _fp.pretty
python3 -E - <<'PY'
import shutil
from fplib import SOURCES
for k, p in SOURCES.items():
    shutil.copy(p, f"_fp.pretty/{k}.kicad_mod")
PY
kicad-cli fp upgrade --force _fp.pretty
