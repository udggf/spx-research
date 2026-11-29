"""Build VERIFY_REPORT.md from verify_out.json, verify_causality.json and verify_datasens.json."""
import json
from pathlib import Path

BASE = Path(r"D:\0dte\ibkr_analysis\anatomy\verify_2026-11-24")
o = json.loads((BASE / "verify_out.json").read_text())
cz = json.loads((BASE / "verify_causality.json").read_text())
ds = json.loads((BASE / "verify_datasens.json").read_text())
L = []
PER = ["P1", "P2", "P3", "P4"]


def f(v, nd=4):
    if v is None:
        return "-"
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        if v != v:
            return "nan"
        return f"{v:.{nd}f}"
    return str(v)


def table(head, rows):
    L.append("| " + " | ".join(head) + " |")
    L.append("|" + "|".join("---" for _ in head) + "|")
    for r in rows:
        L.append("| " + " | ".join(f(c) for c in r) + " |")
    L.append("")


def p(s=""):
    L.append(s)


A = o["A"]
p("# SPY RSI2 book rule - independent re-computation (24 Nov 2026)")
p()
p("Written from the task definition only; none of the code or results under review were opened. "
  "Scripts: `verify_core.py` (all numbers), `verify_causality.py` (look-ahead test of this pipeline), "
  "`verify_datasens.py` (data sensitivities), `verify_report.py` (this file). Full-precision numbers: "
  "`verify_out.json`, `verify_causality.json`, `verify_datasens.json`; trade lists: `trades_*.csv`. "
  "Tables show 4 decimals (percent units unless stated); nothing was rounded to match anything.")
p()
p("## Conventions used where the definition leaves a choice")
p()
p("- Indicators (RSI, SMA, P) are computed once on the whole stitched history from 1993-01-29; each period only "
  "restarts the position book (flat on its first trading day). Signals on a period's first day therefore use the "
  "previous day's RSI2 and a full SMA200.")
p("- RSI: numpy recursion identical to pandas `ewm(alpha=1/n, adjust=False)` on up/down moves of P, first value = the "
  "first price change (max abs difference to pandas: " + json.dumps(o["rsi_numpy_vs_pandas_maxabs"]) + ").")
p("- Comparisons are strict (`<`, `>`), NaN compares false (no SMA200 before the 200th row).")
p("- Trading days held = exit row index - entry row index. m = mean of r[t-251..t] (252 daily returns of P, the last "
  "one being the entry day's own return); if fewer than 252 exist, all available (>= 200) are used: this applied to "
  f"{A['P1'].get('n_m_short')} P1 trades (Jan 1994, 234 and 250 returns).")
p("- Years for E = (last trading date in the period - first trading date in the period) / 365.25; the version with "
  "the nominal bounds (e.g. 1994-01-01..2007-12-31) is shown beside it.")
p("- Fixed-hold variants (D2, D4): exit row = entry row + 10 (+5); a hold that would end after the period's last day "
  "is an open position and is dropped.")
p("- Drawdown (C), main column: account = 1 at the period's first day; flat days keep the value; while in a trade "
  "the account is marked at base x P[d]/P[entry]; on the exit day it is booked at base x (1 + trade return) "
  "(actual-price return with dividends and the 0.009 cost). The 'pure P' column marks the exit day with P too "
  "(no cost).")
p()

# ---------------- A
p("## A. Book rule per period")
p()
table(["Period", "Trading days used", "Trades", "% winners", "Mean %", "Median %", "Worst %", "Worst entry",
       "Worst exit", "Compounded %", "E", "E (nominal-bound years)"],
      [[k, f"{A[k]['first_day']}..{A[k]['last_day']}", A[k]['trades'], A[k]['win_pct'], A[k]['mean_pct'],
        A[k]['median_pct'], A[k]['worst_pct'], A[k]['worst_entry'], A[k]['worst_exit'], A[k]['compound_pct'],
        A[k]['E'], A[k]['E_nominal_years']] for k in PER])
table(["Period", "Buy-signal days", "Ignored (position open)", "Ignored (exit day)", "Open at period end (dropped)",
       "Sum of excess", "Years", "Mean days held"],
      [[k, A[k]['n_signal_days'], A[k]['ignored_holding'], A[k]['ignored_exit_day'], A[k]['open_at_end'],
        A[k]['sum_excess'], A[k]['years_tradingdates'], A[k]['mean_held']] for k in PER])

# ---------------- B
B = o["B"]
p("## B. One continuous run 2016-01-01..2026-07-09 (book rule)")
p()
table(["Buy-signal days", "Trades (completed)", "Signal days ignored, position open",
       "Signal days ignored, exit day", "Position open at 2026-07-09"],
      [[B['n_signal_days'], B['trades_completed'], B['ignored_position_open'], B['ignored_exit_day'],
        B['open_at_end']]])
s = B["summary"]
table(["Trades", "% winners", "Mean %", "Median %", "Worst %", "Worst entry", "Worst exit", "Compounded %", "E"],
      [[s['trades'], s['win_pct'], s['mean_pct'], s['median_pct'], s['worst_pct'], s['worst_entry'],
        s['worst_exit'], s['compound_pct'], s['E']]])
p("Check: 166 = 122 (P3) + 44 (P4) signal days, 91 = 67 + 24 trades, 75 = 55 + 20 ignored; no trade straddles "
  "2023-12-29/2024-01-02, and (1 + P3 compounded) x (1 + P4 compounded) - 1 equals the continuous compounded figure.")
p()

# ---------------- C
C = o["C"]
p("## C. Largest account drawdown, book rule (whole account per trade, cash at 0 between trades, marked daily on P)")
p()
rows = []
for k in PER + ["2016-2026"]:
    c = C[k]
    rows.append([k, c['main']['max_dd_pct'], c['main']['peak_date'], c['main']['trough_date'],
                 c['no_cost_pure_P']['max_dd_pct'], C['closed_trade_only_ref'][k], C['buy_hold_ref'][k]])
table(["Run", "Max DD % (main)", "Peak", "Trough", "Max DD % (pure P marking, no cost)",
       "Ref: DD % on closed trades only", "Ref: buy-and-hold DD % (P)"], rows)
p("No book-rule position was open at the end of any period or of the continuous run, so including or excluding an "
  "open position makes no difference here.")
p()

# ---------------- D
D = o["D"]
p("## D. Variants (otherwise like the book rule)")
p()
p("- D1: RSI2(t)+RSI2(t-1)+RSI2(t-2) < 90, no 200-day filter, exit first later close with P > SMA5.")
p("- D2: RSI5(t) < 30, no 200-day filter, exit at the close 10 trading days after entry.")
p("- D3: RSI4(t)+RSI4(t-1)+RSI4(t-2) < 105, P > SMA200, exit first later close with RSI2 > 75.")
p("- D4: RSI7(t) < 35, no 200-day filter, exit at the close 5 trading days after entry.")
p()
for rule in ("D1", "D2", "D3", "D4"):
    p(f"### {rule}")
    p()
    rows = []
    for k in PER:
        d = D[rule][k]
        rows.append([k, d['trades'], d['win_pct'], d['mean_pct'], d['median_pct'], d['worst_pct'], d['worst_entry'],
                     d['worst_exit'], d['compound_pct'], d['E'], d['n_signal_days'], d['ignored_holding'],
                     d['ignored_exit_day'], d['open_at_end']])
    table(["Period", "Trades", "% win", "Mean %", "Median %", "Worst %", "Worst entry", "Worst exit", "Compounded %",
           "E", "Signal days", "Ign. (open)", "Ign. (exit day)", "Open at end (dropped)"], rows)
p("### D1-D4: worst single trade, continuous run 2016-01-01..2026-07-09")
p()
rows = []
for rule in ("D1", "D2", "D3", "D4"):
    d = D[rule]["2016-2026"]
    rows.append([rule, d['worst_pct'], d['worst_entry'], d['worst_exit'], d['trades'], d['mean_pct'], d['E'],
                 d['open_at_end']])
table(["Variant", "Worst %", "Entry", "Exit", "Trades 2016-2026", "Mean % 2016-2026", "E 2016-2026",
       "Open at end"], rows)

# ---------------- E
p("## E. SPY total return, dividends reinvested (P series: reinvested at the ex-date close)")
p()
table(["From close", "To close", "Total return %", "Price-only %", "Dividends in window ($/share)",
       "Annualised % (calendar days / 365.25)"],
      [[e['from'], e['to'], e['total_return_pct'], e['price_only_pct'], e['dividends_sum'], e['cagr_pct']]
       for e in o["E"]])

# ---------------- F
F = o["F"]
p("## F. Sensitivity of A (P3, P4)")
p()
rows = []
for lab, name in (("classic_rsi_seed", "(i) classic RSI seed"), ("unadjusted_close_signals", "(ii) signals on unadjusted closes")):
    for k in ("P3", "P4"):
        b = A[k]
        v = F[lab][k]
        rows.append([name, k, v['trades'], v['trades'] - b['trades'], v['win_pct'], v['win_pct'] - b['win_pct'],
                     v['mean_pct'], v['mean_pct'] - b['mean_pct'], v['median_pct'], v['median_pct'] - b['median_pct'],
                     v['worst_pct'], v['compound_pct'], v['compound_pct'] - b['compound_pct'], v['E'], v['E'] - b['E']])
table(["Variant", "Period", "Trades", "chg", "% win", "chg", "Mean %", "chg", "Median %", "chg", "Worst %",
       "Compounded %", "chg", "E", "chg"], rows)
p("(i) gives exactly zero change. For n = 2 the two seedings are mathematically identical: ewm with alpha = 1/2 "
  "seeded on the first move gives, after the second move, 0.5 x up1 + 0.5 x up2, which is the simple average of the "
  "first two moves, and both then follow the same recursion. Max |RSI2 classic - RSI2 ewm| over the whole history = "
  f"{F['rsi2_classic_vs_ewm_maxabs_from_1994']}. For RSI4/5/7 the seeds differ in the first rows "
  f"(max abs in the first 60 rows: {json.dumps(F['rsiN_classic_vs_ewm_maxabs_first_60_rows'])}) but the difference "
  f"has decayed to {json.dumps(F['rsiN_classic_vs_ewm_maxabs_from_1994'])} by 1994, so D1-D4 are unchanged too. "
  "A seeding effect can only appear if RSI is restarted near the period (see G, 'indicators restart each period').")
p()
p("(ii) RSI, SMA5 and SMA200 all on the unadjusted close (entry/exit tests too); m for E still on P.")
p()

# ---------------- G
p("## G. Look-ahead, off-by-one and convention checks")
p()
p("### G1. Look-ahead test of this pipeline (truncation)")
p()
p("The data were cut at 2008-10-10, 2020-03-16, 2024-08-05 and 2026-04-01 and everything recomputed. P, RSI2/4/5/7 "
  "and SMA200 before the cut were bit-identical to the full-data run (max abs difference 0.0), signals of the book "
  "rule and D1-D4 matched on every day, and every trade closed before the cut was identical. Nothing in the rule as "
  "written reads the future: all indicators are trailing, m ends on the entry day, and the trade return only uses "
  "dividends with ex-date after the entry day.")
p()
rows = []
for cut, r in cz.items():
    rows.append([cut, r['rows'], r['P_maxabs'], r['rsi2_maxabs'], r['sma200_maxabs'],
                 sum(r[f'{x}_signal_mismatch'] for x in ('book', 'D1', 'D2', 'D3', 'D4')),
                 all(r[f'{x}_trades_equal_before_cut'] for x in ('book', 'D1', 'D2', 'D3', 'D4'))])
table(["Cut", "Rows", "P max abs diff", "RSI2 max abs diff", "SMA200 max abs diff", "Signal mismatches (5 rules)",
       "Trades equal before cut"], rows)
p("One property of the definition itself: the signal needs day t's close and the trade is filled at that same close "
  "(same-bar execution). This is an idealisation, not a coding bug; see 'entry next open' below for its cost.")
p()

p("### G2. Book-rule conventions: change versus A")
p()
G = o["G"]
labels = [
    ("entry_next_open", "Entry at next day's open (exit rule unchanged; an ex-date on the entry day is not collected)"),
    ("whole_signal_lagged_entry_next_close", "Whole signal lagged one day = buy at the next day's close"),
    ("held_days_inclusive_plus1", "Days held counted inclusively (exit - entry + 1) in E"),
    ("m_window_ends_day_before_entry", "m window ends the day before entry (r[t-252..t-1])"),
    ("m_on_251_returns", "m on 251 returns (252 prices) instead of 252 returns"),
    ("m_from_unadjusted_close_returns", "m from unadjusted close returns instead of P"),
    ("div_window_incl_entry_day", "Dividend window [entry, exit] (wrongly collects an entry-day ex-date)"),
    ("no_dividends_in_trade_return", "No dividends in the trade return"),
    ("trade_return_on_P", "Trade return from P ratio minus cost (instead of actual prices + dividends)"),
    ("indicators_restart_each_period", "Indicators recomputed from each period's first day (SMA200/RSI warm-up inside the period)"),
    ("rsi_lagged_one_day", "Off-by-one: RSI2(t-1)+RSI2(t-2) < 35 (SMA200 test still on day t)"),
    ("single_day_rsi2_lt_17.5", "RSI2(t) < 17.5 alone instead of the two-day sum < 35"),
    ("sma200_ge", "P >= SMA200 instead of >"),
    ("exit_checked_on_entry_day", "Exit test also run on the entry day"),
    ("buy_allowed_on_exit_day", "New buy allowed on an exit day"),
    ("open_closed_at_period_end", "Open position at period end closed at the last close instead of dropped"),
]
rows = []
for lab, desc in labels:
    for k in PER:
        v = G[lab][k]
        b = A[k]
        rows.append([desc if k == "P1" else "", k, v['trades'], v['trades'] - b['trades'], v['mean_pct'],
                     v['mean_pct'] - b['mean_pct'], v['worst_pct'], v['compound_pct'], v['compound_pct'] - b['compound_pct'],
                     v['E'], v['E'] - b['E']])
table(["Variant", "Period", "Trades", "chg", "Mean %", "chg", "Worst %", "Compounded %", "chg", "E", "chg"], rows)
p("Signal days on which P > SMA5 already holds (would become zero-day trades if the exit were tested on the entry "
  "day): " + json.dumps(G["count_signal_days_with_P_gt_SMA5_same_day"]) + ".")
p()

p("### G3. D-variant conventions (the 'no buy on exit day' rule and the hold length matter here)")
p()
DS = o["D_sens"]
rows = []
for lab, desc in (("D1_buy_on_exit_day", "D1, buy allowed on exit day"),
                  ("D2_buy_on_exit_day", "D2, buy allowed on exit day"),
                  ("D3_buy_on_exit_day", "D3, buy allowed on exit day"),
                  ("D4_buy_on_exit_day", "D4, buy allowed on exit day"),
                  ("D2_hold_9", "D2, exit 9 days after entry"),
                  ("D2_hold_11", "D2, exit 11 days after entry"),
                  ("D4_hold_4", "D4, exit 4 days after entry"),
                  ("D4_hold_6", "D4, exit 6 days after entry"),
                  ("D1_unadjusted_close_signals", "D1, signals on unadjusted closes"),
                  ("D2_unadjusted_close_signals", "D2, signals on unadjusted closes"),
                  ("D3_unadjusted_close_signals", "D3, signals on unadjusted closes"),
                  ("D4_unadjusted_close_signals", "D4, signals on unadjusted closes")):
    rule = lab[:2]
    for k in PER + ["2016-2026"]:
        v = DS[lab][k]
        b = D[rule][k]
        rows.append([desc if k == "P1" else "", k, v['trades'], v['trades'] - b['trades'], v['mean_pct'],
                     v['worst_pct'], v['E'], v['E'] - b['E']])
table(["Variant", "Period", "Trades", "chg", "Mean %", "Worst %", "E", "chg E"], rows)

p("### G4. Data checks")
p()
dc = o["data_checks"]
p(f"- Files: Yahoo {dc['yahoo_file']['rows']} rows {dc['yahoo_file']['first']}..{dc['yahoo_file']['last']}; "
  f"ext {dc['ext_file']['rows']} rows {dc['ext_file']['first']}..{dc['ext_file']['last']} "
  f"({dc['ext_rows_after_END_excluded']} rows after 2026-07-09 excluded). Duplicate dates: "
  f"{dc['yahoo_file']['duplicate_dates']} / {dc['ext_file']['duplicate_dates']}; out-of-order dates: "
  f"{dc['yahoo_file']['non_monotonic']} / {dc['ext_file']['non_monotonic']}; NaN cells: "
  f"{dc['yahoo_file']['nan_cells']} / {dc['ext_file']['nan_cells']}; non-positive prices: 0 / 0; "
  f"high/low inconsistent with open/close: {len(dc['ohlc_inconsistent'])}; zero-volume rows: 0.")
p(f"- Calendar: the {dc['n_rows_used']} stitched rows match, date for date, a NYSE calendar built from the holiday "
  f"rules plus the special closures (1994-04-27, 2001-09-11..14, 2004-06-11, 2007-01-02, 2012-10-29/30, 2018-12-05, "
  f"2025-01-09): {len(dc['expected_trading_days_missing'])} expected days missing, "
  f"{len(dc['unexpected_dates_present'])} unexpected dates. Calendar gaps over 4 days: "
  + "; ".join(f"{a} -> {b} ({n} d)" for a, b, n in dc['calendar_gaps_gt_4_days']) + " (all genuine closures).")
p(f"- Opens equal to the previous close: Yahoo {dc['open_eq_prev_close_total']['yahoo']} rows, ext "
  f"{dc['open_eq_prev_close_total']['ext']} rows. Yahoo ones cluster in 1993-1997 (per year: "
  + ", ".join(f"{y}: {dc['by_year'][y]['open_eq_prev_close']}" for y in ('1993', '1994', '1995', '1996', '1997'))
  + "); 24 of the 29 ext ones fall between 2015-12-04 and 2017-10-03 ("
  + ", ".join(dc['open_eq_prev_close_dates_ext']) + "). Likely stale or filled opens; they matter only for the "
  "next-open entry convention, not for the close-to-close rule.")
p(f"- Price grid: 1993-2000 closes lie exactly on the 1/64 grid "
  f"({dc['price_grid']['yahoo_1993_2000_close_on_1/64_grid_exact']:.4f} share). From 2002 the prices are float32 "
  f"images of 2-decimal prices (e.g. 208.72000122070312): max deviation from 2 decimals "
  f"{dc['price_grid']['max_abs_dev_from_2dp_ext_all_OHLC']:.3e} (ext OHLC), "
  f"{dc['price_grid']['max_abs_dev_from_2dp_yahoo2002plus_close']:.3e} (Yahoo closes); negligible.")
sm = dc['seam']
p(f"- 2014/2015 seam: Yahoo last row 2014-12-31 O/H/L/C {sm['yahoo_last']['open']:.2f}/{sm['yahoo_last']['high']:.2f}/"
  f"{sm['yahoo_last']['low']:.2f}/{sm['yahoo_last']['close']:.2f}; ext first row {sm['ext_first']['date']} "
  f"{sm['ext_first']['open']:.2f}/{sm['ext_first']['high']:.2f}/{sm['ext_first']['low']:.2f}/"
  f"{sm['ext_first']['close']:.2f}; close-to-close {sm['close_to_close_pct']:.4f}%. No overlap (ext rows before 2015: "
  f"{sm['ext_rows_before_2015']}, Yahoo rows after 2014: {sm['yahoo_rows_after_2014']}), no missing or duplicated day, "
  "same float32 storage on both sides. No level break. Dividend precision changes at the seam (Yahoo 3 decimals, "
  "SSGA 6 decimals); rounding the 2015+ dividends to 3 decimals moves P3 E by "
  f"{ds['divs_rounded_3dp']['P3']['E'] - ds['base']['P3']['E']:.2e} and P4 E by "
  f"{ds['divs_rounded_3dp']['P4']['E'] - ds['base']['P4']['E']:.2e}.")
p(f"- Dividends: {dc['dividends']['n']} rows, no duplicates, every ex-date is a trading day (the next-trading-day "
  "rule never triggers). 2004 has 5 dividends: 2004-11-15 0.351 is an extra (special) distribution in the Yahoo list "
  "(timing matches Microsoft's special dividend; not verified against SSGA). Dropping it changes P1 E from "
  f"{ds['base']['P1']['E']:.6f} to {ds['no_2004-11-15_special_div']['P1']['E']:.6f}, trades and returns unchanged. "
  "The 2015-2026 ex-dates are the third Friday of Mar/Jun/Sep/Dec, or the Thursday before when that Friday is a "
  "holiday (2026-06-18).")
eg = dc["exdate_open_gap_over_div"]
p("- Ex-date sanity: mean (open - previous close) / dividend on ex-dates = "
  f"{eg['yahoo_1993_2014']['mean_gap/div_on_ex_date']:.3f} (1993-2014, n={eg['yahoo_1993_2014']['n']}) and "
  f"{eg['ext_2015_2026']['mean_gap/div_on_ex_date']:.3f} (2015-2026, n={eg['ext_2015_2026']['n']}); on the day "
  f"before / after: {eg['yahoo_1993_2014']['mean_gap/div_day_before (placebo)']:.3f} / "
  f"{eg['yahoo_1993_2014']['mean_gap/div_day_after (placebo)']:.3f} and "
  f"{eg['ext_2015_2026']['mean_gap/div_day_before (placebo)']:.3f} / "
  f"{eg['ext_2015_2026']['mean_gap/div_day_after (placebo)']:.3f}. The drop shows on the listed day, so the ex-dates "
  "are not shifted (noisy test).")
p("- The ext file runs to 2026-11-20 but the dividend files stop at 2026-06-18. A run that missed the 2026-07-09 cut "
  f"would give P4 = {ds['P4_to_2026-11-20 (no divs after 07-09 in files)']['P4']['trades']} trades, E "
  f"{ds['P4_to_2026-11-20 (no divs after 07-09 in files)']['P4']['E']:.4f} (and would miss the September 2026 "
  "ex-date).")
p("- 62 days have a close equal to the previous close (41 of them before 2001, on the 1/64 grid); RSI handles them "
  "(both moves zero).")
p()

p("### G5. What changes the answer noticeably (summary)")
p()
g = G
p(f"1. Days held in E. Counting the entry day (exit - entry + 1) changes E by "
  f"{g['held_days_inclusive_plus1']['P1']['E'] - A['P1']['E']:.4f} / {g['held_days_inclusive_plus1']['P2']['E'] - A['P2']['E']:.4f} / "
  f"{g['held_days_inclusive_plus1']['P3']['E'] - A['P3']['E']:.4f} / {g['held_days_inclusive_plus1']['P4']['E'] - A['P4']['E']:.4f} "
  "(P1..P4). The definition says 'trading days held'; I used exit row - entry row.")
p(f"2. Fill price. Buying at the next open instead of the signal close changes E by "
  f"{g['entry_next_open']['P1']['E'] - A['P1']['E']:.4f} / {g['entry_next_open']['P2']['E'] - A['P2']['E']:.4f} / "
  f"{g['entry_next_open']['P3']['E'] - A['P3']['E']:.4f} / {g['entry_next_open']['P4']['E'] - A['P4']['E']:.4f}; "
  "buying at the next close instead raises it in P1, P2, P4 and is about flat in P3.")
p(f"3. Indicator warm-up. If indicators are restarted at each period start, the first 199 rows of each period "
  f"have no SMA200, so P4 drops from {A['P4']['trades']} to {g['indicators_restart_each_period']['P4']['trades']} "
  f"trades and E from {A['P4']['E']:.4f} to {g['indicators_restart_each_period']['P4']['E']:.4f} "
  f"(P1 {A['P1']['trades']} -> {g['indicators_restart_each_period']['P1']['trades']}, "
  f"P3 {A['P3']['trades']} -> {g['indicators_restart_each_period']['P3']['trades']}; P2 is unchanged because "
  "the market was below its 200-day average for most of 2008).")
p(f"4. Off-by-one on RSI (using t-1 and t-2) changes trade counts and moves E by up to "
  f"{max(abs(g['rsi_lagged_one_day'][k]['E'] - A[k]['E']) for k in PER):.4f}.")
p(f"5. m on unadjusted closes changes E by {g['m_from_unadjusted_close_returns']['P3']['E'] - A['P3']['E']:+.4f} (P3) "
  f"and {g['m_from_unadjusted_close_returns']['P4']['E'] - A['P4']['E']:+.4f} (P4); m ending the day before entry "
  f"changes it by {g['m_window_ends_day_before_entry']['P3']['E'] - A['P3']['E']:+.4f} (P3).")
p(f"6. Dividends: leaving them out of the trade return changes E by "
  f"{g['no_dividends_in_trade_return']['P4']['E'] - A['P4']['E']:+.4f} in P4; collecting an entry-day ex-date "
  f"(window [entry, exit], a bug) changes it by {g['div_window_incl_entry_day']['P3']['E'] - A['P3']['E']:+.4f} in P3.")
p(f"7. For D1-D4 the 'no new buy on an exit day' rule is material (it blocks 3-31 signal days per period), most of "
  f"all for D4: D4 2016-2026 E is "
  f"{D['D4']['2016-2026']['E']:.4f} with it and {DS['D4_buy_on_exit_day']['2016-2026']['E']:.4f} without it "
  f"(D4 P3: {D['D4']['P3']['E']:.4f} vs {DS['D4_buy_on_exit_day']['P3']['E']:.4f}). A one-day change in the hold "
  f"moves D4 P3 E to {DS['D4_hold_4']['P3']['E']:.4f} (4 days) or {DS['D4_hold_6']['P3']['E']:.4f} (6 days), and "
  f"D2 P3 E from {D['D2']['P3']['E']:.4f} to {DS['D2_hold_9']['P3']['E']:.4f} (9) or "
  f"{DS['D2_hold_11']['P3']['E']:.4f} (11). The book rule itself is immune to this rule: no signal day ever "
  "coincides with an exit day.")
p("8. No effect on the book rule: RSI seeding (exactly 0), > vs >= SMA200, exit tested on the entry day (no signal "
  "day has P > SMA5), buy allowed on an exit day, open positions at period ends (none), years convention "
  f"(at most {max(abs(A[k]['E'] - A[k]['E_nominal_years']) for k in PER):.4f}), trade return computed from P "
  f"(at most {max(abs(g['trade_return_on_P'][k]['E'] - A[k]['E']) for k in PER):.4f}).")
p(f"9. Drawdown measured on closed trades only understates the daily-marked figure: P2 "
  f"{C['closed_trade_only_ref']['P2']:.4f} vs {C['P2']['main']['max_dd_pct']:.4f}, P3 "
  f"{C['closed_trade_only_ref']['P3']:.4f} vs {C['P3']['main']['max_dd_pct']:.4f}, P1 "
  f"{C['closed_trade_only_ref']['P1']:.4f} vs {C['P1']['main']['max_dd_pct']:.4f}.")
p()

# ---------------- H
H = json.loads((BASE / "verify_event_engine.json").read_text())
HM = H["main"]
RUNS = PER + ["2016-2026"]
p("## H. Event engine: BOOK, V1, V2, V3")
p()
p("Script `verify_event_engine.py`; numbers in `verify_event_engine.json`; trade lists `trades_H_<line>_<run>.csv`. "
  "Account = 1.0 on each run's first trading day; in a trade it is marked at each close between entry and exit as "
  "base x (1 + w x (P[t]/P[entry] - 1)); on the exit day it is booked at base x (1 + w x trade return); flat "
  "otherwise. Largest drop = max of 1 - account / running peak over those values. CAGR = final^(1/years) - 1, years "
  "as in A. Trades still open at a run's end are dropped (there were none in any line or run).")
p()
p("- BOOK: the book rule, w = 1.")
p("- V1: stop at the signal day's adjusted low - ATR14, vol-target size w = min(1, 0.20 / (20-day std of P returns "
  "x sqrt 252)), skip a signal day on which P fell 4% or more.")
p("- V2: the same stop and skip as V1, but w = 1 if the previous trading day's VIX close is below 25, else 0.5.")
p("- V3: V1 with the skip at a 2% fall.")
p()
rows = []
for ln in ("BOOK", "V1", "V2", "V3"):
    for rk in RUNS:
        s = HM[ln][rk]
        rows.append([ln if rk == "P1" else "", rk, s['trades'], s['cagr_pct'], s['max_drop_pct'], s['cagr_over_drop'],
                     s['stop_exits'], s['worst_w_ret_pct'], s['worst_w'], s['worst_ret_pct'],
                     f"{s['worst_entry']} -> {s['worst_exit']}", s['worst_exit_type'], s['skipped_signals'],
                     s['mean_w'], s['final']])
table(["Line", "Run", "Trades", "CAGR %", "Largest drop %", "CAGR / drop", "Stop exits", "Worst w x return %",
       "w", "Return %", "Worst trade", "Exit type", "Signals skipped", "Mean w", "Final account"], rows)
p("Exit type: `sma5` = normal exit at the close; `stop_level` = filled at the stop level; `stop_open` = the open was "
  "already at or below the stop, filled at the open. Stop exits filled at the open: "
  + "; ".join(f"{ln} " + ", ".join(f"{rk} {HM[ln][rk]['stop_exits_at_open_gap']}" for rk in RUNS)
              for ln in ("V1", "V2", "V3")) + ".")
p()
p("BOOK reproduces section C exactly (largest drop 7.2473 / 14.6079 / 8.2829 / 2.8872 / 8.2829), and its final "
  "account equals 1 + the compounded return in A and B.")
p()
p("### H1. Conventions I had to choose")
p()
p("- ATR14 is the simple mean of the 14 true ranges ending ON the signal day (the signal day's own range included). "
  "True range on row t uses the adjusted close of row t-1 (= P[t-1]).")
p("- The 20-day std of P returns uses the sample formula (ddof = 1): the 20 returns r[t-19..t], including the signal "
  "day's own return.")
p("- The stop is fixed at entry in adjusted (P) units. Each later day it is compared with that day's adjusted low "
  "(actual low x P/close of that day); the fill min(adjusted open, stop) is converted back with that day's P/close. "
  "Dividends with an ex-date after the entry day up to and including the stop day are added to the fill, as in the "
  "book rule. The stop is checked before the SMA5 exit, from the day after entry; it is never checked on the entry "
  "day.")
p("- The skip is tested only when no position is open (signals while holding are ignored anyway). A skipped day is "
  "simply not bought; the next signal day can be taken.")
p("- VIX: for a signal on SPY row t, I use the VIX close dated SPY row t-1, or the last VIX close before that date if "
  f"the file has no row for it. File {H['vix']['file_first']}..{H['vix']['file_last']}, {H['vix']['rows']} rows, no "
  "duplicate dates or missing closes, so it covers the whole span. SPY trading days with no VIX row (carried forward): "
  + ", ".join(H['vix']['spy_days_without_same_day_vix_1994_2026_07_09'])
  + f". The file also has {len(H['vix']['vix_days_not_spy_days_1994_2026_07_09'])} rows on days the NYSE was "
  "closed: 2004-06-11, 2025-01-09, and from 2022-05-30 on, MLK Day, Presidents' Day, Memorial Day, Juneteenth, "
  "Independence Day, Labor Day and Thanksgiving (but not Good Friday, Christmas or New Year's Day). They are never "
  "used, because the lookup is by SPY date. V2 entries at w = 0.5: "
  + ", ".join(f"{rk} {H['v2_w_counts'][rk]['w=0.5']} of {H['v2_w_counts'][rk]['w=0.5'] + H['v2_w_counts'][rk]['w=1']}" for rk in RUNS) + ".")
p("- Account path: on an exit day only the booking enters the path (no separate close mark for that day). Days "
  "before entry and after exit keep the last booked value.")
p()
p("### H2. Effect of those choices")
p()
rows = []
for lab, desc in (("sens_atr_ends_day_before_signal", "ATR14 ending the day before the signal day"),
                  ("sens_ddof0", "Population std (ddof = 0) for the vol size"),
                  ("sens_exit_close_mark", "Exit day also marked at the close before booking")):
    for ln, rr in H[lab].items():
        for rk in RUNS:
            s = rr[rk]
            b = HM[ln][rk]
            rows.append([desc if (ln == list(H[lab].keys())[0] and rk == "P1") else "", ln, rk, s['trades'],
                         s['cagr_pct'], s['cagr_pct'] - b['cagr_pct'], s['max_drop_pct'],
                         s['max_drop_pct'] - b['max_drop_pct'], s['stop_exits']])
table(["Convention", "Line", "Run", "Trades", "CAGR %", "chg", "Largest drop %", "chg", "Stop exits"], rows)
p("Notes:")
p("- The 4% skip never fires. Between 1994 and 2026-07-09 only 2 book signal days had a P fall of 4% or more, and "
  "both came while V1/V2 already held a position. So V1 is in effect stop + vol size, and V2 is stop + VIX size. "
  "The 2% skip (V3) removes 9 / 6 / 8 / 1 signals (P1..P4) and 9 in the continuous run.")
p("- The vol-target size is almost always 1: the 20-day annualised vol of P is below 20% on most signal days (mean w "
  "0.988-1.000).")
p("- The stop cuts the worst trade: P2 worst w x return -10.1677% (BOOK) becomes -3.0700% (V1). It also raises the "
  "number of trades, because stopped-out positions free the account earlier. CAGR is lower than BOOK in P1, P3 and "
  "P4 for every line, and higher in P2.")
p("- The ATR window choice moves V1-V3 P1 by -0.46 to -0.48 CAGR points and +2.1 to +4.1 drop points. In the other "
  "runs it raises CAGR by 0.03-0.29 and lowers the drop by 0.02-0.23.")
p("- CAGR is also lower than BOOK in the continuous 2016-2026 run for every line.")
p("- Stale opens (open = previous close) occur on 1 stop-exit day in P1 and 1 in P3 for V1-V3. There the fill uses "
  "that open only if it is at or below the stop.")
p()

(BASE / "VERIFY_REPORT.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
