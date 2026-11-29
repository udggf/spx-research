"""LITE inputs for PREREG_2026-11-26_combo-lean-rules_v1.md. ONE definition used by the history builder AND the forward recorder.
Conventions: today's regular-hours minute arrays C / H / L indexed j = 0..389, where j = minutes after 09:30 and index j is the bar
09:30+j .. 09:31+j (Yahoo 1-minute bar stamped 09:30+j; lockbox base minute 570+j). A decision at index j may use indices 0..j only."""
import numpy as np
import pandas as pd
from ta_time_rules_lib import r1_signal, r2_signal, r3_signal

FEATS = ["PDH", "PDL", "PDC", "ORH", "ORL", "GAP", "VIXR", "RV60", "MTC", "ER", "CUMRSI2", "STK15", "STK5", "RSI15",
         "R1", "R2", "R3", "R4", "ON", "PRE"]


def rsi_series(x, n):
    s = pd.Series(np.asarray(x, float)); d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).values


def daily_context(closes, highs, lows, vix_closes):
    """per-day context from DAILY arrays (oldest first) for day index i, using only days < i. Returns a function i -> dict."""
    c = np.asarray(closes, float); r2 = rsi_series(c, 2); e200 = pd.Series(c).ewm(span=200, adjust=False).mean().values
    v = pd.Series(np.asarray(vix_closes, float))
    vr = v.rolling(252, min_periods=126).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True).values

    def ctx(i):
        if i < 2:
            return None
        return dict(pc=c[i - 1], ph=highs[i - 1], pl=lows[i - 1], cumrsi2=r2[i - 1] + r2[i - 2], vix=v.iloc[i - 1], vixr=vr[i - 1], e200=e200[i - 1])
    return ctx


def lite_features(j, C, H, L, ctx, stk15, stk5, rsi15, friday, on, pre):
    p = C[j]
    if not (np.isfinite(p) and ctx and j >= 30):
        return None
    orh, orl = np.nanmax(H[:30]), np.nanmin(L[:30])
    seg = C[1:j + 1]; tot = np.nansum(np.abs(np.diff(seg))); er = abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan
    lr = np.diff(np.log(C[max(0, j - 60):j + 1])); rv = float(np.nanstd(lr) * 1e4) if len(lr) > 5 else np.nan
    r4 = (1 if pre > 0 else -1) if (pre is not None and np.isfinite(pre) and abs(pre) >= 10) else 0
    return dict(PDH=(p / ctx["ph"] - 1) * 1e4, PDL=(p / ctx["pl"] - 1) * 1e4, PDC=(p / ctx["pc"] - 1) * 1e4, ORH=(p / orh - 1) * 1e4, ORL=(p / orl - 1) * 1e4,
                GAP=(C[0] / ctx["pc"] - 1) * 1e4, VIXR=ctx["vixr"], RV60=rv, MTC=390 - j, ER=er, CUMRSI2=ctx["cumrsi2"], STK15=stk15, STK5=stk5, RSI15=rsi15,
                R1=r1_signal(ctx["vix"], rsi15), R2=r2_signal(friday, stk15), R3=r3_signal(ctx["pc"], ctx["e200"], ctx["vix"], stk5, True), R4=r4,
                ON=on if on is not None else np.nan, PRE=pre if pre is not None else np.nan)
