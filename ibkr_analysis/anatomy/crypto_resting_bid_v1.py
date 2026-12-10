"""PREREG_2026-12-08_crypto-resting-bid-before-open_v1.md: E0 / E1 / E2 on the pilot's own order decisions (VPS ~/crypto_lab/data, read-only)."""
import glob, json, statistics as st

R = [json.loads(l) for f in sorted(glob.glob("newrule_paper/decisions_*.jsonl")) for l in open(f)]
A = {}
for f in glob.glob("newrule_after/books_*.jsonl"):
    for l in open(f):
        try: r = json.loads(l); A[(r["t0"], r["coin"])] = r["snaps"]
        except ValueError: pass
O = {(o["t0"], o["coin"]): o["up"] for o in map(json.loads, open("newrule_paper/outcomes.jsonl"))}
rate = lambda c: 0.05 if c == "BTC" else 0.01  # noqa: E731


def best(b, k): x = (b or {}).get(k) or []; return x[0][0] if x else None


rows = []
for r in R:
    o = r.get("order") or {}
    if not o.get("side") or "models" not in o: continue
    k = (r["t0"], r["coin"]); up = O.get(k); s = o["side"]; cap = o["cap"]
    if up is None: continue
    won = float((up == 1) == (s == "Up")); a0 = best(r["books"][s], "asks"); b0 = best(r["books"][s], "bids")
    snaps = A.get(k) or {}; a35, a25 = best((snaps.get("-3.5") or {}).get(s), "asks"), best((snaps.get("-2.5") or {}).get(s), "asks")
    if a0 is None: continue
    f = rate(r["coin"]); tk = lambda p: won / (p + f * p * (1 - p)) - 1; mk = lambda p: won / p - 1  # noqa: E731
    e0 = tk(a0)
    def rest(q, later):
        if any(x is not None and x <= q + 1e-9 for x in later): return mk(q), "filled", q
        if a25 is not None and a25 <= cap + 1e-9: return tk(a25), "crossed", a25
        return None, "none", None
    q1 = max(round(a0 - 0.01, 2), b0 or 0); e1 = rest(q1, [a35, a25])
    t20 = best((r.get("books_t20") or {}).get(s), "asks")
    e2 = rest(round(t20 - 0.01, 2), [a0, a35, a25]) if t20 is not None else (None, "no t-20 book", None)
    rows.append(dict(coin=r["coin"], won=won, a0=a0, e0=e0, e1=e1, e2=e2, has_after=bool(snaps)))
print(f"settled order decisions: {len(rows)}; with after-books {sum(x['has_after'] for x in rows)}")
print(f"E0: mean ask {st.mean(x['a0'] for x in rows):.3f}, won {st.mean(x['won'] for x in rows):.0%}, {st.mean(x['e0'] for x in rows):+.1%} a trade, total {sum(x['e0'] for x in rows):+.2f}")
for nm in ("e1", "e2"):
    got = [x for x in rows if x[nm][0] is not None]; fil = [x for x in rows if x[nm][1] == "filled"]; unf = [x for x in rows if x[nm][1] != "filled"]
    print(f"{nm.upper()}: filled {len(fil)} of {len(rows)} ({len(fil) / len(rows):.0%}), crossed {sum(x[nm][1] == 'crossed' for x in rows)}, no trade {sum(x[nm][1] == 'none' for x in rows)}; "
          f"traded {len(got)}, {st.mean(x[nm][0] for x in got):+.1%} a trade, total {sum(x[nm][0] for x in got):+.2f}; mean price {st.mean(x[nm][2] for x in got):.3f}")
    if fil: print(f"    filled won {st.mean(x['won'] for x in fil):.0%} ({len(fil)}), not filled won {st.mean(x['won'] for x in unf):.0%} ({len(unf)})")
    same = [x for x in got]; print(f"    on the same orders E0 {st.mean(x['e0'] for x in same):+.1%} a trade")
