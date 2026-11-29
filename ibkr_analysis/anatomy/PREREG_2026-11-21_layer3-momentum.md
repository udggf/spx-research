# PREREG - Layer 3 (momentum), written 21 Nov 2026 BEFORE any run. Status: DRAFT, awaiting owner "go".

Source of the rules: Gemini Deep Research prompt 1 (research\GEMINI_2026-11-21_prompt1_momentum-breakouts.md), rules 1 and 2,
which cite Baltussen et al. 2021, Gao et al. 2018, Rosa 2022, Zhang & Hua 2024 (rule 1) and Zarattini, Aziz & Barbon 2024
(rule 2). Independent replication of rule 2 (PazSheimy/spy-intraday-momentum-oos, README checked 21 Nov): in-sample 2015-24
Sharpe 1.34, out of sample May 2024 - Mar 2026 Sharpe 0.39 (with 2% vol target, up to 4x leverage). So rule 2 is EXPECTED to
be weak after May 2024; the test is whether anything is left at 1x, not whether it reaches the paper's numbers.

## Instrument and costs (Layer 5 finding: small moves go on linear instruments, not 0DTE options)
- SPY shares, 1x notional, no leverage. Cost per side $0.0035/share commission + $0.001/share slippage (the replication's);
  reported again at 2x that cost (stress) and at an MES-like 0.71 bp round trip.
- Results in bp of notional per trading day (days with no trade count as 0), and per trade.

## Data and periods (no other periods may be added after seeing results)
- SPY 1-minute RTH bars 2022-01-03 .. 2025-10-31 (the Layer 1-2 dataset) + SPY minute mids Nov 2025 - Jul 2026
  (spy_bt\data, pre-seal days only; nothing on or after 2026-07-10).
- Half-days excluded. Daily VIX from ctx\VIX_History.csv (prior close only).
- DESIGN = 2022-23 (any choice is made here only). CONFIRM = Jan 2024 - Oct 2025. THIRD LOOK = Nov 2025 - Jul 2026
  (reported, not used to choose).

## Test A - late-session momentum (Gemini rule 1)
At 15:30 ET: r_ROD = P(15:30)/P(prior 16:00) - 1; r12 = P(15:30)/P(15:00) - 1; sigma20 = std of the prior 20 daily
close-to-close returns. Trade if |r_ROD| >= k * sigma20 AND sign(r_ROD) = sign(r12) AND filter F. Direction = sign(r_ROD).
Enter at the 15:31 bar open, exit at the 15:59 bar close. Catastrophe stop 1.5x the trailing 20-day std of the last-30-min
return (checked on 1-min closes).
- Grid chosen on DESIGN only: k in {0.50, 0.75, 1.00, 1.25} x F in {none, volume to 15:30 >= its 20-day median,
  prior VIX > its 60-day median} = 12 variants. Pick the best day-level net mean on 2022-23; with 12 tries the pick must
  also have DESIGN t >= 2.6 (Bonferroni-style for 12), otherwise Test A stops at DESIGN.
- Baselines on the same days: always long 15:31-15:59 (drift), and random direction (1,000 draws) for the same trade days.

## Test B - Noise Area + VWAP trailing stop (Gemini rule 2, exactly as published, no tuning)
sigma(HH:MM) = mean over the prior 14 days of |Close(HH:MM)/Open(9:30) - 1|. UB = max(Open, prior Close) x (1 + sigma);
LB = min(Open, prior Close) x (1 - sigma). Decisions at the 30-minute marks (10:00, 10:30, ... 15:30) as in the paper:
long if close > UB, short if close < LB; exit long if close < max(UB, VWAP), exit short if close > min(LB, VWAP), checked
at the same marks; flat at 15:59. 1x notional. No parameter is chosen, so no grid penalty. 1-minute and 5-minute
cadences are reported as information only (not eligible to be picked).
- Baselines: buy-and-hold SPY intraday (open to close) and random direction on the same entry times.

## Pass / fail (per test)
PASS only if all hold: net mean > 0 in DESIGN and CONFIRM; CONFIRM day-level t >= 2.0 (one-sided p ~ 0.025); beats both
baselines in CONFIRM; still > 0 at 2x cost in CONFIRM. THIRD LOOK is reported and must not be negative beyond -1 standard
error, or the result is flagged as decaying. Also reported: win rate, profit factor, max drawdown, trades per month,
each year separately, and the result without the 2 best days.
A PASS is a candidate for paper trading only, never live; live is the owner's switch.

## Not in this test (later layers)
Gamma overlay (Layer 1b did not confirm a gamma effect on 2022-25), ORB + PDH + RVOL (lowest evidence), vol-targeting
and leverage (risk governor layer), exits other than the published ones (exit layer).

## Clarifications written before the run (owner "go", 21 Nov 2026)
- Status: APPROVED by owner ("go continue all approval granted").
- Data file: D:\0dte\colab_kit\spx_all_1m_0to30dte_2022_2025.parquet (SPY 1-min OHLCV, 2022-01-03..2025-10-31).
  Third look: spy_bt\data\spy_YYYY-MM-DD.csv (last bid/ask inside each minute, 3 Nov 2025 - 9 Jul 2026), contiguous
  with the parquet, so lookbacks run across the join. Third look has NO volume: Test A's volume filter cannot be
  computed there (reported as n/a), and Test B uses the time-weighted mid instead of VWAP there (flagged). Open(9:30)
  and prior close in the third look come from ext\spy_daily.csv (unadjusted Yahoo daily). Third look is also priced
  at the real quotes (buy at ask, sell at bid, plus $0.0035/share commission) beside the mid + model cost figure.
- Prior close and sigma20 (Test A) come from ext\spy_daily.csv in every period. Half days (no 15:59 bar) excluded and
  skipped in lookbacks. Bar index m = minutes after midnight NY; "close at 15:30" = close of bar 929.
- Test A entry = open of bar 931, exit = close of bar 959 (third look: quote at minute 930 / 959).
- Test B: P in VWAP = (H+L+C)/3. At each mark the exit is checked first, then (if flat) the entry, so a same-mark
  reversal is allowed. Fills at the next bar's open (third look: the quote at the mark minute).
- "Beats random" = actual CONFIRM mean above the 95th percentile of 1,000 random-direction means (same trades, same
  times). "Beats always-long / buy-and-hold" = actual CONFIRM day-level mean above the baseline's day-level mean.
- t = day-level mean / sd x sqrt(days), all eligible days in the period, no-trade days = 0.
