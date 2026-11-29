"""0DTE iron fly data set (owner 'build it', 18 Nov 2026). Entry every 15 minutes 10:00-14:00: sell the at-the-money call and put,
buy wings $3 or $5 away; everything settles at the close (one extra leg cost charged for closing the body before the bell).
Trade bars (bar START stamps): a decision at T uses bars labelled before T. Fills: sell last trade - 2c, buy last trade + 2c
(NOT calibrated for four-leg trades), $1.04 per leg. 2018-2023 only; 2024 locked."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent; FEE, SL = 1.04, 0.02
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2018-01-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
SP = s.set_index(["d", "m"]).close.to_dict(); CL = s.sort_values("m").groupby("d").close.last().to_dict(); NB = s.groupby("d").size().to_dict()
rows = []
for y in range(2018, 2024):
    b = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "volume"]); assert b.d.max() < "2024-01-01"
    b["m"] = b.hm.str[:2].astype(int) * 60 + b.hm.str[3:].astype(int)
    for T in range(600, 841, 15):
        x = b[(b.m >= T - 5) & (b.m < T)].sort_values("m"); px = x.groupby(["d", "strike", "right"]).close.last().to_dict()
        v30 = b[(b.m >= T - 30) & (b.m < T)].groupby("d").volume.sum().to_dict()
        for d in sorted(x.d.unique()):
            if (d, T - 1) not in SP or NB.get(d, 0) < 380:
                continue
            S = SP[(d, T - 1)]; K = float(round(S)); c, p = px.get((d, K, "C")), px.get((d, K, "P"))
            if not c or not p:
                continue
            for w in (3.0, 5.0):
                wc, wp = px.get((d, K + w, "C")), px.get((d, K - w, "P"))
                if wc is None or wp is None:
                    continue
                cr = c + p - wc - wp - 4 * SL
                if cr < 0.2 or cr >= w:
                    continue
                loss = min(w, abs(CL[d] - K)); risk = (w - cr) * 100 + 4 * FEE + FEE + 2
                usd = (cr - loss) * 100 - 4 * FEE - (FEE + 2)
                rows.append(dict(night=d, T=T, w=w, spot=S, strike=K, credit=cr, risk=risk, usd=usd, ror=usd / risk * 100, absmove=abs(CL[d] / S - 1) * 100,
                                 y_w=w, y_T=T, y_credit_w=cr / w, y_strad_pct=(c + p) / S * 100, y_wing_pct=(wc + wp) / S * 100, y_wing_share=(wc + wp) / (c + p), y_off=(S - K),
                                 y_cp=(c - p) / (c + p), y_optvol=np.log1p(v30.get(d, 0)), y_mins_left=960 - T, y_strad_per_sqrt=(c + p) / S * 100 / np.sqrt((960 - T) / 390)))
    print(y, len(rows), flush=True)
F = pd.DataFrame(rows); F.to_parquet(HERE / "fly_2018_2023.parquet", index=False)
print("rows", len(F), "days", F.night.nunique(), "| blind mean $ by width:", F.groupby("w").usd.mean().round(1).to_dict(), "| after May 2022:", F[F.night >= "2022-05-16"].groupby("w").usd.mean().round(1).to_dict())
print(F[F.night >= "2022-05-16"].groupby(["T", "w"]).usd.mean().round(1).unstack().to_string())
