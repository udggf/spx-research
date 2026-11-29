"""Data set for the learned two-tier ensemble (PREREG_2026-11-18_learned-two-tier-ensemble.md). Read-only on the database."""
from __future__ import annotations

import bisect
import math
import sqlite3
import sys
import time as _t
from datetime import date, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
WT = r"C:/Users/ZheZheng Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository"
sys.path.insert(0, WT)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from core import eventlog, history  # noqa: E402
from core.market_hours import Xnys  # noqa: E402

HERE = Path(__file__).parent
COMM, AGE = 0.65, 120_000_000
conn = sqlite3.connect("file:D:/0dte/databento/databento.db?mode=ro", uri=True)
hours = Xnys()
exp = sorted({r[0] for r in conn.execute("select distinct expiry from contracts where symbol='SPY' and expiry<='20260709'")})  # owner 18 Nov: sealed nights are NOT used
assert max(exp) <= "20260709"
nights = [f"{e[:4]}-{e[4:6]}-{e[6:]}" for e in exp]
print("nights", len(nights), nights[0], nights[-1], flush=True)


def series(cid, lo, hi):
    ts, q = [], []
    for t, b, a in conn.execute("select received_us,bid,ask from quotes where con_id=? and received_us>=? and received_us<=? and data_type=1 order by received_us", (cid, lo, hi)):
        if b is None or a is None or b < 0 or a <= 0 or a < b:
            continue
        ts.append(int(t)); q.append((float(b), float(a)))
    return ts, q


def at(s, us):
    if s is None or not s[0]:
        return None
    i = bisect.bisect_right(s[0], us) - 1
    if i < 0 or us - s[0][i] > AGE:
        return None
    return s[1][i]


rows = []; prev_close = None; prev_ret = float("nan"); absmove_hist: list[dict] = []; t0 = _t.time()
for n in nights:
    day = date.fromisoformat(n)
    try:
        bars = history.session_bars(conn, day, "SPY", hours, 60)
    except Exception as exc:  # noqa: BLE001
        print(n, "no bars", type(exc).__name__, flush=True); continue
    if not bars or len(bars) < 120:
        print(n, "short session", len(bars or []), flush=True); continue
    mo_of = {}; us_of = {}
    for b in bars:
        end = b.start + timedelta(seconds=60)
        mo = (end.hour - 9) * 60 + (end.minute - 30)
        mo_of[mo] = float(b.close); us_of[mo] = eventlog.micros(end)
    first = mo_of[min(mo_of)]
    lo_k, hi_k = math.floor(min(mo_of.values())) - 2, math.ceil(max(mo_of.values())) + 2
    cids = {(float(k), r): c for c, k, r in conn.execute("select con_id,strike,option_right from contracts where symbol='SPY' and expiry=?", (day.strftime("%Y%m%d"),)) if lo_k <= float(k) <= hi_k}
    lo_us, hi_us = min(us_of.values()) - 60_000_000, max(us_of.values()) + 60_000_000
    ser = {}
    today_abs = {}
    for mo in range(45, 316, 5):
        if mo not in mo_of or any((mo - j) not in mo_of for j in range(0, 31)):
            continue
        s = mo_of[mo]; K = float(round(s)); us = us_of[mo]
        for rt in ("C", "P"):
            if (K, rt) not in ser:
                ser[(K, rt)] = series(cids[(K, rt)], lo_us, hi_us) if (K, rt) in cids else None
        qc, qp = at(ser[(K, "C")], us), at(ser[(K, "P")], us)
        xc, xp = at(ser[(K, "C")], us + 45 * 60_000_000), at(ser[(K, "P")], us + 45 * 60_000_000)
        if (mo + 45) in mo_of:
            today_abs[mo] = abs(mo_of[mo + 45] / s - 1) * 100
        if not qc or not qp:
            continue
        cl = [mo_of[mo - j] for j in range(30, -1, -1)]
        rv30 = float(np.std(np.diff(np.log(cl)))) * math.sqrt(252 * 390)
        allc = [mo_of[m] for m in sorted(mo_of) if m <= mo]
        rvday = float(np.std(np.diff(np.log(allc)))) * math.sqrt(252 * 390)
        hi, lo = max(allc), min(allc)
        ema = allc[0]
        for c in allc[1:]:
            ema += (c - ema) * (2 / 21)
        rem_years = max(1.0, (390 - mo)) / (252 * 390)
        strad_pct = (qc[1] + qp[1]) / s * 100
        prior = [d[mo] for d in absmove_hist[-10:] if mo in d]
        exp_move = float(np.mean(prior)) if len(prior) >= 5 else float("nan")
        ret = lambda k: (s / mo_of[mo - k] - 1) * 100 if (mo - k) in mo_of else float("nan")  # noqa: E731
        for rt, sign, qi, qo in (("C", 1.0, qc, xc), ("P", -1.0, qp, xp)):
            if not qo:
                continue
            cost = qi[1] * 100 + COMM
            rows.append(dict(
                night=n, mo=mo, right=rt, spot=s, strike=K, ask=qi[1], cost=cost, pnl=(qo[0] * 100 - COMM) - cost,
                ror=((qo[0] * 100 - COMM) - cost) / cost * 100,
                f_mo=mo, f_strad_pct=strad_pct, f_rv30=rv30, f_rvday=rvday,
                f_strad_vs_rv=strad_pct / max(1e-6, 0.8 * max(0.03, rv30) * math.sqrt(rem_years) * 100),
                f_strad_vs_hist=strad_pct / exp_move if exp_move == exp_move and exp_move > 0 else float("nan"),
                f_spread_pct=(qi[1] - qi[0]) / qi[1] * 100, f_moneyness=(s - K) * sign / s * 100, f_range_pct=(hi - lo) / s * 100,
                f_ret5=ret(5) * sign, f_ret15=ret(15) * sign, f_ret30=ret(30) * sign, f_ret60=ret(60) * sign,
                f_ret_open=(s / first - 1) * 100 * sign, f_pos_range=(((s - lo) / (hi - lo) - 0.5) if hi > lo else 0.0) * sign,
                f_ema_dist=(s / ema - 1) * 100 * sign,
                f_gap=((first / prev_close - 1) * 100 * sign) if prev_close else float("nan"),
                f_prev_ret=prev_ret * sign, f_is_call=1.0 if rt == "C" else 0.0))
    absmove_hist.append(today_abs)
    last = mo_of[max(mo_of)]
    prev_ret = (last / prev_close - 1) * 100 if prev_close else float("nan")
    prev_close = last
    print(n, len(rows), round(_t.time() - t0), flush=True)

df = pd.DataFrame(rows)
df.to_csv(HERE / "two_tier_dataset.csv", index=False)
print("rows", len(df), "nights", df.night.nunique(), "samples per night", round(len(df) / df.night.nunique(), 1))
