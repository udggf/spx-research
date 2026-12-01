# Antigravity: you lead v4. Explore, pre-register, run the tests, report (30 Nov 2026)

> **READ FIRST: `REPORT_2026-11-30_owner-strengths-weaknesses_v1.md`.** It is the full evidence report (strengths S1-S8, weaknesses W1-W10 with fixes) and it **overrides** this brief where they differ.
> A flat-size check showed that many dollar patterns below are bet-size effects, not reading skill. Corrected claims:
> - "no puts at the open" is dropped;
> - the 30-min direction is unresolved (real trades at flat size favour fading it, Playback favours going with it);
> - the 10-11 window holds for calls only;
> - the biggest weakness is bet size;
> - the entry edge is 87% vs random for the 5-min move, not 98-99%.

You are the lead on v4 from here. Claude audits afterwards. The owner wants a bot that **targets his weaknesses and learns his strength**. He has no trading money right now, so everything is research and paper. He is mentally tired of grinding desks: design v4 so that it needs **no new work from him** beyond what he chooses to play.

Read first, in this order:
1. `BRIEF_2026-11-30_to-antigravity_v4_v1.md` (tonight's findings, with numbers)
2. `AUDIT_2026-11-29_ag-v3-stage2_v1.md` and `BRIEF_2026-11-29_to-antigravity_v3-audit_v1.md` (the v3 audit and the pending v3 one-shot test)
3. `PLAN_2026-11-29_playback-desk_v1.md` (Playback rules, exclusions, the failed early check, the third-call rule)
4. `PREREG_2026-11-30_3yi29-spy-buy-indicator_v1.md` (an example of the test format Claude expects)

All paths are under `D:\0dte\ibkr_analysis\anatomy\` unless another root is given.

---

## Hard rules (unchanged, non-negotiable)
- **Frozen bots and sealed moments:**
  - Never touch the frozen bots (`FROZEN_2026-11-28_*`, `FROZEN_2026-11-29_*`).
  - Never open or score s045-s079. You may read their DATES from `paper_bots/spx_desk_key_LOCAL_ONLY.json` only to exclude them, never the answers.
- **Owner data stays on the laptop.** This covers the real trades, Playback trades, desk answers and every key file.
  - Never upload it to Colab, train2, GitHub or any website.
  - Print and report totals only, never raw rows.
  - Colab gets market SPY data only.
- **No money:** no paid data pulls, no installs without the owner's yes, no live trading, no broker connection.
- **Pre-register before every test.** Write a `PREREG_2026-11-30_<name>_v1.md` with the exact rule, data, controls and pass bar BEFORE running it.
  - Record results under the prereg, never edit it afterwards.
  - One look per test. A failed test is closed, not re-tuned on the same data.
- **Times:** report them to the owner in AEST, with New York times for market events. In the data, `m` = minutes since midnight New York, so 570 = 9:30 and 960 = 16:00.
- **No re-use of spent data:**
  - Do not reuse the 37 v3 TEST grid days (the owner's real trading days from 2025-10-13 on) for any new test.
  - Do not reuse the v3 encoder's training span (before 2025-04-01) or its validation span (2025-04-01 to 2025-10-12) to score anything that uses v3 embeddings.

---

## The data you have

### A. The owner's 117 Playback trades (new; the main new material)
- **Records:** download fresh with the Artifact database, or use the local copy `playback_db_LOCAL_ONLY/data/users/me/p*.json`. The live page is https://claude.ai/artifact/7r5uQ9VS3kqBznHp1a2Ts1.
  - One JSON per chart: `mid`, `t0` (start minute), `watched` (minutes played), `end_m`, `ended` ("close"/"finish"), `log` (play / pause / skip / speed events), `tfs` (timeframes viewed), `excluded` (+ `excluded_why`) and `trades`.
  - Each trade has: `side` (+1 call / −1 put), `m` (entry minute), `px`, `exit_m`, `exit_px`, `move` (SPY % his way), `auto` (closed at chart end), `practice`, `excluded`, `accidental`, `why_in`, `why_out`, `tf_in`, `tf_out`, `playing` (whether the chart was running at entry).
- **Dates:** `../paper_bots/playback_key_LOCAL_ONLY.json` (mid -> date, t). Keep dates local; never show them to the owner (charts are blind).
- **Candles:** `pages/playback/data/c*.json`, the same bars he saw. Use `ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet` for features.
  - That file's last bar of each day includes the closing-auction print: 26 Jun 2026 (Russell day) closed 0.6% below the last trade. Flag such days, don't silently drop them.
- **Exclusion rules (apply all):**
  - Charts with `excluded: true` (Discard button or owner request).
  - Chart p008 (lost to a reload).
  - Trades with `excluded` / `practice`, and same-minute trades (`exit_m == m`, also flagged `accidental`).
  - Charts with `watched < 15`.

  That leaves about 125 trades on 47 charts. The pre-registered early check counted 117 (it also dropped entries after 15:45).
- **What we already know about them:**
  - The early check FAILED: fixed exit E2_15 +0.0125% vs a shifted-timing null of +0.0086%, p = 0.34 (`claude_playback_early_check_v1.py`).
  - With his own holds, his entries beat shifted timing at only p = 0.13.
  - Descriptive splits (`claude_playback_losses_v1.py`):
    - with the last-30-min direction +6.12% (74 trades) vs against +0.04% (51);
    - first trade per chart +4.56% (47, 70% win), later trades weak;
    - exits under 5 min −0.75% (28% win);
    - biggest losers: calls held to the close;
    - 11:00-12:00 best, 13:00-14:00 flat.
  - Every split above has been LOOKED at by Claude, so none of them may be "confirmed" on these same 117 trades.
- **Playback dates:** 400 SPX-quote days, Apr 2023 - Oct 2026, never used by any desk or bot. The 83 charts dated on or after 13 Oct 2025 were moved to the front of the queue. Most of them are still unplayed: they are the future clean test set for anything that uses v3 embeddings.

### B. The owner's 641 real US-hours trades (local, totals only)
- **File:** `owner_real_trades_decompose_v2.csv`, columns `src, et, dr, hold, pnl, ret, date, m, exm, f5, f15, f30, f60, his, quick, zone`.
  - Use `zone == "US hours"` and `m > 570`.
  - Group by (date, m) for one entry. `pnl` is dollars; `ret` is the option % return; `his` is the SPY % move his way over his own hold.
- **Known (looked at, so leads only):**
  - Under 15 min +$34.6k, longer −$22.7k.
  - Third call after 2 failed calls: −$2,992 (28 trades). Re-entry within 10 min after a failed call: +$12,231 (76).
  - Time of day:
    - calls 10-11 +$15.2k;
    - puts 10-11 +$11.7k;
    - puts 9:30-10 −$6.9k;
    - calls 11-13 −$12.3k;
    - puts 11-13 −$5.3k.
  - Calls with the last-30-min direction +$9.4k vs against −$6.8k.
  - Scripts: `claude_failed_call_reentry_v1.py`, `claude_dip_revenge_check_v1.py`, plus the inline time-slot check described in the v4 brief.

### C. Market data
- **SPY 1m:** `spy_1m_clean_2016_2026.parquet` (RTH, clean wicks). moomoo 1m (with extended hours) is in `D:\0dte\market_data\moomoo\1m\SPY\`.
- **SPY 0DTE option quotes:** the Databento OPRA cbbo-1m files, 3 Nov 2025 - 30 Oct 2026, under `D:\0dte\databento\20251101\options` and `\options`.
  - Loader and pricer: `claude_spy0dte_quotes_v1.py`. It caches per day to `claude_cache_spy0dte/`.
  - Row minute `t` = the BBO at t:00 New York, the same instant the SPY 1m bar t−1 closes.
  - Buy at the ask, sell at the bid. A NaN bid counts as $0, never dropped.
- **v3 embeddings:** `ag_colab_chart_encoder_v1/ag_m2_embeddings_v3.parquet`, 2023-01-03 .. 2026-11-25. They are honest (out of sample) only on or after 2025-10-13.

### D. The clean pool for market-only tests
- **Pool:** every SPY day on or after 2025-10-13 in the data, MINUS:
  - the 37 v3 test days;
  - the s045-s079 dates (dates only);
  - all 400 Playback dates (they are reserved for scoring the owner + bot).
- Write the resulting day count into each prereg. Expect about 120-150 days.
- Options are priceable only from 3 Nov 2025.

---

## What to explore (you lead; pick, rank, and pre-register at most 3 candidates)

The aim is **one bot = his strength (entries) + guards for his weaknesses**. Ideas to explore, ranked by Claude's view of the evidence:

1. **Time-of-day + 30-min direction gate (market-only first).**
   - Question: is SPY's next 15-30 min move (and a 0DTE option bought in that direction) better at 10:00-11:00 New York, in the direction of the last 30 minutes, than at other hours?
   - Test on pool D with the same exit (E2_15) and controls.
   - If the market alone shows it, the owner's 10-11 profit may be the market's, not his; that matters for what the bot should learn.
2. **Learn his entries on top of the gate.**
   - Use the 117 Playback entries + the 641 real entries (+ watched minutes as "wait" labels; real-trade waits as in `ag_m2_stage2_laptop_v1.py`) to rank minutes inside the gate.
   - Score only on future Playback charts or on a held-out part decided before fitting.
   - With ~750 labelled entries total, keep the model small: the regularised logistic + shallow GBDT you already have. No new deep model.
   - **Gate (owner 23 Nov):** out-of-sample entry-timing AUC >= 0.60 before any money test.
3. **Guards as fixed rules (not learned):**
   - exit within 15 min, or E2_15;
   - no puts 9:30-10:00, no calls after 11:00;
   - the third call after 2 failed calls at half size, none after that.
   - Measure each guard's money effect on his real trades (in sample, report as such). Then pre-register the set as one block for the forward test.
4. **The frozen v3 candidate** (Emb_Only + BandWalk_EMA5, TRAIN-only threshold), only as the side "voter" in the four-arm Playback test:
   - A = him;
   - B = him + v3 agrees;
   - C = him + v3 disagrees;
   - D = v3 alone at random minutes.

   That needs its own one-shot test passed first (still waiting for the owner's yes and the encoder weights file).
5. **Puts.** The owner avoids puts and finds them hard. His real 10-11 puts made +$11.7k; his Playback puts with the 30-min direction made +1.65% (19 trades). Explore whether a put-only model in the 10-11 window has any market-only edge on pool D. Earlier research ("selling strength", 26 Nov) found no option form that pays, so treat this as a long shot.

Do NOT:
- re-tune on the 37 v3 days;
- use the 3YI29 indicators (dead);
- build more Playback desks;
- ask the owner to grind;
- learn his exits;
- claim a pass from one lucky combo out of many.

---

## How every test must be run and reported
1. **Prereg first:** the rule, data pool, exit, controls, pass bar and day count.
2. **Controls, all of them:**
   - a day-block circular-shift timing null: shift each day's whole trade pattern by one offset and keep the sides;
   - always-long (and always-short) at the same minutes;
   - the variant minus its baseline as a paired difference (owner rule);
   - the result without the best 2 days, and a symmetric trim of 2.
3. **Statistics:** day-clustered t, positive in both halves of the pool. A pass needs t >= 2, block-shift p <= 0.05, and both halves the same sign.
4. **Options:**
   - real 0DTE, ATM, bought at the ask and sold at the bid, NaN bid = $0, 1-minute-late fills reported beside on-time fills;
   - report the mean, the median and the mean without the best 3 trades. A money pass needs the mean without the best 3 > 0.
5. **Count every look.** List every combo you tried in the report, so Claude can correct for multiple looks.
6. **Report to the owner in short, phone-readable words.** Use % or $, never bp. Then write the full detail in a results .md for Claude.

## Order of work
1. Read the files above. Write `PLAN_2026-11-30_v4_ag_v1.md` with your ranked candidates (at most 3) and the exact preregs.
2. Run the market-only test (idea 1) on pool D and report it.
3. Fit the small entry model (idea 2), pre-registered, with the 0.60 AUC gate, and report it.
4. Write the guard set (idea 3) and its in-sample money effect, clearly labelled in sample.
5. Stop and hand back to Claude for the audit before anything is frozen.

## What I (Claude) would have done
1. **Started with idea 1 on pool D, because it costs the owner nothing.** If 10:00-11:00 with the 30-min direction does not beat other hours for the market itself, his 10-11 profit is his own skill, and the bot should learn his entries inside that window. If it does, part of his edge is just the hour, and a simple timed rule captures it.
2. **Kept the 117 Playback trades as training and exploration material only.** Every split on them has already been looked at. The clean scoring set is the unplayed post-cutoff Playback charts (whenever he plays them, no pressure) plus forward paper.
3. **Used no new deep model and no new desk.**
4. **Ended every report with the honest count of looks.**
