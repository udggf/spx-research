"""After a v1.15 dry-run decision: recompute M3 v2 for that window from the public 1-second klines, independently of the pilot's stream, back-fill
and live input code: the klines are written as 1-second day files and run through crypto_m3_v2_v1.build() itself (the development builder), the
other coin's inputs joined as in its span(); then compared with the recorded m3v2_feats and p5. VPS, in the dry-run folder:
  python test_m3v2_live_vs_klines_v1.py <decisions dir> <model dir> <crypto_m3_v2_v1.py>"""
import datetime as dt, glob, hashlib, json, sys, tempfile, time
from pathlib import Path
import httpx
import numpy as np
import pandas as pd
import xgboost as xgb

out, md, dev = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
D = {}; exec(open(dev).read().split("\ndef months")[0].replace("from sklearn.metrics import log_loss, roc_auc_score\n", ""), D)   # noqa: S102  build() only
fp = md / "m3_v2_v1.json"; assert hashlib.sha256(open(fp, "rb").read()).hexdigest().startswith("fd63ddbb0b311569")
m = xgb.XGBClassifier(); m.load_model(str(fp)); F2 = D["F2"]; XB = D["XB"]
rows = [json.loads(l) for f in sorted(glob.glob(f"{out}/decisions_*.jsonl")) for l in open(f)]
t0 = max(r["t0"] for r in rows); rows = [r for r in rows if r["t0"] == t0]
tmp = Path(tempfile.mkdtemp()); D["B1S"] = str(tmp); W = {}
with httpx.Client(timeout=10.0) as c:
    for coin in ("BTC", "ETH", "SOL", "XRP"):
        ks = []; t = t0 - 250 * 60
        while t < t0 - 5:
            js = c.get("https://data-api.binance.vision/api/v3/klines", params={"symbol": coin + "USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000}).json()
            if not js: break
            ks += [k for k in js if int(k[0]) // 1000 < t0 - 5]; t = int(js[-1][0]) // 1000 + 1; time.sleep(0.05)
        d = pd.DataFrame(dict(ts=[int(k[0]) // 1000 for k in ks], high=[float(k[2]) for k in ks], low=[float(k[3]) for k in ks], volume=[float(k[5]) for k in ks]))
        (tmp / coin).mkdir()
        for day, g in d.groupby(pd.to_datetime(d.ts, unit="s").dt.date): g.reset_index(drop=True).to_parquet(tmp / coin / f"{day.isoformat()}.parquet")
        day = dt.datetime.fromtimestamp(t0, dt.timezone.utc).date(); W[coin] = D["build"](coin, day, day).set_index("t0")
worst = 0.0; n = 0
for r in rows:
    w = W[r["coin"]].loc[t0].copy(); o = W["ETH" if r["coin"] == "BTC" else "BTC"].loc[t0]
    for nm in XB: w[nm] = o[nm[3:]]
    if "p5" not in r: print(r["coin"], "no M3 v2 entry:", r.get("m3v2_skip", r.get("skip"))); continue
    if not np.isfinite(w[F2].astype(float)).all(): print(r["coin"], "recomputed inputs missing"); continue
    p = float(m.predict_proba(pd.DataFrame([w[F2].astype(float)]))[:, 1][0])
    dd = max(abs(float(w[k]) - r["m3v2_feats"][k]) for k in F2); worst = max(worst, dd, abs(p - r["p5"])); n += 1
    print(f"{r['coin']}: M3 v2 recorded {r['side5']} {r['p5_side']:.4f}; recomputed {'Up' if p >= .5 else 'Down'} {max(p, 1 - p):.4f}; largest input difference {dd:.2e}; "
          f"M3 v1 recorded {r.get('side4')} {r.get('p4_side')}")
print(f"window {t0}; coins compared {n}; largest difference {worst:.2e} -> {'MATCH' if n == 4 and worst < 1e-6 else 'CHECK'}")
