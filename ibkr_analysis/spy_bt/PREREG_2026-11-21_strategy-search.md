# Pre-registration: search for a profitable version of the owner's strategy family (21 Nov 2026, before any result)

Owner 21 Nov 2026: "I want to optimise my strategy profit on backtest before 15 December".
Data: SPY 1-minute OHLC 2022-01-03 .. 2025-10-31 with real 0 DTE SPY option outcomes (last-trade prices, $1.16 / contract
round-trip commission) for 5 / 20 / 60-minute holds; then 2025-11 .. 2026-07 real bid / ask for survivors.

## Search space (2,592 versions, all logged in search_registry.csv)
- Bar size 5 / 15 / 30 min. Bollinger n 14 / 20 / 30, k 1.5 / 2.0 / 2.5. RSI period 6 / 14 with thresholds (80, 25) or (70, 30).
- NEW0 filter on / off (中线 > 80 for the top signal, < 20 for the bottom). Hourly RSI confirmation on / off (same period
  and thresholds on 1-hour bars).
- Mode: FADE the extreme (owner's way: overbought -> put) or FOLLOW it (overbought -> call).
- Hold: 5 min (time exit) / 20 min (+25% / -20%) / 60 min (+50% / -25%).
- Fixed for all: signal fires when the condition becomes true, bar ends 10:00-15:00 NY, entry one minute after the bar
  closes, one position at a time, max 2 a day, none after a loss; per contract; MINUS $2 a contract round trip for the
  bid / ask spread (the outcomes are last-trade prices).

## Gates
1. Design years 2022-01-03 .. 2023-12-29: candidates need >= 60 trades and mean > 0 after the spread charge; then a White
   reality check over ALL 2,592 versions (daily P&L, 2,000 bootstraps): keep p <= 0.10. Deflated Sharpe reported beside.
   **If no version passes the reality check, stop: the validation years are not opened.**
2. Validation 2024-01-02 .. 2025-10-31, opened once for at most the 10 best survivors (by design t): pass if mean > 0
   after the spread charge and Benjamini-Hochberg at 10% on the one-sided day-level t p-values.
3. Survivors: checked on 2025-11 .. 2026-07 real bid / ask (reported), then frozen for paper trading before 15 Dec.
Any change to these gates after a result is a documented deviation and needs the owner's word.

## RESULT (21 Nov 2026; strategy_search_report.txt, all 2,592 versions in search_registry.csv)
**GATE 1 STOP.** Design years 2022-23: 1,336 versions had >= 60 trades; only 17 were positive after the $2 spread charge;
the best day-level t was 0.88 (30-min bars, fade, NEW0 + hourly confirmation, 60-min hold: +$4.30 a contract a trade on 92
trades). No version passed the reality check (all p = 1.0); best daily Sharpe 0.086 vs 0.232 expected from luck alone.
The validation years 2024-25 were NOT opened and remain unused.

## Round 2 (owner 21 Nov: "keep optimising ... based on the current strategy and more restraint for entry"), before results
Base (owner's style): 15 / 30-min bars; Bollinger (20, 2.0) or (14, 1.5); RSI(6) 80 / 25; NEW0 on; hourly RSI on / off;
FADE only; hold 20 / 60 min (16 bases). Entry constraints added (108 combinations per base, 1,728 versions):
- trigger: at the extreme (as before) or RE-ENTRY (the bar closes back inside the band after a bar outside it);
- dealer gamma: any / prior-day GEX > 3.5 (strong positive gamma) / <= 3.5;
- VIX: any / prior-day VIX < 20 / >= 20;
- range day: any / only while SPY is within 0.5% of the day's open;
- time: 10:00-15:00 / 10:00-12:00 / 13:00-15:00 NY.
Same costs and gates. The reality check is run over ALL versions of rounds 1 and 2 together (4,320 trials), so the bar
rises with every round. Validation 2024-25 still opened only if something passes; otherwise stop again.

## Round 2 RESULT (21 Nov 2026; strategy_search_r2_report.txt, search_registry_r2.csv)
**GATE 1 STOP again.** 4,320 versions in total; 1,442 with >= 60 trades; 25 positive after the spread charge. Best day-level
t 0.92 (15-min, re-entry trigger, VIX < 20, 60-min hold: +$4.41 a contract a trade on 66 trades). No version passed the
reality check (all p = 1.0); best daily Sharpe 0.091 vs 0.237 expected from luck alone. Validation 2024-25 still unopened.
Pattern across both rounds: the least-bad versions are all "fade on 15 / 30-min bars, hold 60 minutes" at about +$3-5 a
contract a trade with t 0.6-0.9 - one weak idea seen many times, not several independent edges.
