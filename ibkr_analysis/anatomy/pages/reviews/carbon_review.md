### 1. Verdict

As a test of **what the Python scripts actually ran**, the zero-edge result is real—and the owner’s ~900 live fills from 2024–2025 going flat at 1–5 minutes and negative at 15–30 minutes are independent evidence that cannot be blamed on code bugs.

However, as a test of **whether the owner’s written chart read contains a selective 1–15 minute edge**, **these tests are defective and could easily make a real 55–60% / +3 to +6 bp edge look like 50.6% / zero.**

The smoking gun is sitting in `scorecard2_results.json`:
- Even *after* a 10-minute per-side lockout and a not-stretched gate, `fr_score_v2.py` generated **66.7 candidates per day** (`fit_per_day`). Across a 368-minute window (`09:36–15:44`) with a 10-minute lockout on each side, the theoretical maximum is ~73.6 per day. That means the engine is firing a candidate on **both sides almost every minute of the session**.
- **97.4%** of scorecard candidates have `v_turn = 1` (`mu[7]`), and the average level score `s0` is **0.892** (`mu[0]`). Pullback-hold (`4.6%`) and continuation (`3.8%`) were virtually wiped out.
- Both learned trend weights (`trend15 = -0.0625`, `t5_ok = -0.0924`) came out **negative**.

Three compounding bugs caused this: (1) the engine carpets the chart with zones and fires `recovery`/`rejection` on trivial 1-tick wiggles; (2) the scorecard’s blind 10-minute lockout latches onto the first junk trigger and locks out ~85% of genuine setups that follow; and (3) entries are systematically delayed until *after* SPY has already moved ~`+0.07%` (`0.5–1.0 U`) in the trade’s direction.

---

### 2. Concrete Defects Found

1. **Zone carpet-bombing + ultra-loose `recovery`/`rejection` trigger + `elif` shadowing**
   - *Where*: `fr_engine_train2_v1.py`, `Day.levels` (L114–144), `Day.zones_at` (L146–162), `candidates_at` (L225–248).
   - *What is wrong*: `zones_at` pools every unbroken 5m floor/ceiling, every unbroken 1m floor/ceiling from the past 2 hours (where `tol` is ~2–4 cents and a 1-tick bounce creates a test), plus the latest 5m swing (`fac=1.0`) and the running day high/low (`fac=1.0`). As the owner noted on his 7 cases, the bot draws **17–32 zones per day**, making `at_lvl` true almost everywhere (`s0` mean = `0.892`). Worse, in `candidates_at` (L225–235), when `p = len(K) - 2`, `ft` only checks `side * (K[-1][4] - K[-2][4]) > 0`—meaning if the prior bar touched *any* of those 25 zones and the current bar closed 0.01 cents higher, `ext_ok and ft` fires `recovery`/`rejection` with no wick, no engulfing, and no upper-half close required. Because `pullback-hold` (L236) and `continuation` (L242) sit behind `if verdict is None`, `recovery`/`rejection` shadows them (`97.4%` vs `4.6%` and `3.8%`) and forces `scores_for` to score the stale bar `K[-2]` instead of the breakout bar `K[-1]`.
   - *Impact*: Floods the candidate stream ~10:1 with noise and mislabels real breakouts/pullbacks. Could dilute a +4 bp selective edge down to <0.5 bp.

2. **Blind 10-minute de-clustering locks out real setups behind junk triggers**
   - *Where*: `fr_score_v2.py`, `job` (L61–68).
   - *What is wrong*: De-clustering is done *before* scoring (`if m - last < 10: continue ... last = m`). Because junk `v_turn` candidates fire nearly every minute (66.7/day out of ~73.6 max), the script takes whichever weak candidate happens to fall at `09:36`, `09:46`, `09:56`, etc., and **throws away every candidate on that side for the next 9 minutes**. Roughly 80–90% of true high-conviction events (e.g., a 3x massive engulfing at `09:49` or a clean 3rd-visit 5m floor rebound at `09:52`) occur inside a lockout window triggered by noise minutes earlier and are never even scored.
   - *Impact*: Destroys top-decile selectivity. Could easily compress a true 57–60% top-tenth setup down to ~51%.

3. **Built-in entry lag: `p = len(K)-2` delay, 4-minute-stale 5m repeats, and next-open chase**
   - *Where*: `fr_engine_train2_v1.py`, `candidates_at` (L222, L225, L233) and `manage` (L261).
   - *What is wrong*: First, for `tf == 5`, `m - K[-1][0] >= 5` (L222) allows a 5m candle ending at `10:00` to re-fire the exact same 5m candidate at `10:01, 10:02, 10:03, 10:04` using `10:00` prices, up to 4 minutes late. Second, `p = len(K) - 2` waits an extra full 1m or 5m candle for `ft`. Third, decision at bar `m` close fills at `m+1` open, whereas the owner enters intrabar as price tests the level (*"1m still dropping but 5m a clear engulfing"*). That is why engine entries occurred **after a `+0.07%` (+7 bp) 5-minute run** in their direction—roughly `0.5 U` to `1.0 U` of adverse fill slippage relative to the level.
   - *Impact*: Giving up +4 to +7 bp of entry price on a 15-minute SPY trade directly turns a +4 bp edge into -1 to -3 bp (and costs ~3–6 percentage points on `±1 U` first-touch).

4. **Known suspicion: `Day.trend` OR clause + 09:30 swing amnesia + wrong 1m/15m zigzag scale**
   - *Where*: `fr_engine_train2_v1.py`, `Day.zigzag` (L88–104), `Day.trend` (L106–112), `background` (L326).
   - *What is wrong*:
     - *The OR bug*: `up = (L2 >= L1 - t and H2 > H1 + t) or (L2 > L1 + t)` labels a narrowing squeeze (rising lows, slightly lower highs within `t`) as an uptrend; and if highs fall by `> t` while lows rise by `> t` (a symmetrical triangle after a drop), `up` and `dn` are *both* `True`, returning `0`.
     - *09:30 swing amnesia (even bigger)*: `Day.swings` starts completely empty at `09:30` with zero prior-day bars. Because `Day.trend` requires **two** confirmed swing lows and **two** confirmed swing highs (`len < 2 -> return 0`), `trend(15, m)` is hardcoded to **`0` for the first 2–3+ hours of almost every day**, and `trend(5, m)` is `0` for much of the first hour. Worse, `zigzag` uses 1x the **5-minute** range `U` as the threshold on *both* 1m and 15m charts. Because `trend(15)` and `trend(5)` only turn `+1` late in the day *after* a large intraday move has already extended, `fr_score_v2.py` learned **negative** weights on `trend15` (`-0.0625`) and `t5_ok` (`-0.0924`).
   - *Impact*: Corrupts `t5_ok`, `trend15`, `band_ok` (which only checks `if t5 == -side`), `pullback-hold` (requires `tr5 == side`), and `continuation`. Worth ~2–4 pts / 1–3 bp on trend-dependent trades.

5. **Not-stretched gate and RTH overnight-gap indicator distortion**
   - *Where*: `fr_score_v2.py`, `roll_band` (L25–28), `band_at` (L34–38), `job` (L66–68); `fr_engine_train2_v1.py`, `World` (L37–50), `DAYS_ALL` (L21).
   - *What is wrong*: `obs_ind` and `roll_band` flatten RTH-only bars across days, gluing `16:00` directly to `09:30` with no pre-market bars (and across the stripped 2021 holdout in `L21`, gluing Dec 2020 ~$373 directly onto Jan 2022 ~$465). On any overnight gap day, 20-period 15m Bollinger bands (`20 × 15m = 5 hours`) have inflated standard deviations or shifted mid-bands until `14:30`, distorting `zz`, `mid15`, and EMAs. Meanwhile, before `09:45`, `band_at(15, ...)` sets `q = -1` and compares today’s price to *yesterday’s* 15:45–16:00 band, blocking valid morning gap-and-go entries via `max(zz) <= 1`.
   - *Impact*: Blocks legitimate morning momentum setups and mismeasures `mid15` / `s4` on gap days (~1–3 pts).

6. **First-touch design penalizes quick scalps and tight stops**
   - *Where*: `fr_ft_v1.py`, `first_touch` (L25–39).
   - *What is wrong*: Measuring symmetric `±1 U` over the **entire rest of the session** ignores the owner’s asymmetric payoff geometry and short holding horizon (his profitable live trades were under 15 minutes). If a setup runs `+0.8 U` in 4 minutes (where he takes profit at the outer band or on two opposing candles) and then drifts `-1.0 U` an hour later, `first_touch` scores it **`-1` (a loss)**. Also, dropping unresolved `ft == 0` trades (`none`) conditions on future post-entry volatility near the close, and tie-breaking uses 1-second closes (`cc`) rather than 1-second highs/lows (minor: 66 ties).
   - *Impact*: Masks short-horizon 3–10 minute scalp edges (~2–4 pts).

7. **Look-ahead check**
   - *Where*: `fr_engine_train2_v1.py`, `Day.U` (L70–72), `m_checks` (L431–460).
   - *What is wrong*: No forward price look-ahead exists inside `Day` (`U(m)`, `ext_before`, and `zones_at(m-1)` are causal and pass `m_checks`). The subtle leaks are post-entry censoring (`ft != 0` dropping low-volatility afternoon paths) and minor reverse contamination from designing rules on 6 Replay/Fidelity cases from 2022–2025.

8. **Random controls are biased in BOTH scripts (opposite ways)**
   - *Where*: `fr_score_v2.py` (L80–82, L124) and `fr_engine_train2_v1.py` (`rand_job`, L494–514).
   - *What is wrong*:
     - In `fr_score_v2.py`, **the random control is too easy**: candidates must pass the hard `not-stretched` gate (`max(zz) <= 1`), whereas the 20 random control minutes (`L80`) have **no `not-stretched` gate** and routinely buy overbought `+2 SD` tops or sell oversold bottoms. Combined with equal-day weighting in `paired()` (on strong rally days `zz <= 1` blocks calls, changing per-day sample weights), that creates the illusion that candidates beat random by `+2.9 pts` (`50.56%` vs an implied `~47.6%` control!).
     - In `fr_engine_train2_v1.py` (`rand_job`, L511), **the random control is too hard**: random entries are gifted the real engine’s `bym` (`opposite` candidate reversal exits), handing any exit timing skill to the control for free.

9. **Scorecard ML & statistical defects**
   - *Where*: `fr_score_v2.py`, `job` (L53–57, L71–74), `fit`/`judge` (L109–133).
   - *What is wrong*:
     - *Frankenstein pooling* (`L55`): Taking `.max()` of `s0..s6` across a 1m candidate and a stale 5m candidate at the same minute merges unrelated candles into one feature row.
     - *Buggy `band_ok` loop* (`L72–74`): For `k = j`, `range(k + 1, j + 1)` is empty, so `k = j` can never trigger; `band_ok` equals `1` on **99.52%** of rows (`mu = 0.9952`, `sd = 0.0689`). Dividing `coef / sd` inflated `weights_readable["band_ok"]` to `+0.2058` when its real standardized weight is `0.014`.
     - *No interactions + `call` drift bias*: A flat linear logistic model cannot represent conditional rules (e.g., high `tests` on a floor in an uptrend = bounce, whereas 10 `tests` on a ceiling in an uptrend = breakout against a put). Because individual lines wash out, the `call` dummy (`+0.0388`) dominates, making **74.6% of `top_third` (`16,223 / 21,760`) Calls**—merely riding equity drift.
     - *Weighting mismatch*: Pooled `top_third - bottom_third` is only `+0.21 pts` (`50.56% - 50.35%`), while equal-day `paired` reports `+1.07 pts` because trade counts per day covary with market direction via the `zz <= 1` gate.

---

### 3. Is the Coded Read a Fair Copy of His Written Read?

**No.** The written note describes a selective, hierarchical, context-dependent read; the code flattens it into a high-frequency, context-blind signal generator. The **3 biggest gaps** are:

1. **5 relevant levels vs 17–32 micro-zones**: The owner keeps at most ~5 major tested floors/ceilings; the engine treats every 2-touch 1m micro-wiggle, the latest swing, and the running day extreme as high-scoring levels (`s0` mean `0.89`), turning nearly every bar into a “level trade.”
2. **Conditional logic vs flat linear weights**: Nearly every rule in the owner’s 6 Dec addenda is an *interaction*—a ceiling rejection is only a put if higher-timeframe trend agrees (otherwise a ceiling tested 10 times in an uptrend is about to break upward); after a gap down, a 1m floor call requires 15m mid-band reclaim; holding/exiting depends on whether the trade is in profit and which timeframe triggered entry. Neither `clarity` nor L2 logistic regression can express `A AND NOT B`, and `first_touch` strips out his dynamic outer-band / opposing-candle exits completely.
3. **Continuous chart context & intrabar execution vs 09:30 reset & chased opens**: A human chart includes prior days’ swings and pre-market bands at `09:30`, and he buys *into* the level test; the bot wakes up blind to 15m/5m structure every morning and chases 1–5+ minutes *after* the bounce.

---

### 4. The Single Next Test to Settle the Owner’s Doubt

Because `2022–2025` has now been used twice, do **not** touch `2022–2025` again, and keep `2021` locked unless `2019–2020` out-of-fold cross-validation passes first. Run one **clean, zero-lag, peak-declustered interaction test**:

- **Inputs (fixing the core defects on 2019–2020)**:
  1. Seed each day with the **previous 5 sessions** (plus pre-market bars if available in Alpaca) so 5m/15m swings, EMAs, and Bollinger bands are valid at `09:30`. Fix `Day.trend` to strict `AND` (`L2 > L1 - 0.1*U` and `H2 > H1 + 0.25*U`), and scale zigzag reversals by timeframe (`0.4 U` on 1m, `1.0 U` on 5m, `1.8 U` on 15m).
  2. Restrict zones to at most the **3 nearest confirmed 5m/1m zones** (`tests >= 2`, minimum 1m zone tolerance `>= 0.25 U`; remove automatic `fac=1.0` `swing` and `dayext` zones).
  3. Eliminate lag: emit 5m candidates **only on the 5m close (`m == K[-1][0]`)**, drop `p = len(K)-2` from `candidates_at`, and also test **1-second intrabar touch entry** (fill when price touches an established `n >= 2` zone while `max(zz) <= 1`, with stop at `zone_edge - tol`).
  4. **Score first, de-cluster second**: compute out-of-fold model scores on *all* candidate minutes, then take a causal 10-minute peak (enter when current score clears the 90th-percentile threshold, then lock out that side for 10 minutes).
  5. Fit **both** L2 logistic regression and a shallow **depth-3 Gradient Boosted Tree** (5-fold day-grouped CV on `2019–2020`) so `trend × tests × verdict × side` interactions are captured.
- **Label & Control**:
  - Primary label: **15-minute capped first-touch at `±0.75 U`** using 1-second highs/lows (if neither is hit in 15 minutes, score by sign of the 15-minute return), paired against random minutes on the same day, hour bucket, and side **that also pass the exact same `max(zz) <= 1` not-stretched gate**. Also report net 5-minute and 15-minute SPY basis points.
- **Decision rule**:
  - If `2019–2020` out-of-fold top decile achieves **>= 54.0% win share AND >= +2.0 bp over not-stretched random minutes** (day-clustered 2.5% bound > 0), run once on untouched **`2021`**; passing both proves the earlier bugs hid a real edge.
  - If `2019–2020` out-of-fold (or `2021`) stays within `< 52%` and `< +1.0 bp` over not-stretched random minutes after fixing candidate flooding, lockout blindness, lag, morning amnesia, and interactions, then—combined with his 900 flat live fills—the conclusion that his chart read has no codable 1–15 minute SPY directional edge is final.