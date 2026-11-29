"""Descriptive (not a strategy test): how much value at-the-money SPY options with 0-5 business days to expiry lose
while held, before and after costs. Sets the hurdle for single-option buying. 2018-2023 only (2024 locked). Read-only.

Entry: 10:00 ET each full session, last trade of bars 09:55-09:59, K = SPY price at 10:00 rounded to the dollar, every
expiry 0-5 business days out. Exits: same day 15:55 (last trade 15:50-15:54), 10:00 on each later day up to the expiry
day, and the expiry close (intrinsic). Costs: buy at last + $0.01, sell at last - $0.01 (or intrinsic - $0.01), $0.65 a
leg each side; a leg worth < $0.05 at exit is left to expire (no sale, no fee).
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent
SL, FEE = 0.01, 0.65

s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy(); s["d"] = s.et.dt.strftime("%Y-%m-%d")
nb = s.groupby("d").size(); full = set(nb[nb >= 380].index); alldays = sorted(nb.index)
SP = s[s.m == 599].set_index("d").close.to_dict(); SPpm = s[s.m == 954].set_index("d").close.to_dict()
CL = s.sort_values("m").groupby("d").close.last().to_dict()
nxt = {d: alldays[i + 1:i + 7] for i, d in enumerate(alldays)}

F = [[("m", ">=", 595), ("m", "<", 600)], [("m", ">=", 950), ("m", "<", 955)]]
cols = ["d", "m", "expiry", "bdte", "strike", "right", "close"]
parts = []
for y in range(2018, 2024):
    b = pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=cols, filters=F)
    z = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "exp", "strike", "right", "close"])
    z["m"] = z.hm.str[:2].astype(int) * 60 + z.hm.str[3:].astype(int)
    z = z[((z.m >= 595) & (z.m < 600)) | ((z.m >= 950) & (z.m < 955))].rename(columns={"exp": "expiry"})
    z["expiry"] = z.expiry.astype(str).str[:10]; z = z[z.expiry == z.d]; z["bdte"] = 0.0
    for x in (b, z[cols]):
        x = x.copy(); x["expiry"] = x.expiry.astype(str).str[:10]
        ref = x.d.map(SP)
        parts.append(x[(x.strike - ref).abs() <= 0.08 * ref])
A = pd.concat(parts, ignore_index=True); assert A.d.max() < "2024-01-01"
A["w"] = np.where(A.m < 600, "am", "pm")
Ld = A.sort_values("m").groupby(["w", "d", "expiry", "strike", "right"]).close.last().to_dict()
ent = A[A.w == "am"].groupby(["d", "expiry"]).bdte.first().reset_index()


def proceeds(x):
    return (x - SL) * 100 - FEE if x >= 0.05 else 0.0


rows = []
FILLED = [0, 0]
for d, e, bd in ent.itertuples(index=False):
    if d not in full or d not in SP:
        continue
    S = SP[d]; K = float(round(S)); c = Ld.get(("am", d, e, K, "C")); p = Ld.get(("am", d, e, K, "P"))
    if not (c and p):
        continue
    ex = {}

    def leg(w, dd, r, spot):  # last trade, floored at intrinsic; no trade -> intrinsic (conservative); counts fills
        iv = max(spot - K, 0.0) if r == "C" else max(K - spot, 0.0)
        v = Ld.get((w, dd, e, K, r)); FILLED[0] += v is None; FILLED[1] += 1
        return iv if v is None else max(v, iv)
    if d in SPpm:
        ex["same day 15:55"] = (leg("pm", d, "C", SPpm[d]), leg("pm", d, "P", SPpm[d]))
    for h, d2 in enumerate(nxt.get(d, []), start=1):
        if d2 > e:
            break
        if d2 in SP:
            ex[f"day +{h} 10:00"] = (leg("am", d2, "C", SP[d2]), leg("am", d2, "P", SP[d2]))
    if e in CL:
        ex["expiry close"] = (max(CL[e] - K, 0.0), max(K - CL[e], 0.0))
    cost_c, cost_p = (c + SL) * 100 + FEE, (p + SL) * 100 + FEE
    for lab, (xc, xp) in ex.items():
        rows.append(dict(d=d, expiry=e, bdte=int(bd), S=S, prem_bp=(c + p) / S * 1e4, exit=lab,
                         g_str=(xc + xp) / (c + p) - 1, g_c=xc / c - 1 if c > 0 else np.nan, g_p=xp / p - 1 if p > 0 else np.nan,
                         n_str=(proceeds(xc) + proceeds(xp)) / (cost_c + cost_p) - 1,
                         n_c=proceeds(xc) / cost_c - 1, n_p=proceeds(xp) / cost_p - 1,
                         usd_str=proceeds(xc) + proceeds(xp) - cost_c - cost_p))
R = pd.DataFrame(rows); R["yr"] = R.d.str[:4].astype(int)
R.to_parquet(HERE / "decay_1to5.parquet")

order = ["same day 15:55"] + [f"day +{h} 10:00" for h in range(1, 6)] + ["expiry close"]
out = ["Value kept by an at-the-money SPY option bought at 10:00, % of price (mean; median in brackets). 2018-2023.",
       "gross = last-trade prices, no costs; net = +-$0.01 and $0.65 a leg each side. str = straddle (call + put).", ""]
for bd in range(0, 6):
    sub = R[R.bdte == bd]
    if sub.empty:
        continue
    ent_n = sub.drop_duplicates(["d", "expiry"])
    out.append(f"== {bd} business days to expiry at entry: {len(ent_n)} entries, straddle price median "
               f"{ent_n.prem_bp.median():.0f} bp of SPY ({ent_n.prem_bp.median() / 2:.0f} bp a leg)")
    out.append(f"   {'exit':<16}{'n':>6}{'str gross':>17}{'str net':>10}{'call net':>10}{'put net':>10}{'str gross 22-23':>17}{'$ str net':>11}")
    for lab in order:
        x = sub[sub.exit == lab]
        if len(x) < 20:
            continue
        r = x[x.yr >= 2022]
        out.append(f"   {lab:<16}{len(x):>6}{x.g_str.mean():>+9.1%} ({x.g_str.median():+.0%}){x.n_str.mean():>+10.1%}"
                   f"{x.n_c.mean():>+10.1%}{x.n_p.mean():>+10.1%}{r.g_str.mean():>+17.1%}{x.usd_str.mean():>+11.2f}")
    out.append("")
out.insert(2, f"Mid-hold legs with no trade in the 5-minute window, valued at intrinsic: {FILLED[0]} of {FILLED[1]} ({FILLED[0] / FILLED[1]:.0%}).")
out.append("Straddle held to expiry, gross, by year (mean):")
x = R[R.exit == "expiry close"]
out.append(x.pivot_table(index="bdte", columns="yr", values="g_str", aggfunc="mean").map(lambda v: f"{v:+.1%}").to_string())
print("\n".join(out)); (HERE / "decay_1to5.log").write_text("\n".join(out) + "\n")
