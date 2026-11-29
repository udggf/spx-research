"""Apply spy_clean_wicks_v1 to the Live Replay moments' stored candles (ctx 1m, m15, m60, h4, dy): each stored candle's high / low is
recomputed from the cleaned moomoo 1-minute bars of the same day and minutes. Opens / closes / volumes and the per-second quotes are untouched.
Backup: live_replay_src_bak_wicks_20261127."""
import glob, json, os, shutil
import pandas as pd
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from spy_clean_wicks_v1 import clean  # noqa: E402
SRC = "live_replay_src"; BAK = "live_replay_src_bak_wicks_20261127"; os.makedirs(BAK, exist_ok=True)
KEY = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\live_key_LOCAL_ONLY.json"))
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
t0 = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values))
X = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"])
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = clean(X[X.date.isin(full)]); print("clamped wicks:", X.attrs["n_clamped"])
days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}
AG = {1: X.set_index(["date", "m"])[["h", "l"]]}
for w in (15, 60, 240, 390):
    g = X.assign(b=570 + w * ((X.m - 570) // w)).groupby(["date", "b"]); AG[w] = pd.DataFrame(dict(h=g.h.max(), l=g.l.min()))
changed = 0
for f in sorted(glob.glob(os.path.join(SRC, "L[0-9].json"))):
    shutil.copy(f, os.path.join(BAK, os.path.basename(f))); A = json.load(open(f))
    for mo in A:
        i = di[KEY[mo["id"]]["date"]]; t = mo["t"]
        for k, w in (("ctx", 1), ("m15", 15), ("m60", 60), ("h4", 240), ("dy", 390)):
            o = mo[k]
            for j in range(len(o["m"])):
                d = o["d"][j]; day = days[i + d]; m = o["m"][j]
                if d == 0 and w > 1: continue                      # today's longer candles are built in the page
                if d == 0 and w == 1 and m >= t: continue
                if (day, m) not in AG[w].index: continue
                nh, nl = round(float(AG[w].loc[(day, m), "h"]), 2), round(float(AG[w].loc[(day, m), "l"]), 2)
                if d == 0 or w > 1 or True:
                    if abs(nh - o["h"][j]) > 0.011 or abs(nl - o["l"][j]) > 0.011:
                        changed += 1; o["h"][j], o["l"][j] = nh, nl
    json.dump(A, open(f, "w"), separators=(",", ":"))
print("stored candles changed:", changed)
