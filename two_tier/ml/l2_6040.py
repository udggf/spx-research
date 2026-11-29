"""PREREG_2026-11-19_layer2-6040-rebalancing.md. Option trade on the combined 60/40 score. 2018-2023 (2024 locked)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent; MD = ROOT.parent / "market_data" / "hf_gemini"
sys.path.insert(0, str(HERE))
from l2common import score, week_t  # noqa: E402

SL, FEE = 0.01, 0.65


def bars(path):
    s = pd.read_parquet(path, columns=["ts", "close"])
    s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
    s = s[(s.m >= 570) & (s.m < 960)].copy(); s["d"] = s.et.dt.strftime("%Y-%m-%d")
    return s[(s.d >= "2016-01-01") & (s.d < "2024-01-01")]


S = bars(HERE / "spy_stock_to2023.parquet"); B = bars(MD / "tlt_stock_1m_pre20251103.parquet")
assert S.d.max() < "2024-01-01" and B.d.max() < "2024-01-01"
nb = S.groupby("d").size(); days = sorted(set(nb.index) & set(B.d.unique())); full = set(nb[nb >= 380].index)
SP = S.set_index(["d", "m"]).close.to_dict(); BP = B.set_index(["d", "m"]).close.to_dict()
SC = S.sort_values("m").groupby("d").close.last().to_dict(); BC = B.sort_values("m").groupby("d").close.last().to_dict()
_dv = pd.read_csv(MD / "batch3" / "spy_dividends.csv"); DIV = {k: v for k, v in zip(_dv.ex_date, _dv.amount) if k < "2024-01-01"}

# ---- signals (as l1_batch3_divfix.py)
month = pd.Series(days).str[:7]; month_end = set(pd.Series(days).groupby(month.values).last())
last5 = set(pd.Series(days).groupby(month.values).apply(lambda s: s.iloc[-5:]).explode())
deltas = np.round(np.arange(0, 2.51, 0.1), 2) / 100


def drift(w, rs, rb):
    return w * (1 + rs) / (w * (1 + rs) + (1 - w) * (1 + rb))


wC = 0.6; wT = np.full(len(deltas), 0.6); sig = {}
for i in range(1, len(days)):
    d, p = days[i], days[i - 1]
    rs_f, rb_f = (SC[d] + DIV.get(d, 0.0)) / SC[p] - 1, BC[d] / BC[p] - 1
    s5, b5 = SP.get((d, 954)), BP.get((d, 954))
    if s5 is not None and b5 is not None:
        rs_p, rb_p = (s5 + DIV.get(d, 0.0)) / SC[p] - 1, b5 / BC[p] - 1
        sig[d] = dict(cal=drift(wC, rs_p, rb_p) - 0.6, thr=float(np.mean(drift(wT, rs_p, rb_p) - 0.6)), S=s5, wk4=d in last5)
    wC = drift(wC, rs_f, rb_f); wT = drift(wT, rs_f, rb_f)
    if d in month_end:
        wC = 0.6
    wT = np.where(np.abs(wT - 0.6) >= deltas, 0.6, wT)
G = pd.DataFrame.from_dict(sig, orient="index").sort_index()
cal0 = G[(G.index < "2018-01-01")]
sdT = cal0.thr.std(); sdC = cal0[cal0.wk4].cal.std()
G["s"] = G.thr / sdT + np.where(G.wk4, G.cal / sdC, 0.0)
nxt = {days[i]: days[i + 1] for i in range(len(days) - 1)}

# ---- option prices, windows 15:50-15:54
L = {}
for y in range(2018, 2024):
    b = pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=["d", "m", "expiry", "bdte", "strike", "right", "close"],
                        filters=[("m", ">=", 950), ("m", "<", 955)])
    b["expiry"] = b.expiry.astype(str).str[:10]
    z = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "exp", "strike", "right", "close"])
    z = z[(z.hm >= "15:50") & (z.hm <= "15:54")].copy(); z["expiry"] = z.exp.astype(str).str[:10]; z = z[z.expiry == z.d]
    z["m"] = z.hm.str[:2].astype(int) * 60 + z.hm.str[3:].astype(int); z["bdte"] = 0.0
    x = pd.concat([b, z[b.columns]]); assert x.d.max() < "2024-01-01"
    L.update(x.sort_values("m").groupby(["d", "expiry", "strike", "right"]).close.last().to_dict())
    if y == 2018:
        EXP = {}
    for d, g in b.groupby("d"):
        e = g[g.bdte >= 1].sort_values("bdte")
        if len(e):
            EXP[d] = e.expiry.iloc[0]


def proceeds(xv):
    return (xv - SL) * 100 - FEE if xv >= 0.05 else 0.0


gx = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet", columns=["night", "gx_net_open"]).drop_duplicates("night").set_index("night").gx_net_open
rows = []
for d, r in G[(G.index >= "2018-01-01")].iterrows():
    if abs(r.s) < 1 or d not in full or d not in nxt or nxt[d] not in full or d not in EXP:
        continue
    d2 = nxt[d]; e = EXP[d]; K = float(round(r.S)); S2 = SP.get((d2, 954))
    if S2 is None or e < d2:
        continue
    out = {}
    for right in ("C", "P"):
        c = L.get((d, e, K, right))
        if not c:
            continue
        iv = max(S2 - K, 0.0) if right == "C" else max(K - S2, 0.0)
        xv = L.get((d2, e, K, right)); xv = iv if xv is None else max(xv, iv)
        out[right] = proceeds(xv) - ((c + SL) * 100 + FEE)
    want = "P" if r.s > 0 else "C"
    if want not in out:
        continue
    rows.append(dict(night=d, s=r.s, side=want, usd=out[want], call=out.get("C", np.nan), opp=out.get("C" if want == "P" else "P", np.nan),
                     fri=pd.Timestamp(d).weekday() == 4, short=bool(gx.get(d, np.nan) < 0) if d in gx.index else None, exp=e))
T = pd.DataFrame(rows)
T.to_parquet(HERE / "l2_6040_trades.parquet")

ok, lines = score(T, "60/40 combined |s|>=1, ATM 1-2 day option, 15:55 -> next 15:55", 3)
bc = T.dropna(subset=["call"]); m_sig, _ = week_t(bc); m_call, _ = week_t(bc.assign(usd=bc.call))
diff = bc.assign(usd=bc.usd - bc.call); m_d, t_d = week_t(diff)
ok6 = m_sig > m_call
out = [f"SD_T {sdT:.5f} SD_C {sdC:.5f} (2016-2017); trade days {len(T)} (puts {int((T.side == 'P').sum())}, calls {int((T.side == 'C').sum())}); "
       f"expiry 1 day {int((pd.to_datetime(T.exp) - pd.to_datetime(T.night)).dt.days.le(1).sum())}"] + lines
out += [f"  check 6, beats always-buy-call on the same days: signal ${m_sig:+.2f} vs call ${m_call:+.2f} (difference t {t_d:+.2f}) -> {ok6}",
        f"VERDICT: {'PASS' if ok and ok6 else 'FAIL'}", "Beside (not second chances):"]
for name, sub in [("opposite direction", T.assign(usd=T.opp).dropna(subset=["usd"])), ("puts only", T[T.side == "P"]), ("calls only", T[T.side == "C"]),
                  ("Friday entries", T[T.fri]), ("non-Friday entries", T[~T.fri]), ("short-gamma days", T[T.short == True])]:  # noqa: E712
    if len(sub) >= 10:
        m, t = week_t(sub); out.append(f"  {name}: n {len(sub)}, mean ${m:+.2f} (t {t:+.2f}), win {np.mean(sub.usd > 0):.0%}")
print("\n".join(out)); (HERE / "l2_6040.log").write_text("\n".join(out) + "\n")
