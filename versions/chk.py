"""Summarise a kicad-cli DRC json report: chk.py REPORT.json [MAX_LINES]."""

import collections
import json
import sys
from pathlib import Path

try:
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 6
except (IndexError, OSError, ValueError) as err:
    raise SystemExit(f"usage: chk.py REPORT.json [MAX_LINES] ({err})")

kinds = collections.Counter(v["type"] for v in report["violations"])
print(
    "violations",
    len(report["violations"]),
    dict(kinds),
    "unconnected",
    len(report["unconnected_items"]),
)
for v in report["violations"][:limit]:
    print(" ", v["type"], [i["description"][:50] for i in v["items"]][:2])
for u in report["unconnected_items"][:3]:
    print("  unconn", [i["description"][:45] for i in u["items"]])
