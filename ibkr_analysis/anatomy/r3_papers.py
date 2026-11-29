"""Round 3, group "papers": the overnight / intraday-timing papers PAPER-ON-01 .. PAPER-ON-30 (SETUPS_EXTRACT_2026-11-26.md lines 2971-3653).
Plan: PREREG_2026-11-26_specialist-book-r3_v1.md. Uses only r3_framework (Frame passed in as F). Coded with trade counts only, no P&L seen.

Conventions used here (see r3_framework docstring):
  * ES bars are stamped with their START minute (the 16:59 bar is the last before the 17:00 halt; the 09:30 bar carries the open volume).
    "ES price at clock time T" = close of the bar that ends at T = F.es_close_at(i, T - 1) (NaN if stale > 30 min).
    "ES reopen price" = open of the first bar in [18:00, 18:10) of that evening.
  * SPY: price at T = C[i, j] with j the bar ending at T (j = 29 -> 10:00, 299 -> 14:30, 329 -> 15:00, 359 -> 15:30, 389 -> 16:00).
  * Night windows (anything between 18:00 the evening before and 09:30 of day i) need F.es_night_ok[i]; windows that use day i-1 as "the
    previous session" need prev_ok[i] (no early-close day removed in between, calendar gap <= 4 days).
  * Every trade: F.bp(side, entry, exit), 1 bp a round trip.
"""
import numpy as np
import pandas as pd
from r3_framework import EARLY

# Scheduled FOMC statement days 2016-2025 (checked 26 Nov 2026 against federalreserve.gov fomchistorical2016-2020 and fomccalendars.htm,
# and against the project's own lists in zdte_z4_fed_day_v1.py / playbook_I_close_fed_gap_gold_v1.py). March 2020 meeting cancelled;
# unscheduled actions (3 Mar 2020, 15 Mar 2020, 4 Oct 2019 call) excluded. Statements at 14:00 ET throughout 2016-2025.
FOMC = """2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10""".split()


def hm(h, m=0):
    return h * 60 + m


def build(F):
    ND = F.ND
    out = {}
    days = pd.to_datetime(pd.Series(F.days)).values.astype("datetime64[D]")
    early = np.array(sorted(EARLY), dtype="datetime64[D]")
    prev_ok = np.zeros(ND, bool)
    for i in range(1, ND):
        gap = int((days[i] - days[i - 1]).astype(int))
        prev_ok[i] = gap <= 4 and not ((early > days[i - 1]) & (early < days[i])).any()
    # Supplementary roll guard (data cleaning, decided from the ES/SPY basis only, never from any rule's P&L): F.es_night_ok misses the
    # 2016-2021 quarterly rolls (Thursday night -> Friday, a week before expiry, basis jumps of 9-33 bp, below its 40 bp test). A night is
    # also dropped when it falls in the 10 days before a March / June / September / December third Friday (that Friday itself excluded:
    # it is SPY's ex-dividend day, where the basis moves but ES is clean) and the ES/SPY basis moves > 8 bp from 15:59 to 09:31.
    roll = np.zeros(ND, bool)
    for i in range(1, ND):
        d = pd.Timestamp(F.days[i])
        if d.month not in (3, 6, 9, 12):
            continue
        fr = pd.Timestamp(d.year, d.month, 1); fr = fr + pd.Timedelta(days=(4 - fr.weekday()) % 7 + 14)   # third Friday
        if not (fr - pd.Timedelta(days=10) <= d < fr):
            continue
        b1 = np.log(F.es_close_at(i - 1, hm(15, 59) - 1) / F.C[i - 1, 388]); b0 = np.log(F.es_close_at(i, hm(9, 31) - 1) / F.C[i, 0])
        roll[i] = (not np.isfinite(b0 - b1)) or abs(b0 - b1) * 1e4 > 8
    nok = F.es_night_ok & ~roll
    print(f"[r3_papers] extra roll-guard nights dropped (beyond F.es_night_ok): {int((F.es_night_ok & roll).sum())}")

    def px(i, T):                       # ES price at clock time T (minutes from midnight of day i)
        return F.es_close_at(i, T - 1)

    def reopen(i, T):                   # open of the first ES bar in [T, T + 10)
        b = F.es_bars(i, T, T + 10)
        return b["o"][0] if len(b["o"]) else np.nan

    def vwap(i, T0, T1):                # ES VWAP over bars starting in [T0, T1), typical price (H + L + C) / 3
        b = F.es_bars(i, T0, T1)
        if len(b["c"]) < (T1 - T0) // 2 or b["v"].sum() <= 0:
            return np.nan
        tp = (b["h"] + b["l"] + b["c"]) / 3
        return float((tp * b["v"]).sum() / b["v"].sum())

    def add(name, i, side, e, x):
        if np.isfinite(e) and np.isfinite(x) and e > 0 and x > 0 and side != 0:
            out.setdefault(name, []).append((i, F.bp(side, e, x)))

    def evening_ok(i):                  # the night that starts on the evening of day i belongs to day i + 1 and is clean
        return i + 1 < ND and prev_ok[i + 1] and nok[i + 1]

    names = {
        "01a": "PAPER-ON-01a OD long ES 02:00-03:00", "01b": "PAPER-ON-01b OD+ long ES 01:30-03:30",
        "05a": "PAPER-ON-05a OR short ES 09:00-10:00 all days", "05b": "PAPER-ON-05b OR short ES 09:00-10:00 Thu+Fri",
        "05d": "PAPER-ON-05d Fri long SPY 15:00-16:00", "05e": "PAPER-ON-05e Monday 18-19 short (Fri close -> Sun 19:00)",
        "05f": "PAPER-ON-05f Friday-session short ES Thu 19:00-21:00",
        "06a": "PAPER-ON-06a CTO long ES 16:15 -> 09:30", "06b": "PAPER-ON-06b OTC long ES 09:30 -> 16:15",
        "06c": "PAPER-ON-06c maintenance short ES 17:00 -> 18:00 reopen",
        "07c": "PAPER-ON-07c FOMC-day long ES 04:00-05:00",
        "09": "PAPER-ON-09 EU-open long ES 23:30-03:30",
        "10a": "PAPER-ON-10a EU-open long, forecast top 50% (US ret, VIX shock, Asia volume)",
        "10b": "PAPER-ON-10b EU-open long, forecast top 30% (Asia vol, Asia volume, US ret)",
        "11a": "PAPER-ON-11a pre-close surge long ES 14:00-16:15", "11b": "PAPER-ON-11b post-close reversal short ES 16:15 -> 18:00 reopen",
        "13": "PAPER-ON-13 overnight long ES 16:00 -> 09:30-10:00 VWAP",
        "14": "PAPER-ON-14 TSMOM 12m sign, overnight only (ES VWAP close -> VWAP open)",
        "20a": "PAPER-ON-20a pre-FOMC long ES 13:45 T-1 -> 13:45 T", "20b": "PAPER-ON-20b pre-FOMC long ES 16:00 T-1 -> 13:45 T",
        "21a": "PAPER-ON-21a pre-FOMC 24h if VIX(T-2) > 252d mean", "21b": "PAPER-ON-21b pre-FOMC 24h if MA8 of past pre-FOMC > 0",
        "22a": "PAPER-ON-22a LH momentum sign(r_ROD) SPY 15:30-16:00",
        "22b": "PAPER-ON-22b LH momentum sign(r_ONFH)=sign(r_ROD) SPY 15:30-16:00",
        "23a": "PAPER-ON-23a jump continuation, post-jump -> 16:00 SPY", "23b": "PAPER-ON-23b jump continuation, 15:30-16:00 SPY",
        "24a": "PAPER-ON-24a LH fade, ES 16:00 t -> 16:00 t+1", "24b": "PAPER-ON-24b LH fade next day SPY 15:30-16:00",
        "28a": "PAPER-ON-28a OV long ES 16:00 -> 09:35", "28b": "PAPER-ON-28b long SPY 14:30-15:00",
        "28c": "PAPER-ON-28c FOMC-day OV long ES 16:00 -> 09:35", "28d": "PAPER-ON-28d FOMC-day long SPY 13:30-14:00",
    }
    N = names
    fomc_i = sorted(F.di[d] for d in FOMC if d in F.di)
    is_fomc = np.zeros(ND, bool); is_fomc[fomc_i] = True

    # ---------------- PAPER-ON-01, 05, 06, 09, 11, 13, 28: clock windows
    for i in range(ND):
        wd = F.wd[i]
        if nok[i]:
            add(N["01a"], i, +1, px(i, hm(2)), px(i, hm(3)))
            add(N["01b"], i, +1, px(i, hm(1, 30)), px(i, hm(3, 30)))
            add(N["09"], i, +1, px(i, hm(23, 30) - 1440), px(i, hm(3, 30)))
            if wd == 4:                                                   # Friday CME session: Thursday 19:00-21:00
                add(N["05f"], i, -1, px(i, hm(19) - 1440), px(i, hm(21) - 1440))
            if wd == 0 and prev_ok[i]:                                    # Monday 18-19 hour incl. the weekend gap (fn. 15)
                b = F.es_bars(i, -4 * 1440, -360)
                if len(b["c"]) and b["off"][-1] >= (int((days[i - 1] - days[i]).astype(int)) * 1440 + hm(16, 30)):
                    add(N["05e"], i, -1, b["c"][-1], px(i, hm(19) - 1440))
            if prev_ok[i]:
                add(N["06a"], i, +1, F.es_close_at(i - 1, hm(16, 15) - 1), px(i, hm(9, 30)))
                e16 = F.es_close_at(i - 1, hm(16) - 1)
                add(N["13"], i, +1, e16, vwap(i, hm(9, 30), hm(10)))
                add(N["28a"], i, +1, e16, px(i, hm(9, 35)))
                if is_fomc[i]:
                    add(N["28c"], i, +1, e16, px(i, hm(9, 35)))
            if is_fomc[i]:
                add(N["07c"], i, +1, px(i, hm(4)), px(i, hm(5)))
        # day windows
        add(N["05a"], i, -1, px(i, hm(9)), px(i, hm(10)))
        if wd in (3, 4):
            add(N["05b"], i, -1, px(i, hm(9)), px(i, hm(10)))
        if wd == 4:
            add(N["05d"], i, +1, F.C[i, 329], F.C[i, 389])
        add(N["06b"], i, +1, px(i, hm(9, 30)), px(i, hm(16, 15)))
        add(N["11a"], i, +1, px(i, hm(14)), px(i, hm(16, 15)))
        add(N["28b"], i, +1, F.C[i, 299], F.C[i, 329])
        if is_fomc[i]:
            add(N["28d"], i, +1, F.C[i, 239], F.C[i, 269])
        # evening windows of day i (the same evening's 18:00 reopen; none on Fridays / holiday eves)
        if evening_ok(i):
            ro = reopen(i, hm(18))
            add(N["06c"], i, -1, px(i, hm(17)), ro)
            add(N["11b"], i, -1, px(i, hm(16, 15)), ro)

    # ---------------- PAPER-ON-10: conditional EU-open long, expanding OLS forecast

    vix5 = pd.Series(F.vix_close).rolling(5).mean().values
    rows = []
    for i in range(1, ND):
        if not (nok[i] and prev_ok[i]):
            continue
        y = px(i, hm(3, 30)) / px(i, hm(23, 30) - 1440)
        us = F.es_close_at(i - 1, hm(16, 15) - 1) / F.es_close_at(i - 1, hm(9, 30) - 1) - 1   # prior US session 09:30-16:15 ES
        vshock = F.vix_close[i - 1] / vix5[i - 1] - 1
        b = F.es_bars(i, hm(18) - 1440, hm(23, 30) - 1440)
        if len(b["c"]) < 60:
            continue
        avol = b["v"].sum()
        lr = np.diff(np.log(b["c"]))
        arv = np.sqrt((lr ** 2).sum())
        x_text, x_tab = [us, vshock, avol], [arv, avol, us]
        if not (np.isfinite(y) and np.all(np.isfinite(x_text)) and np.all(np.isfinite(x_tab))):
            continue
        rows.append((i, x_text, x_tab, (y - 1) * 1e4))
    MIN_FIT = 250
    for key, col, q in (("10a", 1, 0.50), ("10b", 2, 0.70)):
        Xs = np.array([[1.0] + r[col] for r in rows]); Ys = np.array([r[3] for r in rows])
        for k in range(MIN_FIT, len(rows)):
            beta = np.linalg.lstsq(Xs[:k], Ys[:k], rcond=None)[0]
            fit = Xs[:k] @ beta; f = Xs[k] @ beta
            if (fit < f).mean() >= q:                                   # today's forecast in the top (1 - q) of past fitted forecasts
                i = rows[k][0]
                add(N[key], i, +1, px(i, hm(23, 30) - 1440), px(i, hm(3, 30)))

    # ---------------- PAPER-ON-14: TSMOM sign (12 months = 252 trading days, SPY close), held overnight only
    sig = np.full(ND, np.nan); cur = np.nan
    for k in range(ND):
        if F.tdm_left[k] == 0 and k >= 252:
            cur = np.sign(F.dC[k] / F.dC[k - 252] - 1)
        sig[k] = cur                                                  # signal in force for the night that STARTS on day k
    for i in range(1, ND):
        if nok[i] and prev_ok[i] and np.isfinite(sig[i - 1]) and sig[i - 1] != 0:
            add(N["14"], i, int(sig[i - 1]), vwap(i - 1, hm(15, 45), hm(16, 15)), vwap(i, hm(9, 15), hm(9, 45)))

    # ---------------- PAPER-ON-20 / 21: pre-FOMC drift (exit 13:45 = 15 min before the 14:00 statement)
    vix252 = pd.Series(F.vix_close).rolling(252).mean().values
    past = []                                                        # gross pre-FOMC 24h returns of earlier meetings
    for i in fomc_i:
        if not (i >= 2 and nok[i] and prev_ok[i]):
            continue
        e24, x = px(i - 1, hm(13, 45)), px(i, hm(13, 45))
        add(N["20a"], i, +1, e24, x)
        add(N["20b"], i, +1, px(i - 1, hm(16)), x)
        if np.isfinite(vix252[i - 2]) and F.vix_close[i - 2] > vix252[i - 2]:
            add(N["21a"], i, +1, e24, x)
        if len(past) >= 8 and np.mean(past[-8:]) > 0:
            add(N["21b"], i, +1, e24, x)
        if np.isfinite(e24) and np.isfinite(x):
            past.append(x / e24 - 1)

    # ---------------- PAPER-ON-22 / 23 / 24: market intraday momentum (SPY regular hours)
    dret = np.full(ND, np.nan)
    for k in range(1, ND):
        if prev_ok[k]:
            dret[k] = F.dC[k] / F.dC[k - 1] - 1
    hh = np.arange(29, 360, 30)                                      # half-hour ends 10:00 .. 15:30
    for i in range(1, ND):
        if not prev_ok[i]:
            continue
        pc = F.dC[i - 1]
        rod = F.C[i, 359] / pc - 1; onfh = F.C[i, 29] / pc - 1
        s = int(np.sign(rod))
        add(N["22a"], i, s, F.C[i, 359], F.C[i, 389])
        if s != 0 and np.sign(onfh) == s:
            add(N["22b"], i, s, F.C[i, 359], F.C[i, 389])
        hist = dret[:i][np.isfinite(dret[:i])]
        if len(hist) >= 250:
            lo, hi = np.percentile(hist, 10), np.percentile(hist, 90)
            cum = F.C[i, hh] / pc - 1
            jmp = np.where((cum < lo) | (cum > hi))[0]
            if len(jmp):
                j = hh[jmp[0]]; d = 1 if cum[jmp[0]] > 0 else -1
                if j < 389:
                    add(N["23a"], i, d, F.C[i, j], F.C[i, 389])
                add(N["23b"], i, d, F.C[i, 359], F.C[i, 389])
        # PAPER-ON-24b: fade yesterday's last half-hour in today's last half-hour
        lh_prev = F.C[i - 1, 389] / F.C[i - 1, 359] - 1
        add(N["24b"], i, -int(np.sign(lh_prev)), F.C[i, 359], F.C[i, 389])
    for t in range(ND - 1):
        if prev_ok[t + 1] and nok[t + 1]:
            lh = F.C[t, 389] / F.C[t, 359] - 1
            add(N["24a"], t, -int(np.sign(lh)), F.es_close_at(t, hm(16) - 1), F.es_close_at(t + 1, hm(16) - 1))

    for v in N.values():
        out.setdefault(v, [])
    return out
