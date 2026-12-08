"""VPS, read-only: for every hs5m_paper decision with a book, the two asks (side book; other side = 1 - best bid) and the market's settled result and
rules text from Gamma. Writes /tmp/hs5m_books_outcomes_v1.json for the 5-minute real-ask backtest."""
import glob, json, time
import httpx

R = [json.loads(l) for f in sorted(glob.glob("hs5m_paper/decisions_*.jsonl")) for l in open(f)]
out = []
with httpx.Client(timeout=8.0) as c:
    for r in R:
        b = r.get("book") or {}
        if not b.get("asks") or not b.get("bids"): continue
        own_ask, own_bid = b["asks"][0][0], b["bids"][0][0]
        ask_up, ask_dn = (own_ask, round(1 - own_bid, 4)) if r["side"] == "UP" else (round(1 - own_bid, 4), own_ask)
        up = rules = None
        for _ in range(3):
            try:
                m = c.get(f"https://gamma-api.polymarket.com/markets/{r['market_id']}").json()
                op = json.loads(m.get("outcomePrices") or "[]"); oc = json.loads(m.get("outcomes") or "[]")
                if len(op) == 2 and op[0] in ("0", "1") and oc == ["Up", "Down"]: up = int(op[0] == "1")
                rules = "twap" if "60-second time-weighted" in (m.get("description") or "") else "single"
                break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        out.append(dict(t0=r["t0"], market_id=r["market_id"], ask_up=ask_up, ask_dn=ask_dn, up=up, rules=rules))
json.dump(out, open("/tmp/hs5m_books_outcomes_v1.json", "w"))
print(len(out), "rows;", sum(x["up"] is not None for x in out), "with result;", {k: sum(x["rules"] == k for x in out) for k in ("twap", "single", None)})
