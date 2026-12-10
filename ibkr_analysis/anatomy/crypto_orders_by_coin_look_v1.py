"""Owner 8 Dec 2026: "Why is all the trades on solana" - descriptive, VPS ~/crypto_lab/data: per coin, decisions, orders, model chances, asks, volatility."""
import collections, glob, json, statistics as st

R = [json.loads(l) for f in sorted(glob.glob("newrule_paper/decisions_*.jsonl")) for l in open(f)]
R = [r for r in R if (r.get("order") or {}).get("models")]
by = collections.defaultdict(list)
for r in R: by[r["coin"]].append(r)
for c, rs in sorted(by.items()):
    ps = [max(r["p2_side"], r["p3_side"]) for r in rs]; orders = sum(1 for r in rs if r["order"].get("side"))
    asks = [min(v["best"] for v in r["order"]["models"].values() if v.get("best") is not None) for r in rs if any(v.get("best") is not None for v in r["order"]["models"].values())]
    rv = [(r.get("feats") or {}).get("rv60") or 0 for r in rs]
    print(f"{c}: decisions {len(rs)}, orders {orders} ({orders / len(rs):.0%}); model side chance median {st.median(ps):.3f}, share >= 0.56 "
          f"{sum(p >= 0.56 for p in ps) / len(ps):.0%}; best ask on the model's side median {st.median(asks):.2f}; 60-min volatility median {st.median(rv):.1f}")
