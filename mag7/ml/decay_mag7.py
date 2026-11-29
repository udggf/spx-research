"""Descriptive (not a strategy test): value lost by at-the-money Mag 7 options with 1-5 business days to expiry, bought
at 10:00 ET, ORDINARY periods only (no earnings release or other 8-K 2.02 event inside the hold; those holds are never
computed, to keep the earnings tests clean). TRAIN period only: 2022-01-03 .. 2023-06-30 (validation Jul-Dec 2023 and
the locked 2024+ untouched).

Prices: last trade 09:55-09:59 for entry; exits priced from the last trade 09:30-09:59 (else first trade 10:00-10:29,
else intrinsic) on the exit day, or intrinsic at the expiry close. Strikes use REAL share prices: the stock bars are
split-adjusted (incl. later splits), so before each split real = adjusted x factor (AMZN x20 before 2022-06-06, GOOGL x20
before 2022-07-18, TSLA x3 before 2022-08-25, NVDA x10 before 2024-06-10). Holds spanning a split date are excluded (strikes change). Costs: buy +slip, sell -slip, $0.65 a contract each way; slip $0.01 and $0.03 shown.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HG = Path("D:/0dte/market_data/hf_gemini"); OUT = Path(__file__).parent
SYMS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]
SPLIT = {"AMZN": ("2022-06-06", 20.0), "GOOGL": ("2022-07-18", 20.0), "TSLA": ("2022-08-25", 3.0), "NVDA": ("2024-06-10", 10.0)}
END = "2023-07-01"; FEE = 0.65
ev = pd.read_csv("D:/0dte/mag7/data/earnings_8k.csv")
ev["d"] = ev.accepted_et.str[:10]


def proceeds(v, slip):
    return (v - slip) * 100 - FEE if v >= 0.05 else 0.0


lines = ["Mag 7, ATM options bought 10:00 ET, ORDINARY periods only (holds containing an earnings release or other 8-K 2.02",
         "event excluded), train 2022-01 .. 2023-06. Straddle = call + put. net1/net3 = $0.01 / $0.03 slippage a contract + $0.65 fees.",
         "loss/leg bp = buyer's net loss (slip $0.01) per leg in bp of the share price.", ""]
summary = []
ALL = []
for sym in SYMS:
    s = pd.read_parquet(HG / f"{sym.lower()}_stock_1m_pre20251103.parquet", columns=["ts", "close"])
    s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[s.et < "2024-01-01"]
    s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)].copy(); s["d"] = s.et.dt.strftime("%Y-%m-%d")
    if sym in SPLIT:
        sd, f = SPLIT[sym]; s.loc[s.d < sd, "close"] *= f
    nb = s.groupby("d").size(); days = sorted(nb.index); full = set(nb[nb >= 380].index); pos = {d: i for i, d in enumerate(days)}
    SP = s[s.m == 599].set_index("d").close.to_dict(); CL = s.sort_values("m").groupby("d").close.last().to_dict()
    o = pd.concat([pd.read_parquet(HG / f"{sym.lower()}_dte0to7_{y}.parquet", columns=["d", "hm", "expiry", "right", "strike", "close"]) for y in (2022, 2023)])
    o = o[(o.d < END) & (o.hm >= "09:30") & (o.hm <= "10:29")].copy(); o["expiry"] = o.expiry.astype(str).str[:10]
    o = o.sort_values("hm")
    LE = o[(o.hm >= "09:55") & (o.hm <= "09:59")].groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()
    LX = o[o.hm <= "09:59"].groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()
    LX2 = o[o.hm >= "10:00"].groupby(["d", "expiry", "strike", "right"]).close.first().to_dict()
    eday = set(ev[(ev.symbol == sym) & (ev.kind == "earnings")].d); oday = set(ev[(ev.symbol == sym) & (ev.kind == "other_202")].d)

    def eventful(d0, d1):  # earnings after the close on any day in [d0, d1) or a pre-market event on any day in (d0, d1]
        i0, i1 = pos[d0], pos[d1]
        return any(days[k] in eday for k in range(i0, i1)) or any(days[k] in oday for k in range(i0 + 1, i1 + 1))

    # sanity: median traded strike / real price, per day, then median over days (should be ~1.0)
    chk = o.groupby("d").strike.median()
    ratio = float(np.median([chk[d] / SP[d] for d in chk.index if d in SP]))
    split_d = SPLIT[sym][0] if sym in SPLIT else None
    exps = o[["d", "expiry"]].drop_duplicates()
    rows = []
    fill = {"trade": 0, "late": 0, "intr": 0}
    for d, e in exps.itertuples(index=False):
        if d not in full or d not in SP or e not in pos or d not in pos or e > days[-1]:
            continue
        bd = pos[e] - pos[d]
        if not 1 <= bd <= 5 or (split_d and d < split_d <= e):
            continue
        S = SP[d]; ks = sorted({k for (dd, ee, k, r) in LE if dd == d and ee == e}) if False else None
        cand = o[(o.d == d) & (o.expiry == e)].strike.unique()
        if not len(cand):
            continue
        K = float(cand[np.argmin(np.abs(cand - S))])
        c, p = LE.get((d, e, K, "C")), LE.get((d, e, K, "P"))
        if not (c and p):
            continue
        exits = {}
        d2 = days[pos[d] + 1]
        if not eventful(d, d2) and d2 in SP:
            S2 = SP[d2]; xs = []
            for r in ("C", "P"):
                iv = max(S2 - K, 0) if r == "C" else max(K - S2, 0)
                v = LX.get((d2, e, K, r)); k_ = "trade"
                if v is None:
                    v = LX2.get((d2, e, K, r)); k_ = "late"
                if v is None:
                    v = iv; k_ = "intr"
                fill[k_] += 1; xs.append(max(v, iv))
            exits["day +1 10:00"] = tuple(xs)
        if not eventful(d, e) and e in CL:
            exits["expiry close"] = (max(CL[e] - K, 0), max(K - CL[e], 0))
        for lab, (xc, xp) in exits.items():
            r = dict(d=d, bd=bd, S=S, K=K, c=c, p=p, exit=lab, g_str=(xc + xp) / (c + p) - 1, leg_usd=(c + p) / 2 * 100)
            for sl in (0.01, 0.03):
                cost = (c + sl) * 100 + FEE + (p + sl) * 100 + FEE
                r[f"n{int(sl * 100)}_str"] = (proceeds(xc, sl) + proceeds(xp, sl)) / cost - 1
                r[f"n{int(sl * 100)}_c"] = proceeds(xc, sl) / ((c + sl) * 100 + FEE) - 1
                r[f"n{int(sl * 100)}_p"] = proceeds(xp, sl) / ((p + sl) * 100 + FEE) - 1
                # seller of the straddle: receives c+p less slip and fees, buys back at exit plus slip and fees (or lets it expire)
                buyback = sum(((x + sl) * 100 + FEE) if (x >= 0.05 and lab != "expiry close") else x * 100 for x in (xc, xp))
                r[f"s{int(sl * 100)}_str"] = ((c - sl) * 100 - FEE + (p - sl) * 100 - FEE - buyback) / ((c + p) * 100)
            rows.append(r)
    R = pd.DataFrame(rows)
    lines.append(f"== {sym}: strike / real price check {ratio:.3f}; day+1 exit legs: trade {fill['trade']}, late {fill['late']}, intrinsic {fill['intr']}")
    lines.append(f"   {'days':>4} {'exit':<13} {'n':>4} {'1 leg $':>7} {'str gross':>9} {'buyer n1':>8} {'buyer n3':>8} {'call n1':>8} {'put n1':>7} {'seller n1':>9} {'seller n3':>9} {'loss/leg bp':>11}")
    for bd in range(1, 6):
        for lab in ("day +1 10:00", "expiry close"):
            x = R[(R.bd == bd) & (R.exit == lab)]
            if len(x) < 15:
                continue
            lb = -(x.n1_str.mean()) * ((x.c + x.p) / x.S).mean() * 1e4 / 2
            lines.append(f"   {bd:>4} {lab:<13} {len(x):>4} {x.leg_usd.median():>7.0f} {x.g_str.mean():>+9.1%} {x.n1_str.mean():>+8.1%} {x.n3_str.mean():>+8.1%} "
                         f"{x.n1_c.mean():>+8.1%} {x.n1_p.mean():>+7.1%} {x.s1_str.mean():>+9.1%} {x.s3_str.mean():>+9.1%} {lb:>11.1f}")
            summary.append(dict(sym=sym, bd=bd, exit=lab, n=len(x), gross=x.g_str.mean(), buyer=x.n1_str.mean(), seller=x.s1_str.mean()))
    lines.append("")
    R["sym"] = sym; ALL.append(R)
S_ = pd.DataFrame(summary)
lines.append("All 7 stocks pooled (mean of per-trade results):")
for lab in ("day +1 10:00", "expiry close"):
    x = S_[S_.exit == lab]
    lines.append(f"   {lab}: straddle gross {np.average(x.gross, weights=x.n):+.1%}, buyer net {np.average(x.buyer, weights=x.n):+.1%}, seller net {np.average(x.seller, weights=x.n):+.1%} (n {x.n.sum()})")
A = pd.concat(ALL); A["half"] = np.where(A.d < "2023-01-01", "2022", "2023H1")
lines.append("Pooled by period (mean per trade; buyer net / seller net at $0.01 slip):")
for (h, lab), x in A.groupby(["half", "exit"]):
    lines.append(f"   {h} {lab:<13} n {len(x):>5}: straddle gross {x.g_str.mean():+.1%}, buyer {x.n1_str.mean():+.1%}, seller {x.s1_str.mean():+.1%}, median buyer {x.n1_str.median():+.1%}")
print("\n".join(lines)); (OUT / "decay_mag7.log").write_text("\n".join(lines) + "\n")
