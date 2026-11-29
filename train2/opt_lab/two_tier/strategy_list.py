"""Fixed strategy list on 2022-2023 only (PREREG_2026-11-18_strategy-list.md). One contract. Read-only on inputs."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
YEARS = (2022, 2023) if "--final-2024" not in sys.argv else (2024,)
assert YEARS == (2022, 2023), "2024 is reserved; it needs its own frozen run"
FEE = 0.65

s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York")
s = s[(s.et >= "2021-11-01") & (s.et < "2024-01-01")]
assert s.et.max() < pd.Timestamp("2024-01-01", tz="America/New_York")
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
stock = {d: g.set_index("m")[["open", "high", "low", "close"]] for d, g in s.groupby("d")}
all_days = sorted(stock)
opt = {}
for y in YEARS:
    z = pd.read_parquet(HERE / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close"])
    assert z.d.max() <= "2023-12-31"
    z["m"] = z.hm.str[:2].astype(int) * 60 + z.hm.str[3:].astype(int)
    for d, g in z.groupby("d"):
        opt[d] = dict(zip(zip(g.m, g.strike, g.right), g.close))
days = [d for d in sorted(opt) if len(stock[d]) >= 380]
print("option days", len(opt), "after dropping half days", len(days))


def M(h, m):
    return h * 60 + m


def px(d, T, k, rt, back=2):
    """Trade close of the bar ENDING at minute T (label T-1), else up to `back`-1 bars earlier."""
    o = opt[d]
    for j in range(1, back + 1):
        v = o.get((T - j, float(k), rt))
        if v is not None:
            return v
    return None


def last_after(d, T_in, T_out, k, rt):
    o = opt[d]
    for t in range(T_out - 1, T_in - 1, -1):
        v = o.get((t, float(k), rt))
        if v is not None:
            return v
    return None


def spot(d, T):
    b = stock[d]
    return float(b.close.get(T - 1, np.nan))


def buy(d, T, rt, hold=None, T_out=None, k=None):
    sp = spot(d, T)
    if sp != sp:
        return None
    k = round(sp) if k is None else k
    T_out = T + hold if T_out is None else T_out
    a, b = px(d, T, k, rt, 1), px(d, T_out, k, rt, 2)
    if a is None or a + 0.01 < 0.25:
        return dict(d=d, status="skip")
    if b is None:
        return dict(d=d, status="unpriced")
    cost = (a + 0.01) * 100 + FEE
    return dict(d=d, status="ok", pnl=(max(0, b - 0.01) * 100 - FEE) - cost, cost=cost, side=rt, T=T)


def credit(d, T, T_out, rt, sp):
    ks = round(sp * (0.995 if rt == "P" else 1.005)); kl = ks - 1 if rt == "P" else ks + 1
    a_s, a_l = px(d, T, ks, rt, 3), px(d, T, kl, rt, 3)
    if a_s is None or a_l is None:
        return dict(d=d, status="skip")
    cr = (a_s - 0.01) - (a_l + 0.01)
    if cr < 0.05:
        return dict(d=d, status="skip")
    stale = 0; out = []
    for k in (ks, kl):
        v = px(d, T_out, k, rt, 10)
        if v is None:
            v = last_after(d, T, T_out, k, rt); stale = 1
        if v is None:
            return dict(d=d, status="unpriced")
        out.append(v)
    debit = (out[0] + 0.01) - max(0, out[1] - 0.01)
    return dict(d=d, status="ok", pnl=(cr - debit) * 100 - 4 * FEE, cost=(1 - cr) * 100 + 2 * FEE, side=rt, T=T, stale=stale)


res = {k: [] for k in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8")}
rng_hist = []
for d in days:
    b = stock[d]; i = all_days.index(d); prev = stock[all_days[i - 1]]
    prev_close = float(prev.close.iloc[-1]); op = float(b.open.get(M(9, 30), np.nan))
    if op != op:
        continue
    # S1 / S2 opening-range breakouts
    for key, r_end, e_end in (("S1", M(10, 0), M(13, 0)), ("S2", M(10, 30), M(13, 30))):
        rg = b[(b.index >= M(9, 30)) & (b.index < r_end)]; hi, lo = rg.high.max(), rg.low.min()
        for t in range(r_end, e_end):                   # bar labelled t ends at t+1
            c = b.close.get(t)
            if c is None:
                continue
            if c > hi or c < lo:
                res[key].append(buy(d, t + 1, "C" if c > hi else "P", hold=60)); break
    # S3 last half hour
    s10 = spot(d, M(10, 0))
    if s10 == s10 and s10 != prev_close:
        res["S3"].append(buy(d, M(15, 30), "C" if s10 > prev_close else "P", T_out=M(15, 55)))
    # S4 afternoon trend
    r14 = spot(d, M(14, 0)) / op - 1
    if abs(r14) >= 0.005:
        res["S4"].append(buy(d, M(14, 0), "C" if r14 > 0 else "P", hold=90))
    # S5 fade a big morning
    s1030 = spot(d, M(10, 30)); r1030 = s1030 / op - 1
    if abs(r1030) >= 0.006:
        res["S5"].append(buy(d, M(10, 30), "P" if r1030 > 0 else "C", hold=60))
    # S6 quiet-morning straddle
    rg = b[(b.index >= M(9, 30)) & (b.index < M(10, 30))]; mr = (rg.high.max() - rg.low.min()) / op
    if len(rng_hist) >= 20 and mr <= sorted(rng_hist[-20:])[4]:
        c_, p_ = buy(d, M(10, 30), "C", hold=120), buy(d, M(10, 30), "P", hold=120)
        if c_ and p_ and c_["status"] == "ok" and p_["status"] == "ok":
            res["S6"].append(dict(d=d, status="ok", pnl=c_["pnl"] + p_["pnl"], cost=c_["cost"] + p_["cost"], side="S", T=M(10, 30)))
        else:
            res["S6"].append(dict(d=d, status="unpriced"))
    rng_hist.append(mr)
    # S7 trend credit spread, S8 blind iron condor
    if s1030 == s1030:
        if s1030 > op and s1030 > prev_close:
            res["S7"].append(credit(d, M(10, 30), M(15, 45), "P", s1030))
        elif s1030 < op and s1030 < prev_close:
            res["S7"].append(credit(d, M(10, 30), M(15, 45), "C", s1030))
        a, c = credit(d, M(10, 30), M(15, 45), "P", s1030), credit(d, M(10, 30), M(15, 45), "C", s1030)
        if a["status"] == "ok" and c["status"] == "ok":
            res["S8"].append(dict(d=d, status="ok", pnl=a["pnl"] + c["pnl"], cost=max(a["cost"], c["cost"]), side="IC", T=M(10, 30), stale=max(a["stale"], c["stale"])))
        else:
            res["S8"].append(dict(d=d, status="skip" if "skip" in (a["status"], c["status"]) else "unpriced"))

NAMES = dict(S1="Opening-range breakout 30", S2="Opening-range breakout 60", S3="Last-half-hour momentum", S4="Afternoon trend",
             S5="Fade a big morning", S6="Quiet-morning straddle", S7="Trend credit spread", S8="Blind iron condor")
rows = []
for k, lst in res.items():
    df = pd.DataFrame([r for r in lst if r]); ok = df[df.status == "ok"].sort_values("d") if len(df) else df
    if len(ok) < 5:
        print(k, NAMES[k], "too few trades", len(ok)); continue
    ok.to_csv(HERE / f"strategy_{k}_trades.csv", index=False)
    x = ok.pnl.to_numpy(); n = len(x); eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    t = x.mean() / (x.std(ddof=1) / math.sqrt(n)); wo2 = float(np.sort(x)[:-2].mean())
    y22, y23 = ok[ok.d < "2023"].pnl, ok[ok.d >= "2023"].pnl
    cand = n >= 60 and x.mean() > 0 and t >= 2.0 and y22.mean() > 0 and y23.mean() > 0 and wo2 > 0 and dd < 500
    rows.append(dict(id=k, strategy=NAMES[k], trades=n, win=f"{(x > 0).mean() * 100:.0f}%", mean=round(x.mean(), 1), median=round(float(np.median(x)), 1),
                     t=round(t, 2), total=round(x.sum()), wo_best2=round(wo2, 1), worst=round(x.min()), max_dd=round(dd), y2022=f"{y22.mean():+.1f} ({len(y22)})",
                     y2023=f"{y23.mean():+.1f} ({len(y23)})", cost=round(ok.cost.mean()), ret_on_cost=f"{(ok.pnl / ok.cost).mean() * 100:+.1f}%",
                     unpriced=int((df.status == "unpriced").sum()), skipped=int((df.status == "skip").sum()), stale=int(ok.get("stale", pd.Series(dtype=float)).fillna(0).sum()),
                     calls_puts=f"{int((ok.side == 'C').sum())}/{int((ok.side == 'P').sum())}", CANDIDATE="YES" if cand else "no"))
out = pd.DataFrame(rows); out.to_csv(HERE / "strategy_list_results.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(out.to_string(index=False))
c = out[out.CANDIDATE == "YES"]
print("\nCANDIDATES:", "none" if c.empty else c.sort_values("t", ascending=False)[["id", "strategy", "t"]].to_dict("records"))
