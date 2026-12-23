"""Task-13: pull the Samsung DC-bias curve (25 C, 1 kHz, DeltaC %) out of a saved product page and write lib/bias-curves/<part>.json.

Usage (fetch is a separate, online step; the page is untrusted data, parse it with -I):
  curl -s -A "Mozilla/5.0" https://product.samsungsem.com/mlcc/<PART>.do -o <empty dir>/<PART>.html
  python3 -I cad/extract_bias_curve.py <PART> <page.html> lib/bias-curves/<PART>.json
Then `python3 -I cad/extract_bias_curve.py --check <PART> <volts>` prints dC at that voltage (linear interpolation).
"""
import json
import sys
from pathlib import Path


def extract(html):
    key = '"graphType" : "DCBias"'
    i = html.index(key)
    start = html.rindex("{", 0, i)
    obj, _ = json.JSONDecoder().raw_decode(html[start:])
    part = obj["selectPartsList"][0]
    pts = []
    for ch in part["chartList"]:
        if ch["asixYOption"] == "DeltaC":
            pts = [(float(d["x"]), float(d["y"])) for d in ch["data"]]
    return {"temp_C": part["degC"], "freq_Hz": part["dsDcFre"], "adc": part["adc"], "points_V_dC_percent": pts}


def dc_at(curve, v):
    p = curve["points_V_dC_percent"]
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if x0 <= v <= x1:
            return y0 + (y1 - y0) * (v - x0) / (x1 - x0)
    raise ValueError("voltage outside curve")


if sys.argv[1] == "--check":
    c = json.load(open(Path(__file__).resolve().parent.parent / "lib/bias-curves" / f"{sys.argv[2]}.json"))
    print(f"{sys.argv[2]} dC at {sys.argv[3]} V = {dc_at(c, float(sys.argv[3])):.2f} %")
else:
    part, page, out = sys.argv[1:4]
    c = extract(open(page).read())
    c["part"] = part
    c["source"] = f"https://product.samsungsem.com/mlcc/{part}.do (retrieved 2026-12-23)"
    c["note"] = "Samsung product page DCBias chart data, DeltaC in percent of nominal vs DC volts"
    json.dump(c, open(out, "w"), indent=1)
    print(part, len(c["points_V_dC_percent"]), "points, V max", c["points_V_dC_percent"][-1][0])
