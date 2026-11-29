"""One-week options data set (1-5 trading days left), intraday entry, MULTI-DAY holds (owner, 18 Nov 2026).
Entry every 15 minutes 10:00-15:00 at the at-the-money strike and $2 in the money. Exits: today's close, next morning 10:00,
next day's close, two days' close, or expiry. Trade bars (bar START stamps): decision at T uses bars labelled before T.
Fills: last trade within 5 minutes + 2 cents in, - 2 cents out (to be checked against real quotes), $1.04 commission per trade.
2018-2023 only. 2024 is LOCKED: any exit that would fall in 2024 is left empty.  Usage: build_w.py <year>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent
year = int(sys.argv[1]); assert 2018 <= year <= 2023
FEE, SLIP = 1.04, 0.02
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "open", "high", "low", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= f"{year}-01-01") & (s.et < min(f"{year + 1}-01-20", "2024-01-01"))]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
stock = {d: g.set_index("m") for d, g in s.groupby("d")}; tdays = sorted(stock); di = {d: i for i, d in enumerate(tdays)}


def load(y):
    out = {}
    if y > 2023:
        return out
    a = pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=["d", "m", "expiry", "strike", "right", "close", "volume"])
    b = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "volume"])
    b["m"] = b.hm.str[:2].astype(int) * 60 + b.hm.str[3:].astype(int); b["expiry"] = b.d
    z = pd.concat([a, b[["d", "m", "expiry", "strike", "right", "close", "volume"]]], ignore_index=True)
    assert z.d.max() < "2024-01-01"
    for d, g in z.groupby("d"):
        out[d] = g
    return out


frames = load(year); frames.update({d: g for d, g in load(year + 1).items() if d <= tdays[-1]})
cache = {}


def book(d):
    if d not in cache:
        if len(cache) > 6:
            cache.pop(next(iter(cache)))
        g = frames.get(d)
        cache[d] = {} if g is None else dict(zip(zip(g.expiry, g.strike, g.right, g.m), zip(g.close, g.volume)))
    return cache[d]


def px(d, e, k, rt, m_end, back):
    bk = book(d)
    for j in range(1, back + 1):
        v = bk.get((e, float(k), rt, m_end - j))
        if v is not None:
            return v[0]
    return None


rows = []
for d in [x for x in tdays if x.startswith(str(year))]:
    b = stock[d]; g = frames.get(d)
    if g is None or len(b) < 380:
        continue
    i = di[d]; exps = sorted(e for e in g.expiry.unique() if e > d and e in di and 1 <= di[e] - i <= 5)
    cl = b.close.to_dict(); bk = book(d)
    for T in range(600, 901, 15):
        if (T - 1) not in cl:
            continue
        sp = cl[T - 1]; K0 = float(round(sp))
        for e in exps:
            bd = di[e] - i; c0, p0 = px(d, e, K0, "C", T, 5), px(d, e, K0, "P", T, 5)
            strad = (c0 + p0) / sp * 100 if c0 and p0 else np.nan
            tau = (bd + (960 - T) / 390) / 252
            vc = sum(bk.get((e, K0 + dk, "C", T - j), (0, 0))[1] for j in range(1, 31) for dk in (-2, -1, 0, 1, 2)); vp = sum(bk.get((e, K0 + dk, "P", T - j), (0, 0))[1] for j in range(1, 31) for dk in (-2, -1, 0, 1, 2))
            for rt, sg in (("C", 1.0), ("P", -1.0)):
                for itm in (0, 2):
                    k = K0 - sg * itm; a = px(d, e, k, rt, T, 5)
                    if a is None or a + SLIP < 0.25:
                        continue
                    fill = a + SLIP; cost = fill * 100 + FEE
                    r = dict(night=d, T=T, expiry=e, bdte=bd, right=rt, itm=itm, spot=sp, strike=k, c_in=a, cost=cost,
                             w_bdte=bd, w_itm=itm, w_price_pct=a / sp * 100, w_strad_pct=strad, w_iv=strad / 100 / (0.8 * np.sqrt(tau)) if strad == strad else np.nan,
                             w_money=(sp - k) * sg / sp * 100, w_cp_vol=(vc - vp) / (vc + vp) * sg if vc + vp > 0 else 0.0, w_optvol=np.log1p(vc + vp), w_is_call=float(rt == "C"))
                    for nm, dd_, m_end, back in (("eod", d, 950, 15), ("on", tdays[i + 1] if i + 1 < len(tdays) else None, 600, 20), ("d1", tdays[i + 1] if i + 1 < len(tdays) else None, 950, 15),
                                                 ("d2", tdays[i + 2] if i + 2 < len(tdays) else None, 950, 15)):
                        x = px(dd_, e, k, rt, m_end, back) if dd_ is not None and dd_ <= e else None
                        if x is None and dd_ is not None and dd_ <= e and dd_ in stock:
                            # no trade near the exit time: these are mostly options that moved deep in the money (checked: their
                            # to-expiry result averages +$262). Dropping them would bias against the buyer, so value them at
                            # intrinsic value only (no time value: conservative).
                            sx = stock[dd_].close; mm = [q for q in range(m_end - 1, m_end - 6, -1) if q in sx.index]
                            if mm:
                                x = max(0.0, sg * (float(sx[mm[0]]) - k)); r[f"fb_{nm}"] = 1.0
                        r[f"usd_{nm}"] = (max(0.0, x - SLIP) * 100 - FEE) - cost if x is not None else np.nan
                    se = stock.get(e); r["usd_exp"] = (max(0.0, sg * (float(se.close.iloc[-1]) - k)) * 100 - cost) if se is not None else np.nan
                    rows.append(r)
W = pd.DataFrame(rows); assert W.night.max() <= f"{year}-12-31"
W.to_parquet(HERE / f"w_{year}.parquet", index=False)
print(year, "rows", len(W), "days", W.night.nunique(), "| blind buyer $ at the money:", {c: round(float(W[W.itm == 0][c].mean()), 2) for c in ("usd_eod", "usd_on", "usd_d1", "usd_d2", "usd_exp")},
      "| priced share:", {c: round(float(W[c].notna().mean()), 2) for c in ("usd_eod", "usd_on", "usd_d1", "usd_exp")}, flush=True)
