"""Shared, frozen definitions for PREREG_2026-11-26_ta-time-rules_v1.md (used by the history check AND the forward recorder).
Input everywhere: closes of completed regular-hours 15-minute bars, continuous across days, oldest first."""
import numpy as np
import pandas as pd

R2_TIMES = (660, 720, 780, 840)          # 11:00, 12:00, 13:00, 14:00 New York, minutes after midnight
R1_TIME = 720                            # 12:00
EXIT_CLOSE = 955                         # 15:55


def rsi14(closes):
    s = pd.Series(np.asarray(closes, float)); d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).values


def ema_stack(closes):
    s = pd.Series(np.asarray(closes, float)); e = {k: s.ewm(span=k, adjust=False).mean().values for k in (8, 20, 60, 120, 250)}
    return sum(np.sign(e[a] - e[b]) for a, b in ((8, 20), (20, 60), (60, 120), (120, 250)))


def r1_signal(prev_vix, rsi_now):
    if not (np.isfinite(prev_vix) and 20 <= prev_vix < 25) or not np.isfinite(rsi_now):
        return 0
    return 1 if rsi_now > 60 else -1 if rsi_now < 40 else 0


def r2_signal(is_friday, stack_now):
    if not is_friday or not np.isfinite(stack_now):
        return 0
    return 1 if stack_now == 4 else -1 if stack_now == -4 else 0


R3_TIME = 720                            # 12:00, completed 5-minute bars


def r3_signal(prev_close, prev_ema200, prev_vix, stack5_now, condition=True):
    """condition=True: stress days only; condition=False: ignore the stress condition (comparison rows)."""
    if not np.isfinite(stack5_now):
        return 0
    if condition:
        stress = (np.isfinite(prev_close) and np.isfinite(prev_ema200) and prev_close < prev_ema200) or (np.isfinite(prev_vix) and prev_vix >= 20)
        if not stress:
            return 0
    return 1 if stack5_now == 4 else -1 if stack5_now == -4 else 0
