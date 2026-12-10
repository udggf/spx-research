# PREREG: does M3 TWAP-Rev work under the new rule? (9 Dec 2026, 10:15 AEST, Claude) - before any number

**Owner, 9 Dec:** "M3 twap do they work under new rule" ... "Gi" (go). Not the candle-shape M3-5m model; this is the other session's 15-minute paper
book `m3_rev` (twap_rev_paper.py, PREREG_2026-11-23_m3-twap-rev-forward.md in crypto_touch/docs). It stopped trading on 4 Dec: its rules check refuses
the new market wording. Forward under the OLD rule (start = 60-s TWAP before the open, end = one price): 66 trades, 58% won, +$53 on $2,700 (+2%).

## The signal (unchanged, from compute_signals in twap_rev_paper.py; Binance mids from 1-second files instead of 1-minute kline opens / closes)
- Last 15-minute bar before the open: r14m = log(open of its last minute / close of the bar before); r1m = log(close / open of its last minute);
  z14 = r14m / standard deviation of the last 96 fifteen-minute returns. Signal when |z14| >= 1.8 AND r1m x z14 < 0; side = UP if z14 < 0, else DOWN.
- Timing (a) ORIGINAL: last minute = t0-60 .. t0-1 s, entry just after the open (as the paper book did, book +0.83 s).
- Timing (b) PRE-OPEN: everything shifted 5 s earlier (last minute = t0-65 .. t0-6 s), entry 5 s before the open - the only timing with recorded
  new-rule books.

## Labels (Binance stand-in, mids)
- OLD rule: price at t0+899 s >= mean of t0-60 .. t0-1. NEW rule: mean of t0+840 .. t0+899 >= mean of t0-60 .. t0-1 (agreed with 933 / 936 official
  15-minute results).

## Data and reads
1. History, no prices: BTC + ETH, 1 Jan 2025 - 6 Dec 2026, every 15-minute open; reported by half-year (2025 H1, 2025 H2, 2026 H1, 2026 Jul - 6 Dec)
   and pooled: signals, hit rate under OLD and NEW labels for timing (a), NEW for timing (b). SOL + XRP 14 Nov - 6 Dec 2026 shown separately.
   Nothing is fitted (the 1.8 cut and 96-bar volatility are the book's own, chosen on Aug - Nov 2026 old-rule data).
2. Real asks, new rule (descriptive only): pre-open books at 3.5 s before the open (data/newrule_after, 7 Dec on, four coins), timing (b) signals,
   buy the side's best ask when 0.45 < ask <= 0.60 (the book's band), fee = rate x ask x (1 - ask) (0.05 BTC, 0.01 others), held to the new-rule
   stand-in result. Expect only ~20 - 40 signals: no verdict from it.

## Verdict (history, timing (b), new rule, BTC + ETH)
- **WORKS FOR DIRECTION under the new rule** only if: pooled hit rate >= 57% AND >= 55% in each of the four half-years.
- Profit needs real asks: under the old rule a ~60% hit rate earned about nothing at the real price, because the market already priced it. So even a
  WORKS here only earns a forward test at the ask (a recorded-only paper book under the new rule), never a live pilot from this file.

## Expected, written first
- Timing (a) old rule ~60% (its own history). New rule: the 60-s average at the end smooths the finish, so ~57 - 60%. Timing (b) loses the last 5 s
  of the reversal: ~55 - 58%. Chance of WORKS ~40%.

## RESULT (9 Dec 2026, 10:24 AEST): WORKS FOR DIRECTION under the new rule; thin margin over the price; 19 real-ask trades too few to judge
`crypto_m3_twaprev_newrule_v1.py` (train2; early15m/twaprev_newrule_v1.out).
- History BTC + ETH 1 Jan 2025 - 6 Dec 2026, 135,360 windows (old and new labels agree on 96.4%):

  | period | (a) signals | (a) OLD rule | (a) NEW rule | (b) pre-open signals | (b) NEW rule |
  |---|---|---|---|---|---|
  | 2025 H1 | 1,254 | 56.1% | 56.6% | 1,264 | 55.2% |
  | 2025 H2 | 1,207 | 58.4% | 58.2% | 1,231 | 57.1% |
  | 2026 H1 | 1,252 | 62.6% | 63.5% | 1,266 | 61.8% |
  | 2026 Jul - 6 Dec | 1,026 | 59.2% | 59.5% | 1,011 | 59.1% |
  | pooled | 4,739 | 59.1% | 59.5% | 4,772 | **58.3%** |

  BTC 57.8% (2,416), ETH 58.8% (2,356). **WORKS FOR DIRECTION (timing b): YES** (58.3% >= 57%, every half-year >= 55%; 2025 H1 55.2% is close).
  The new rule does not hurt it: (a) new 59.5% vs old 59.1%. Moving the decision 5 s earlier costs about 1 point. SOL + XRP 14 Nov - 6 Dec: (b) 55.1% (158).
- Real asks, new rule, pre-open books 7 - 9 Dec (descriptive): 20 signals in 676 settled coin-windows; 19 in the 45 - 60c band: won 68%, mean ask 0.555,
  +22.5% a trade (+4.27 stakes); BTC 4, ETH 4, SOL 6 (-9.5%), XRP 5.
- Reading: at a typical ask of ~0.555 the break-even is ~0.56 - 0.57 after fee; the history hit rate (58.3%) is only ~1.5 - 2 points above it. Under the old
  rule the same signal at real prices earned about nothing. 19 trades say nothing yet. Per the rule above: a forward test at the ask, never a pilot from here.
- Against what was written first: new rule ~57 - 60% (59.5%, as expected); pre-open 55 - 58% (58.3%, top of the range).

## FORWARD READ (written 9 Dec 10:24 AEST, before any forward window counts)
- Windows from 9 Dec 10:30 AEST (t0 >= 1796776200 = 9 Dec 00:30 UTC; corrected 10:26 AEST from a wrong number written at 10:24) on, four coins, the newrule_after recorder's books at 3.5 s before the open (records every window; no
  new process needed), timing (b), band 0.45 < ask <= 0.60, fee as above, official result where recorded, else the stand-in.
- Read once on **22 Dec 2026 at or after 11:00 AEST**. PASS: 50+ trades, mean >= +4% a trade, t >= 1.5 with returns summed per window (coins in one window
  together) and 10,000 hour-block draws. Also report BTC + ETH and SOL + XRP apart. A PASS goes to the owner as a pilot candidate; nothing changes before.
- (added 9 Dec 10:36 AEST, before any forward window is read) Also report, same rule, the split ADDS vs OVERLAPS: a TWAP-Rev trade OVERLAPS if the live
  new-rule pilot's decision for the same coin and window (VPS data/newrule_paper/decisions_*.jsonl, field `side`) picked the same side; otherwise it
  ADDS. Only ADDS is new profit for the account: a pilot candidate needs the PASS on all trades AND a positive mean on ADDS (reported with its t).
- RESERVE (owner 9 Dec: "leave some for future test in case fail"): TWAP-Rev is not tested on 2021 - 2024 now; those years stay its untouched reserve
  for a confirmation if the forward read passes or a redesign after a fail. See RESERVE_DATA_LEDGER_crypto_v1.md.

## Amendment 1 (9 Dec 2026, 10:31 AEST; owner "3", before any forward window is read)
- **Interim look on 16 Dec 2026 at or after 11:00 AEST**, same computation on the windows settled by then. It DECIDES NOTHING: reported as "early look",
  no pass / fail; the 22 Dec read stays the one counted read, unchanged.

## Improvement test 1 - "model lean" (owner "any improvement for this one?"; 10:31 AEST, before any number)
- Idea from the crypto ledger: the one filter still alive there is the causal "model lean" (trade only when the live model agrees). Here: the live
  15-minute model S1-base, walk-forward predictions `wf_s1base_preds.parquet` (train2; BTC + ETH, Apr 2025 - 6 Dec 2026; each month predicted by a model
  trained only on earlier data), column `p` = chance of Up at the decision 5 s before the open.
- TWAP-Rev timing-(b) signals split into AGREE (S1-base's chance on the signal's side >= 0.5) and AGAINST.
- **LEAN HELPS** only if: AGREE hit rate >= all-signals hit rate + 2 points (pooled) AND AGREE > AGAINST in each of 2025 Apr - Dec, 2026 H1 and
  2026 Jul - 6 Dec AND AGREE keeps >= 40% of the signals.
- Shown, not judged: hit rate by |z14| band (1.8 - 2.2, 2.2 - 2.6, >= 2.6) and the share of AGREE signals where S1-base's own side chance is >= 0.55
  (a rough stand-in for overlap with what the live pilot already trades).
- If LEAN HELPS: "TWAP-Rev + lean" is added as a second variant to the 16 Dec look and the 22 Dec read, using the live model's recorded chance from the
  pilot's decision files, same rules and bar. If not: TWAP-Rev alone, as written.
- Expected: AGREE ~61%, AGAINST ~54%; chance LEAN HELPS ~45%.

### RESULT improvement test 1 (9 Dec 2026, 10:33 AEST): LEAN does NOT help - because the live model already agrees with TWAP-Rev 93% of the time
`crypto_m3_twaprev_lean_v1.py` (train2; early15m/twaprev_lean_v1.out). 4,119 timing-(b) signals Apr 2025 - 6 Dec 2026, all with a walk-forward
prediction; stand-in label = panel label on 100%.
- Pooled: all 59.0% | AGREE 3,831 (93%) right 59.7% | AGAINST 288 right 49.3%. By period AGREE beats AGAINST every time (57.6 vs 51.2; 62.7 vs 45.5;
  59.7 vs 48.3) but lifts the hit rate by only +0.7 points (bar +2): **LEAN HELPS: no** by the rule.
- 79% of AGREE signals have the live model's own side chance >= 0.55: most TWAP-Rev signals are windows the live model already leans on, so they
  overlap heavily with what the live pilot can already buy.
- |z14| band: 1.8 - 2.2 59.6% (1,670); 2.2 - 2.6 57.5% (869); >= 2.6 59.1% (1,580): no gain from a stricter cut.
- Reading: TWAP-Rev is mostly a subset of what the live 15-minute model already sees. Its value is only in the trades the live pilot does NOT take;
  the forward read stays as written (TWAP-Rev alone).
