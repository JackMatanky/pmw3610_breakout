import json,sys
d=json.load(open(sys.argv[1]))
for v in d["violations"]:
    if v["severity"]=="error" or "-a" in sys.argv:
        print(v["type"],v["severity"],"|",v["description"][:70],"|"," ; ".join(i["description"][:60]+f' @({i["pos"]["x"]:.2f},{i["pos"]["y"]:.2f})' for i in v["items"]))
for u in d["unconnected_items"]:
    print("UNCONN"," ; ".join(i["description"][:50] for i in u["items"]))
