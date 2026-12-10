"""All public prints (both sides) of the BTC / ETH 15-minute Up/Down markets for a range of window opens, for PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md.
Run on the VPS (next to crypto_inwindow_newrule_v1.py):
  nice -n 10 ~/crypto_lab/venv/bin/python crypto_newrule_prints_v1.py START_UTC END_UTC OUT.json     e.g. 2026-12-04T16:45 2026-12-07T00:00
Windows with t0 in [START, END), settled ones only; each print = (timestamp, token, taker side, price, size)."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import httpx
from crypto_inwindow_newrule_v1 import get, GAMMA, TRADES

T = lambda s: int(datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp())  # noqa: E731


def one(job):
    coin, t0 = job
    with httpx.Client() as cl:
        js = get(cl, GAMMA, {"slug": f"{coin.lower()}-updown-15m-{t0}", "closed": "true"})
        if not js: return dict(coin=coin, t0=t0, err="no settled market")
        m = js[0]; d = " ".join((m.get("description") or "").split())
        try: oc, px, tok = json.loads(m["outcomes"]), [float(x) for x in json.loads(m["outcomePrices"])], json.loads(m["clobTokenIds"])
        except (KeyError, ValueError, TypeError): return dict(coin=coin, t0=t0, err="bad market fields")
        if oc != ["Up", "Down"] or sorted(px) != [0.0, 1.0]: return dict(coin=coin, t0=t0, err="not settled")
        pr, cur = [], None
        while True:
            tr = get(cl, TRADES, {"condition": m["conditionId"], "limit": 1000, **({"cursor": cur} if cur else {})})
            if tr is None: return dict(coin=coin, t0=t0, err="trades request failed")
            pr += [(int(x["timestamp"]), x["token_id"], x.get("side"), float(x["price"]), float(x.get("size") or 0)) for x in tr.get("data", [])]
            cur = (tr.get("pagination") or {}).get("next_cursor")
            if not (tr.get("pagination") or {}).get("has_more") or not cur: break
        return dict(coin=coin, t0=t0, up=int(px[0] == 1.0), new_wording="60-second TWAP at the beginning" in d, tok_up=tok[0], tok_dn=tok[1], prints=pr)


if __name__ == "__main__":
    a, b, out = T(sys.argv[1]), T(sys.argv[2]), sys.argv[3]
    jobs = [(c, t) for t in range(a, b, 900) for c in ("BTC", "ETH")]
    with ThreadPoolExecutor(6) as ex: W = list(ex.map(one, jobs))
    json.dump(W, open(out, "w"))
    ok = [w for w in W if "err" not in w]
    print(len(W), "windows,", len(ok), "ok, errors:", {e: sum(1 for w in W if w.get("err") == e) for e in {w.get("err") for w in W} if e},
          "new wording", sum(w["new_wording"] for w in ok), "prints", sum(len(w["prints"]) for w in ok))
