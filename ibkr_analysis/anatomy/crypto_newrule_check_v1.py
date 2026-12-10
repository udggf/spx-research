"""PREREG_2026-12-07_crypto-pilot-new-rule-check_v1.md: the head-start signal (|H| >= 3 bp, side = sign H) against Polymarket's settled outcome,
new-rule windows (t0 >= 4 Dec 2026 16:45 UTC) and, for context, old-rule windows from 24 Nov. Read-only: pilot decision files and public market data.
Run on the VPS:  nice -n 10 ~/crypto_lab/venv/bin/python crypto_newrule_check_v1.py  (writes ~/newrule_check_v1/)"""
import glob, json, math, os, time
from datetime import datetime, timezone
import httpx

HOME = os.path.expanduser("~"); OUT = os.path.join(HOME, "newrule_check_v1"); os.makedirs(OUT, exist_ok=True)
DEC = os.path.join(HOME, "crypto_lab", "data", "headstart_paper")
GAMMA = "https://gamma-api.polymarket.com/markets"
NEW_T0 = int(datetime(2026, 12, 4, 16, 45, tzinfo=timezone.utc).timestamp()); OLD_T0 = int(datetime(2026, 11, 24, tzinfo=timezone.utc).timestamp())
MIN_BP, PX = 3.0, 0.56; COST = PX + 0.07 * PX * (1 - PX); BE = COST; WIN_RET = 1 / COST - 1


def records():
    R = {}
    for f in sorted(glob.glob(os.path.join(DEC, "decisions_2026*.jsonl"))):
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            k = (int(r["t0"]), r["coin"])
            if k not in R and r["t0"] >= OLD_T0: R[k] = r                          # the first record per window
    return R


def outcome(cl, mid, cache):
    if mid in cache: return cache[mid]
    m = None
    for q in ({"id": mid, "closed": "true"}, {"id": mid}):
        js = cl.get(GAMMA, params=q, timeout=20).json()
        if js: m = js[0]; break
    res = dict(up=None, wording=None, closed=None)
    if m:
        d = " ".join((m.get("description") or "").split())
        res["wording"] = "new" if "60-second TWAP at the beginning" in d else "old" if "greater than or equal to the price at the beginning" in d else "other"
        res["closed"] = bool(m.get("closed"))
        try:
            oc, px = json.loads(m.get("outcomes") or "[]"), [float(x) for x in json.loads(m.get("outcomePrices") or "[]")]
            if oc == ["Up", "Down"] and res["closed"] and sorted(px) == [0.0, 1.0]: res["up"] = int(px[0] == 1.0)
        except (ValueError, TypeError): pass
    cache[mid] = res; time.sleep(0.12); return res


def binom_p_ge(k, n, p):                                                          # one-sided P(X >= k)
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def line(rows):
    n = len(rows); w = sum(r["win"] for r in rows)
    if not n: return dict(n=0)
    wr = w / n; ev = wr * WIN_RET - (1 - wr)
    return dict(n=n, wins=w, win_rate=round(wr, 4), ev_per_dollar=round(ev, 4), p_vs_breakeven=round(binom_p_ge(w, n, BE), 4))


def main():
    R = records(); cf = os.path.join(OUT, "outcomes.json"); cache = json.load(open(cf)) if os.path.exists(cf) else {}
    rows, drop = [], dict(no_h=0, few_bars=0, small_h=0, unsettled=0)
    with httpx.Client() as cl:
        for (t0, coin), r in sorted(R.items()):
            h = r.get("h_bp")
            if h is None: drop["no_h"] += 1; continue
            if (r.get("n_bars") or 0) < 50: drop["few_bars"] += 1; continue
            if abs(h) < MIN_BP: drop["small_h"] += 1; continue
            if t0 + 900 > time.time() - 600 or not r.get("market_id"): drop["unsettled"] += 1; continue
            o = outcome(cl, str(r["market_id"]), cache)
            if o["up"] is None: drop["unsettled"] += 1; continue
            up = h > 0; rows.append(dict(t0=t0, coin=coin, h=h, side="UP" if up else "DOWN", win=int(o["up"] == int(up)), wording=o["wording"], new=t0 >= NEW_T0))
    json.dump(cache, open(cf, "w"))
    allh = {(t0, c): r.get("h_bp") for (t0, c), r in R.items()}
    def confirmed(r):                                                            # the pilot's filter: BTC only when ETH's H agrees by >= 3 bp
        if r["coin"] != "BTC": return True
        e = allh.get((r["t0"], "ETH")); return e is not None and e * (1 if r["h"] > 0 else -1) >= MIN_BP
    res = dict(prereg="PREREG_2026-12-07_crypto-pilot-new-rule-check_v1.md", breakeven=round(BE, 4), win_return=round(WIN_RET, 4), drops=drop,
               wording_check={f"{p}:{w}": sum(1 for r in rows if (r["new"] == (p == "new_period")) and r["wording"] == w) for p in ("new_period", "old_period") for w in ("new", "old", "other")})
    for per, nw in (("NEW rule (4 Dec 16:45 UTC on)", True), ("old rule (24 Nov - 4 Dec 16:30 UTC), context", False)):
        P = [r for r in rows if r["new"] == nw]
        res[per] = {"PRIMARY BTC+ETH": line([r for r in P if r["coin"] in ("BTC", "ETH")]),
                    "BTC+ETH with ETH confirmation": line([r for r in P if r["coin"] in ("BTC", "ETH") and confirmed(r)]),
                    "BTC": line([r for r in P if r["coin"] == "BTC"]), "ETH": line([r for r in P if r["coin"] == "ETH"]),
                    "SOL": line([r for r in P if r["coin"] == "SOL"]), "XRP": line([r for r in P if r["coin"] == "XRP"]),
                    "by UTC day (BTC+ETH)": {d: line([r for r in P if r["coin"] in ("BTC", "ETH") and datetime.fromtimestamp(r["t0"], timezone.utc).strftime("%m-%d") == d])
                                             for d in sorted({datetime.fromtimestamp(r["t0"], timezone.utc).strftime("%m-%d") for r in P})}}
    p = res["NEW rule (4 Dec 16:45 UTC on)"]["PRIMARY BTC+ETH"]
    res["READING"] = "no sample" if not p["n"] else "PASS" if p["win_rate"] > BE and p["p_vs_breakeven"] < 0.10 else "FAIL" if p["win_rate"] <= BE else "UNCLEAR"
    json.dump(res, open(os.path.join(OUT, "result_v1.json"), "w"), indent=1)
    with open(os.path.join(OUT, "rows_v1.csv"), "w") as fh:
        fh.write("t0,coin,h,side,win,wording,new\n"); [fh.write(f"{r['t0']},{r['coin']},{r['h']},{r['side']},{r['win']},{r['wording']},{int(r['new'])}\n") for r in rows]
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
