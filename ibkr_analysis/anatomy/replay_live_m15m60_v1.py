"""Add longer 15-minute and 1-hour history to the Live Replay moments (owner 27 Nov 2026: the 1h chart showed only 3 days, so NEW0 / RSI
could not form). Same moments, same ids; two arrays are added to each moment: m15 = the 15 trading days before the decision day in 15-minute
bars, m60 = the 40 trading days before in 1-hour bars (09:30-10:30 ... 15:30-16:00), regular hours, from the moomoo SPY 1-minute bars
(unadjusted, time_key = bar END). Today's candles are still built in the page from the live data. Day offsets use the full-day calendar of
replay_desk_htf_v1.py, so d = -1 is the same day as the stored 1-minute context. Check: every stored 1-minute context day (d = -3..-1)
re-aggregated to 15 / 60 minutes must equal the new arrays on those days (closes within 1 cent).
  py -3.14 -I -X utf8 replay_live_m15m60_v1.py"""
import glob, json, os
import pandas as pd

SRC = r"D:\0dte\ibkr_analysis\anatomy\live_replay_src"; FILES = sorted(glob.glob(os.path.join(SRC, "L[0-9]*.json")))
KEY = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\live_key_LOCAL_ONLY.json"))
M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))])
t0 = pd.to_datetime(M.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, o=M.open.values, h=M.high.values, l=M.low.values,
                      c=M.close.values, v=M.volume.values))
X = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].reset_index(drop=True); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}


def agg(w):
    g = X.assign(b=(X.m - 570) // w).groupby(["date", "b"])
    B = pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last(), v=g.v.sum())).reset_index(); B["m"] = 570 + w * B.b; return B


B15, B60 = agg(15), agg(60)


def cols(df, i):
    return dict(d=[int(di[x] - i) for x in df.date], m=[int(x) for x in df.m], o=[round(float(x), 2) for x in df.o], h=[round(float(x), 2) for x in df.h],
                l=[round(float(x), 2) for x in df.l], c=[round(float(x), 2) for x in df.c], v=[int(x) for x in df.v])


def ctx_agg(ctx, w):
    out = {}
    for d, m, c in zip(ctx["d"], ctx["m"], ctx["c"]):
        if d < 0 and 570 <= m < 960: out[(d, 570 + w * ((m - 570) // w))] = c       # last close in the bucket
    return out


checked = bad = 0
for f in FILES:
    A = json.load(open(f))
    for mo in A:
        i = di[KEY[mo["id"]]["date"]]
        mo["m15"] = cols(B15[B15.date.isin(days[max(0, i - 15):i])], i); mo["m60"] = cols(B60[B60.date.isin(days[max(0, i - 40):i])], i)
        for w, k in ((15, "m15"), (60, "m60")):
            ref = ctx_agg(mo["ctx"], w); new = {(d, m): c for d, m, c in zip(mo[k]["d"], mo[k]["m"], mo[k]["c"])}
            for key, c in ref.items():
                checked += 1; bad += (key not in new) or abs(new[key] - c) > 0.011
    json.dump(A, open(f, "w"), separators=(",", ":"))
print(len(FILES), "files; context buckets checked:", checked, "mismatches:", bad,
      "; sizes KB:", {os.path.basename(f): os.path.getsize(f) // 1024 for f in FILES})
