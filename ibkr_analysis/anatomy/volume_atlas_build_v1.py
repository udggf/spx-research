"""Builds volume-pattern-atlas.html from volume_pattern_explorer_v1.json (readable cells only) and the template.
py -3.14 -I volume_atlas_build_v1.py <json> <template html> <out html>"""
import json, sys

J = json.load(open(sys.argv[1])); T = open(sys.argv[2], encoding="utf-8").read()
P = J["periods"]
cells = []
for c in J["cells"]:
    if all(c[p][2] is not None and c[p][2] >= 30 for p in P):
        cells.append([c["code"], c["tf"], c["state"], c["ctx"], c["hz"]] + [[c[p][0], c[p][2], c[p][3], c["m|" + p][0]] for p in P])
D = dict(periods=P, cells=cells, steady=J["steady"], steady_m=J["steady_matched"], sr=J["steady_real"], sp=J["steady_placebo"],
         smr=J["steady_matched_real"], smp=J["steady_matched_placebo"], plain=J["plain"])
open(sys.argv[3], "w", encoding="utf-8").write(T.replace("/*DATA*/null", json.dumps(D, separators=(",", ":"))))
print("cells", len(cells), "bytes", len(json.dumps(D)))
