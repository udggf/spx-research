"""PREREG_2026-12-07_crypto-newrule-exit-rules_v1.md, step 2 (VPS, read-only public data): minute price history of the bought token of each trade.
  python3 crypto_exit_fetch_v1.py exit_trades_v1.json exit_paths_v1.json"""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor


def get(u):
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python"}), timeout=12).read())
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:80]; time.sleep(1 + 2 * k)
    return {"error": err}


def one(r):
    m = get(f"https://gamma-api.polymarket.com/markets/{r['market_id']}")
    if "clobTokenIds" not in m: return dict(r, path=None, err=str(m)[:80])
    tok = json.loads(m["clobTokenIds"])[0 if r["side"] == "Up" else 1]; t0 = r["t0"]
    h = get(f"https://clob.polymarket.com/prices-history?market={tok}&startTs={t0 - 60}&endTs={t0 + 960}&fidelity=1")
    if "history" not in h: return dict(r, path=None, err=str(h)[:80])
    return dict(r, slug=m.get("slug"), path=[[x["t"] - t0, x["p"]] for x in h["history"]])


T = json.load(open(sys.argv[1]))
with ThreadPoolExecutor(6) as ex: out = list(ex.map(one, T))
json.dump(out, open(sys.argv[2], "w")); print(len(out), "trades; no path:", sum(o["path"] is None for o in out), "; slug mismatch:", sum(o.get("slug") != f"{o['coin'].lower()}-updown-15m-{o['t0']}" for o in out if o["path"] is not None))
