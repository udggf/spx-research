"""Add 4-hour and daily candles to the published desk moments (owner 27 Nov 2026: "Ideally, I would have four hours as well, and daily").
Same moments, same ids; only two arrays are added to each moment: h4 = the 60 trading days before the decision day in 4-hour bars
(09:30-13:30, 13:30-16:00 New York) and dy = the 200 trading days before in daily bars (regular hours only). Today's 4-hour and daily
candles are built in the page from today's 1-minute bars up to the decision (the forming candle, as a live chart shows it).
Day offsets use the same full-day calendar as the original builder, so d = -1 is the same day as in the stored 1-minute bars.
  Replay Desk (laptop):  py -3.14 -I -X utf8 replay_desk_htf_v1.py desk
  Live Replay (train2):  python -I replay_desk_htf_v1.py live <dir with L*.json and live_key_LOCAL_ONLY.json>"""
import glob, json, os, sys
import numpy as np, pandas as pd

MODE = sys.argv[1]
if MODE == "desk":
    SRC = r"D:\0dte\ibkr_analysis\anatomy\replay_desk_src"; FILES = sorted(glob.glob(os.path.join(SRC, "c*.json")))
    KEY = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json")); CTX = "m1"
    h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m.parquet"); t0 = h.ts.dt.tz_convert("America/New_York")   # start-stamped
    X = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, o=h.open, h=h.high, l=h.low, c=h.close, v=h.volume))
    X = X[X.date <= "2025-12-31"]
else:
    SRC = sys.argv[2]; FILES = sorted(glob.glob(os.path.join(SRC, "L*.json")))
    KEY = json.load(open(os.path.join(SRC, "live_key_LOCAL_ONLY.json"))); CTX = "ctx"
    M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.expanduser("~/mm/in/moomoo/1m/SPY/*.parquet")))])
    t0 = pd.to_datetime(M.time_key) - pd.Timedelta(minutes=1)                                                          # moomoo time_key = bar end
    X = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, o=M.open.values, h=M.high.values, l=M.low.values, c=M.close.values, v=M.volume.values))
X = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].reset_index(drop=True); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}


def agg(w):
    g = X.assign(b=(X.m - 570) // w).groupby(["date", "b"])
    B = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum())).reset_index(); B["m"] = 570 + w * B.b; return B


B4, BD = agg(240), agg(390); FIRST = X.groupby("date").c.first()


def cols(df, i):
    return dict(d=[int(di[x] - i) for x in df.date], m=[int(x) for x in df.m], o=[round(float(x), 2) for x in df.o], h=[round(float(x), 2) for x in df.h],
                l=[round(float(x), 2) for x in df.l], c=[round(float(x), 2) for x in df.c], v=[int(x) for x in df.v])


checked = bad = 0
for f in FILES:
    A = json.load(open(f))
    for mo in A:
        d = KEY[mo["id"]]["date"]; i = di[d]; ctx = mo[CTX]
        j = next(k for k, x in enumerate(ctx["d"]) if x == -1)                       # first stored bar of the previous day
        checked += 1; bad += abs(ctx["c"][j] - FIRST[days[i - 1]]) > 0.011
        mo["h4"] = cols(B4[B4.date.isin(days[max(0, i - 60):i])], i); mo["dy"] = cols(BD[BD.date.isin(days[max(0, i - 200):i])], i)
    json.dump(A, open(f, "w"), separators=(",", ":"))
print(MODE, len(FILES), "files;", checked, "moments; previous-day mismatches:", bad, "; sizes KB:", {os.path.basename(f): os.path.getsize(f) // 1024 for f in FILES})
