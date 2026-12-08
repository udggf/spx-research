"""VPS ~/crypto_lab/data, read-only: the pilot's new-rule decisions with their settled results -> /tmp/fwd_rows_v1.json for the 14 Dec read
(crypto_forward_read_1214_v1.py on train2). Keeps only what the read uses."""
import glob, json

O = {(o["t0"], o["coin"]): o["up"] for o in map(json.loads, open("newrule_paper/outcomes.jsonl"))}
out = []
for f in sorted(glob.glob("newrule_paper/decisions_*.jsonl")):
    for line in open(f):
        try: r = json.loads(line)
        except ValueError: continue
        if "side3" not in r or "books" not in r: continue
        out.append(dict(coin=r["coin"], t0=r["t0"], up=O.get((r["t0"], r["coin"])), books={s: {"asks": (b.get("asks") or [])[:1]} for s, b in r["books"].items()},
                        side2=r.get("side2"), p2_side=r.get("p2_side"), side3=r.get("side3"), p3_side=r.get("p3_side"),
                        feats={k: (r.get("feats") or {}).get(k) for k in ("rv60", "r15m", "r60m")}, order=r.get("order")))
json.dump(out, open("/tmp/fwd_rows_v1.json", "w"))
print(len(out), "rows;", sum(x["up"] is not None for x in out), "with a result")
