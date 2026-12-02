# Antigravity's audit of the forward books (T, S, TS, TQ, control) and K1, with its three ideas

**Source:** pasted by the owner into the 0DTE session on 2 Dec 2026 at about 16:35 AEST, with no words of his own. It answers `BRIEF_2026-12-02_to-antigravity_what-might-be-better_v1.md`. The text under "Antigravity's text" is unchanged. Claude's check of each claim comes first.

## Claude's check (0DTE session, 2 Dec 2026, 16:40 to 16:55 AEST; read-only, nothing run, nothing changed on train2)

Status words: **HOLDS** = I read the line and it says what Antigravity says. **NOT CHECKED** = I did not verify it. **NEW** = found by me, not in the audit.

| # | Claim | Status | Evidence |
|---|---|---|---|
| N1 | **NEW. The daily script on train2 is still the old one: it writes book T only.** The copy Antigravity audited (laptop) has the lines for S, TS / TQ and the control; the server copy does not. As the server stands at 16:45 AEST, tonight's 22:12 UTC run writes book T and nothing else. | Fact | `diff` of train2 `~/mm/ag_work/ag_a17_daily_train2_v1.sh` against the laptop file: line 11 differs, lines 15 to 20 missing on the server |
| N2 | **NEW. State of TS / TQ at 16:40 AEST (06:40 UTC):** TS is saved (30 files, 05:55 to 05:56 UTC, `meta_TS.json`, files hash `ec4f78c40ac89a6e`) and passed feed parity (0.9959 cleaned, 0.9951 raw). TQ's first fit passed parity (0.9996) and was then discarded by the amendment; the refit with the 2,000-tree cap is running (`a17c_chain2.sh`, seed 102 of 105 at 06:39 UTC, about 6.5 minutes a seed), followed by parity. Expected end about 07:05 UTC, more than seven hours before the 14:30 UTC open. Neither hash is in the log or in git yet. | Fact | train2 `a17_fwd/chain_g.out`, `chain_g2.out`, `model/` listing, process 2957176 |
| S1 | TS / TQ count from 2 Dec only if saved, parity-passed and hash-committed before 09:30 New York (00:30 AEST, 3 Dec) | HOLDS | A17c plan section 3; scorer line 17 hardcodes `COUNT_FROM = 20261202` |
| S2 | If one of TS / TQ is held back, the A17c scorer fails on the missing `meta_<book>.json` and the "behind" check stays 1, so cron re-runs everything at 22:12 and 23:12 every night | HOLDS for the laptop copy | scorer lines 27, 88, 91 loop over `G.BOOKS`; daily script line 11 uses `not os.path.exists(p)` over all five ledgers |
| 1.1 | A short Yahoo day (180 to 379 bars) is stored for good and never replaced | HOLDS | fetch lines 90 to 98: `n[d] >= 180 and d not in have` |
| 1.2 | No check that the VIX file holds the previous session; a late CBOE file gives the day a two-day-old VIX | HOLDS | fetch lines 67 to 75 (no date check); A16 prep lines 399 to 400 (`ffill` then `shift(1)`) |
| 1.3 | A failed prep does not stop the scorers; the control can run a day ahead of the model books | HOLDS | daily script line 13 (`|| echo`), lines 14 to 20 not gated |
| 1.4 | No upper month limit on the moomoo files; a later moomoo `2026-12` file would replace Yahoo bars on days already scored | HOLDS | forward prep line 32 (`"2018-11" <= ...` only); control line 16 (`>= "2026-11"` only) |
| 2a | The 16:00 bar is not cleaned, and the 5-bar and 20-bar volume windows run across the day boundary | HOLDS | fetch line 59 (`m[i] != 960`); A16 prep lines 485 and 531 (rolling over the whole array) |
| 2b | Block prints between 20x and 40x pass untouched; the first five bars of a batch are never cleaned; the trailing median is not reset by day | HOLDS | fetch lines 56 to 62; `yahoo_vol_scale.json` `block_mult` 40 |
| 2c | The 09:31 factor 0.184 comes from four days with ratios 0.13 to 0.28 | HOLDS | train2 `a17_fwd/yahoo_vol_scale.json`: 0.209, 0.129, 0.159, 0.277 |
| 3 | No cleaner start than the 21-day warm-up; report "full 60-day window" days beside all counted days | Agree (a judgement, not a code fact) | |
| 4 | K1 follows its plan; NO LEAD is the right reading; the reversal control is not a finding | Agree; matches the K1 RESULT entry | log lines 2505 to 2516 |
| 5a | The control has no daily trade cap | HOLDS | control lines 28 to 33 |
| 5b | The four books cap at 2 trades a day | NOT CHECKED | I did not find the cap in the files I read |
| 5c | The plan states the four-book luck problem in words but keeps t 2.0 for each book | HOLDS | A17c plan section 5; A17d plan section 4 |
| H | Early-close dates named by Antigravity (24 Dec 2026, 2 Jul 2027) | NOT CHECKED | take the dates from the exchange's published calendar, not from this report |

### What I would do, in order (the files belong to the A-line session; I changed none of them)
1. **Before 00:30 AEST:** when the TQ refit and its parity end, write both hashes and both parity figures to the log and commit. A book that misses this starts on 3 Dec, with `COUNT_FROM` set per book instead of one constant.
2. **Before 00:30 AEST, because it is a rule and not code:** decide the two read-rule changes (secondary books S, TS, TQ need t 2.5; the comparison with the control is on results after cost, with both books' trade counts shown). Both tighten the rule. Written before any counted day exists they cost nothing; written later they are a change after results.
3. **Before 08:12 AEST:** deploy the daily script (N1), with the scorers gated on a successful prep, the "behind" check and the A17c scorer limited to the books that were actually started.
4. **Before 08:12 AEST, small and safe:** month limit on the moomoo files (`<= "2026-11"`) in the forward prep and the control; the short-day rule (at least 380 bars and a last bar at 15:58 or later, or a named early close); the VIX date check.
5. **Not tonight:** any change to `clean_volume`. It alters the inputs of books that passed parity with the present rule, so it needs its own parity run and an amendment, and it must not land between a book's start and its first counted day. Record it as a known weakness of book S and take it up at the first read.

### The three candidates and three ideas (owner's decisions; nothing started)
- **B (cost against move size by how fast the market is moving)** is the only one that is free, inside SPY / SPX, and needs no outside-scope approval. It is a measurement, not a strategy: it says whether a weak edge is worth more in fast markets.
- **A (cost map on the 178-stock files)** and **Idea 1 (post-earnings drift, about 150 names)** and **Idea 2 (VXX put spreads)** are outside SPY / SPX and outside same-day / next-day expiries. Antigravity's arithmetic on the expected t is right (0.5% / (4.5% / sqrt(1,100)) = 3.7; 7% / (20% / sqrt(70)) = 2.9).
- **Idea 3 (midday SPXW credit spreads)** is inside SPX 0DTE but is option selling, which the owner set aside on 26 Nov.
- **C (flat-trend stay-out)**: agree, no plan.

---

## Antigravity's text (verbatim)

Read-only audit complete — nothing was run, spent, edited, or touched on `train2`. Findings follow the exact order you requested, with stop-tonight items first.

---

# 1. Audit of Today's Forward Books (`T`, `S`, `TS`, `TQ`), Control (`CTL`), and `K1`

## Stop-Tonight Check (before `08:12 AEST`, 3 Dec = `22:12 UTC`, 2 Dec)

* **Books `T` (`A17`), `S` (`A17b`), and `CTL` (`A17d`): OK to start tonight on a normal 390-bar session.** Their models/scripts are saved, `A17b` model hashes were logged before New York open ([CYCLE_LOG_0dte_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L2494-L2502), plan/scripts commit `fc8358b`), and no bug blocks a clean Tuesday session. Three data-hygiene defects below should still be fixed before the first short Yahoo fetch, CBOE holiday lag, or future moomoo drop.
* **Books `TS` and `TQ` (`A17c`): STOP / DO NOT COUNT FROM 2 DEC unless finished, parity-passed, and hashes committed before `00:30 AEST` on 3 Dec (`09:30 NY` on 2 Dec).**
  * [ag_a17_daily_train2_v1.sh](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_daily_train2_v1.sh#L11-L18) already puts `a17ts_forward_days.csv` and `a17tq_forward_days.csv` in the `behind` check and calls [ag_a17c_forward_score_gaps_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17c_forward_score_gaps_train2_v1.py#L17), which hardcodes `COUNT_FROM = 20261202`.
  * Yet [CYCLE_LOG_0dte_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L2503) still ends with `"Books TS and TQ (A17c) are training"`, and [PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md#L35-L39) was amended at `16:27 AEST` to discard `TQ`'s first fit and retrain `TQ` with a 2,000-tree cap. Neither book's saved model hashes nor `>= 0.99` feed-parity results are logged yet (and `TQ` reads the same 416 sequence inputs that dropped `Arm S` to `0.874` on raw Yahoo volume).
  * Per [PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md#L21) and [L25](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md#L25), any book not saved + parity-checked (`>= 0.99`) + hash-committed before `00:30 AEST` cannot count from `2 Dec`.
  * **Script crash / cron loop hazard if either `TS` or `TQ` is held back or fails parity:** [ag_a17c_forward_score_gaps_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17c_forward_score_gaps_train2_v1.py#L91) loops unconditionally over `for tag in G.BOOKS` (`("TS", "TQ")`) and will fail on a missing `meta_TQ.json`, while [ag_a17_daily_train2_v1.sh](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_daily_train2_v1.sh#L11) checks `not os.path.exists(p)` for all five CSVs — leaving `behind=1` forever so cron re-runs `prep` and every scorer twice every night (`22:12` and `23:12 UTC`). If `TQ` (or `TS`) is not ready or fails parity, remove it from both `G.BOOKS` and line 11 of the daily script before `08:12 AEST`.

---

## Audit Question 1 — Can Any Ledger Write a Wrong Day?

Yes — four concrete failure paths exist (plus one benign half-day note):

1. **Short/truncated regular Yahoo session permanently locks wrong trades and P&L into all ledgers (HIGH).**
   * [ag_a17_fetch_bars_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_fetch_bars_train2_v1.py#L90-L98) stores any unseen session with `n[d] >= 180` (lowered from `200` to admit NYSE half-days like `27 Nov` with 197 bars) and **never overwrites** a stored day (`d not in have`).
   * If Yahoo returns a truncated regular session (`180–379` bars, e.g. stopping at `13:30 NY`) at `22:12 UTC`, it is permanently frozen in `yahoo_SPY_1m.parquet` even if Yahoo fixes the feed by `23:12 UTC`. [ag_a16_prep_symbol_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L178-L180) then force-exits open trades at the truncated `L_d - 1`, locking bogus decisions and P&L into the append-only ledgers forever. Interior missing minutes also shift row-indexed `ent_k = loc_k + 1` ([L327](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L327)) and `OFFS1`/`OFFS5` ([ag_a17b_net_lib_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17b_net_lib_v1.py#L47-L55)).
   * **Fix:** require `n[d] >= 380` AND `max(m) >= 958` on regular sessions; allow `>= 180` only on an explicit NYSE early-close calendar (`24 Dec 2026`, `2 Jul 2027`, etc.).
2. **Day after a holiday / CBOE VIX delay silently writes stale VIX (`D-2` instead of `D-1`).**
   * [ag_a17_fetch_bars_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_fetch_bars_train2_v1.py#L67-L75) downloads CBOE `VIX_History.csv` without verifying that CBOE contains at least the **prior trading day (`D-1`)**.
   * [ag_a16_prep_symbol_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L399-L400) does `vx["CLOSE"].reindex(valid_dates).ffill().shift(1)`. If CBOE lags by one session (most likely after a holiday or long weekend), Day `D` is scored and permanently written with `D-2`'s VIX; when CBOE updates the next day, `mismatch.log` trips on Day `D` forever.
   * **Fix:** abort `fetch` (non-zero, retry at `23:12`) if `cb["k"].max()` is older than the previous trading session in `old`.
3. **Failed `22:12` `prep` followed by `23:12` run.**
   * Your retry fix in [ag_a17_daily_train2_v1.sh](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_daily_train2_v1.sh#L11-L12) does work for recovery at `23:12 UTC`: if `prep` fails at `22:12`, the four model ledgers stay behind `yahoo_SPY_1m.parquet`, so `behind=1` triggers a retry at `23:12`.
   * **Minor bug on lines 13–20:** line 13 uses `|| echo "PREP FAILED"` instead of gating lines 14–18 on `prep` succeeding. On a failed `22:12` `prep`, lines 14–18 still run on the stale `fwd_SPY.npz` while line 20 (`CTL`, which reads `yahoo_SPY_1m.parquet` directly) advances one day ahead of the four model books. Wrapping lines 14–18 inside `if nice -n 10 "$PY" -I ag_a17_forward_prep_train2_v1.py SPY ...; then ... fi` cleans this up.
4. **Month boundary (`1 Dec`, `2 Jan`) and future moomoo overwrite hazard.**
   * Right now, `1 Dec` and `2 Jan` are clean: moomoo ends `25 Nov` and Yahoo lives in one file (`yahoo_SPY_1m.parquet`).
   * **Hazard:** [ag_a17_forward_prep_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_forward_prep_train2_v1.py#L32) (`"2018-11" <= basename[:7]`) and [ag_a17d_control_reversal_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17d_control_reversal_train2_v1.py#L16) (`>= "2026-11"`) have **no upper date cap** on `~/mm/in/moomoo/1m/SPY/` and put moomoo **before** Yahoo in `drop_duplicates`. If OpenD or another job ever drops `2026-12.parquet` into that folder later, moomoo bars will silently replace Yahoo bars on already-scored forward days, shifting the 60-day rolling thresholds and firing mismatches across every book. **Fix:** cap the moomoo glob at `<= "2026-11"`.
5. **Half-days (`24 Dec 2026`, `27 Nov`) & DST (14 Mar 2027):**
   * Half-days close at `13:00 NY`, so `closed` (`now >= 970`, [ag_a17_fetch_bars_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_fetch_bars_train2_v1.py#L43)) passes at `22:12 UTC`; `A17/b/c` exit open trades at `L_d - 1` cleanly and `CTL` emits ~12–13 decisions instead of 24. (One edge case: if a bizarre ultra-short day had 0 complete `(m-14, m, m+1, m+16)` windows, `CTL` wouldn't emit a row and `behind=1` would stick.) DST in March 2027 moves `22:12 UTC` from `17:12 NY` to `18:12 NY` (later, not earlier), so it is safe.

---

## Audit Question 2 — Is `clean_volume` Sound, and What Would I Do Instead?

[clean_volume](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_fetch_bars_train2_v1.py#L47-L64) got `Arm S` from `0.874` to `0.9932` on 4 calm November days, but the `0.0032` margin over `0.99` is razor-thin and the rule has four real structural flaws:

1. **The `16:00` closing auction bar (`m == 960`) is NOT cleaned** (`elif m[i] != 960`, [L59](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_fetch_bars_train2_v1.py#L59)). Yet [ag_a16_prep_symbol_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L485) (`med_vol20`) and [L531](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L531) (`v5 = pd.Series(v1).rolling(5).sum()`) roll **across day boundaries**. At `09:31`, `v5` sums yesterday's uncleaned `16:00` closing-auction spike — and in [ag_a17b_net_lib_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17b_net_lib_v1.py#L48-L54), `OFFS5` clamped to `day_start_rth` repeats `X5m[09:31]` **six times** at `09:40` (five times at `09:45`) inside `Arm S` and `TQ`'s 8-step sequence!
2. **Hard `40x -> 1x` cliff with `20x–40x` leakage.** Moomoo's 99.9th percentile ratio is `20.3x` ([ag_a17_feed_check_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_feed_check_train2_v1.py#L33)). Yahoo block prints between `20x` and `40x` pass completely untouched — shifting within-day session VWAP ([ag_a16_prep_symbol_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L501-L505), `X1m` col 9 across all 24 sequence bars) for the **rest of the session** — while `41x` snaps discontinuously down to `1x`.
3. **`open_factor = 0.184` comes from 4 calm days (`0.13` to `0.28`, a `2.2x` spread).** On opex, CPI, or rebalancing opens where the auction share jumps, a `2x` miss on `09:31` volume distorts session VWAP all morning.
4. **No day grouping in `clean_volume` + `i >= 5` skip:** [L59-L60](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_fetch_bars_train2_v1.py#L59-L60) runs over the 7-day Yahoo batch as one array: bars `09:32–09:35` use yesterday's closing-hour bars (including uncleaned `16:00`) as their trailing median on Days `2..7`, and skip block-print cleaning completely if Yahoo ever returns a 1-day batch (`i < 5`).

**What I would do instead (zero outcomes read):**
1. Measure and apply a **`16:00` closing-auction factor** on the exact same 4 overlap days so `v5` and `med_vol20` don't poison the next morning's `09:31–09:45` sequences.
2. Replace the `40x -> 1x` cliff with a **within-day cap (winsorization)** at `min(v[i], 20.0 * trailing_median_non_auction)` matching moomoo's `20.3x` 99.9th percentile, never letting `16:00` enter the trailing median (and seeding the first 5 bars from prior cleaned non-auction bars).
3. Longer-term, once moomoo OpenD is back up, check whether moomoo can supply the daily bars directly for `Arm S` and `TQ` — though do **not** swap feeds mid-ledger without an explicit parity bridge.

---

## Audit Question 3 — Cleaner Start for the 21-Day vs 60-Day Rolling Threshold (Without Scoring Sealed Days)?

**No strictly cleaner start exists for Day 1 (`2 Dec`), and trying to backfill would be worse.**
* Backfilling the 39 missing warm-up days from `Feb–Apr 2026` validation scores (strictly `<= 30 Apr 2026`, touching zero sealed days) would be **worse** than the 21-day November warm-up: every book was early-stopped and had its quantile picked on `Nov 2025 – Apr 2026`, so those in-sample validation scores can sit shifted relative to 7-month-later live scores, distorting the trade rate in Dec–Jan.
* **Best clean handling (keep `COUNT_FROM = 20261202`):** keep the 21-day warm-up as written, flag the first ~39 counted sessions (days with `< 60` prior scored days, roughly through late Jan 2027) in the summary, and report **"full-60-day-window days only"** alongside the all-counted-days line at every read.

---

## Audit Question 4 — `K1` (Kronos Zero-Shot) Audit

* **Fidelity to `PREREG K1`:** **Clean.** Checked [k1_prep_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/k1_prep_train2_v1.py), [k1_kronos_modal_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/k1_kronos_modal_v1.py), [k1_score_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/k1_score_train2_v1.py), and [k1_results_v1.json](file:///D:/0dte/ibkr_analysis/anatomy/k1_results_v1.json): exact 400-bar causal input (`g-399..g`), 15-minute ahead prediction, `11,040 = 460 × 24` decisions (`09:45–15:30`, `1 Jul 2024 – 30 Apr 2026`), `+1m` entry (`c[g+1]`), `15m` exit (`c[g+16]`), strictly one position at a time (`busy_until = mm[i] + 16` with `mm[i] > busy_until`, [k1_score_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/k1_score_train2_v1.py#L33-L34)), and `B.rolling_thr(dt, |score|, 0.90)` over 60 days (`min 20`).
  * Two tiny notes (neither affects the result): (a) random-side draws ([L62](file:///D:/0dte/ibkr_analysis/anatomy/k1_score_train2_v1.py#L62)) flip coins independently per trade rather than clustered by day (slightly generous to Kronos, which is why `above_random_draws_pct = 96.2%` while day-clustered `t = 1.32`); (b) [k1_prep_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/k1_prep_train2_v1.py#L24) checked `m+1..m+16` exist but not `m-14`, which was harmless here because moomoo SPY had all 24 decisions on all 460 days (and [ag_a17d_control_reversal_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17d_control_reversal_train2_v1.py#L24) already fixed this with an explicit `(d, m - 14) in o` check).
* **Momentum / reversal controls:** **Fairly computed.** `mom = c[g] / o_[g - 14] - 1.0` ([k1_score_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/k1_score_train2_v1.py#L23)) measures the exact `09:30 -> 09:45` 15-minute move staying inside the day; momentum (`-13.10c`, `t = -1.73`) and reversal (`+13.10c`, `t = +1.73`) are exact mirrors on 919 trades / 291 days.
* **`"NO LEAD"` verdict:** **100% right.** Across all 11,040 decisions, rank correlation was `-0.0109` (negative in both halves: `-0.0066` / `-0.0165`), hit rate was `48.88%`, it forecast "down" `66.7%` of the time, second-half trades fell to `+3.27c`, it trailed plain reversal (`+12.24c` vs `+13.10c`), and even on volatility/range it trailed plain last-15m range (`0.617` vs `0.720`).
* **Should `"+13.10c"` for plain reversal be treated as more than a control?** **No.** (1) `t = 1.73` (`p ≈ 0.08`) over a 22-month volatile span (`sd = 191.6c`), with second half `+7.63c` (under the `9c` 1DTE cost); (2) **already tested and failed over 8 years** in `Cycle 21` Signal 1 (0 cells found on `2019–2023`, [CYCLE_LOG_0dte_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L825), [L880-L884](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L880-L884)), `Cycle 24` (`+5.7c` then `+3.2c`, [L1110](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L1110)), and [ZDTE_INVENTORY_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L83) / [L93](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L93) (rows 12, 22, 54, 55). Keeping it strictly as the `A17d` control is right.

---

## Audit Question 5 — Should the Read Rule for 4 Books + Control Be Tightened Before Day 1?

**Yes — two concrete tightenings before `2 Dec` closes:**

1. **Multiple-testing bar for the 4 books (`T, S, TS, TQ`):** [PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md#L29) notes the ~4x luck inflation as prose, but leaves every book at single-test `t >= 2.0` across repeated reads (`60, 120, 180` days), which raises the family-wise false-pass chance to `~10–12%`. **Tightening:** keep primary book `T` (`A17`) untouched at `t >= 2.0`, require **`t >= 2.5`** (Bonferroni across 4 books: `4 × 0.0062 ≈ 2.5%`) for secondary books `S`, `TS`, `TQ` to earn the next stage, and make **beating `CTL` (`A17d`)** part of the formal pass gate (not just a separate claim).
2. **Real apples-to-oranges bug in `A17d`'s daily paired comparison ([PREREG_2026-12-02_ag-a17d-control-plain-reversal_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-12-02_ag-a17d-control-plain-reversal_v1.md#L20)):**
   * `T, S, TS, TQ` cap at **2 trades/day** (`~0.5–1.5/day`), while [ag_a17d_control_reversal_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17d_control_reversal_train2_v1.py#L28-L33) has **no daily trade cap** (`K1` averaged `2.0/day` and can fire 4–8 trades on a volatile day).
   * Comparing **raw** daily `pnl_c` sums (`book minus CTL`) ignores that `CTL` pays `2×–4×` as much spread and commission on busy days!
   * **Fix before Day 1:** define the paired day-by-day `book minus CTL` difference on **net-of-cost daily P&L** (`pnl_c - 9.0 * trades` for the 1DTE books vs `pnl_c - 5.7 * trades` for 15m 0DTE `CTL`, and also show `9.0` for both + per-trade net mean).

---

# 2. Verdict on Claude's Three Candidates (`A`, `B`, `C`)

### Candidate A — Many names instead of one index (`REVIEW_INDEPENDENT` §D2 cost map on `178`-stock `0–7 DTE` files)
* **Verdict: Worth a plan — strictly as a free, pre-2024 cost-map kill-gate ONLY (needs your OK first because it is outside SPY/SPX).**
* **Why not already tested:** `Cycles 34, 35, 43` tested SPY-style dip/earnings triggers on only `7–17` mega-cap names; nobody has measured random-side `round-trip option cost / typical move` across the `178`-stock archive ([REVIEW_INDEPENDENT_2026-12-01_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/REVIEW_INDEPENDENT_2026-12-01_v1.md#L129)). Single-index trade count is the binding ceiling on the scoreboard (`~0.9–1.3` vs `4.6`).
* **Plan outline (not a full plan):**
  1. **Schema check first on pre-2024 files only** (the `2024+` `*_dte0to7_2024.parquet` part stays strictly sealed): verify that the files carry real **bid/ask quotes** (not trade-only OHLCV bars); stop immediately if no bid/ask exists.
  2. For each name with liquid ATM `1–7 DTE` options, compute random-side (`0.5 Call + 0.5 Put`) crossed round-trip cost (`(ask - bid) + \$1.40` commission, translated to underlying move via ATM delta) divided by the stock's typical 1-day and 5-day move.
  3. **Kill-gate:** if fewer than `10` names sit at or below SPY's cost-to-move ratio (`~0.05` on a 1-day move), report the table and close `D2` without touching any signal or any `2024+` file.

### Candidate B — Cost against move size by how fast the market is moving
* **Verdict: Worth a plan — as a free, signal-free measurement on already-open option quotes (strictly excluding `May–Oct 2026`).**
* **Why not already tested:** [ag_a4_cost_map_spy_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a4_cost_map_spy_v1.py#L316-L367) sliced cost only by contract, hold, half-period, and time of day — **never by realised volatility decile**. And there is already strong evidence the ratio shifts hugely: in `Cycle A7` ([CYCLE_LOG_0dte_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L1175-L1183)), when March realised vol jumped `1.71×` above January (`0.84%` vs `0.49%`), SPY 0DTE ATM spread shrank from `1.62%` to `1.08%` of premium and fixed `\$1.40` commission shrank from `1.39%` to `0.83%`. That directly tests whether `A15/A16`'s volatility scaling (`s_row = median_vol / vol`, [ag_a17_final_tree_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a17_final_tree_train2_v1.py#L24)) was pushing **against** the economics by shrinking fast days.
* **Plan outline (not a full plan):**
  1. Using only open, already-seen quote sets (`2016–2023` SPY 0DTE, `Apr 2023 – Apr 2026` SPX `0DTE/1DTE` in `friend_spx`, and `Nov 2025 – Apr 2026` SPY `0DTE/1DTE` — **`May–Oct 2026` never touched**), bucket every 5-minute clock point into tenths (deciles) of strictly causal trailing 30-minute realised volatility (and separately by prior-day VIX tenth).
  2. For random-side (`0.5 Call + 0.5 Put`) ATM `0DTE` and `1DTE` entries at `15m` and `60m` holds, measure: (a) crossed all-in round-trip cost in SPY/SPX cents (`spread + \$1.40` / `\$2.60`), (b) typical `15m` and `60m` absolute underlying move `E[|move|]`, and (c) the resulting **break-even hit rate** `50% + cost / (2 × E[|move|])` per decile.
  3. **What it settles:** tells us immediately (zero model fitting) whether fast-tape windows meaningfully lower the required hit-rate bar (say from `57%` down to `52%`), or whether spreads widen proportionally so volatility conditioning is a dead lever.

### Candidate C — Owner's flat-trend stay-out rule (forward-only tag)
* **Verdict: Not worth a plan (partly checked already, already inside model inputs, and statistically powerless on forward days — at most a 1-line descriptive tag at read time).**
* **Evidence:**
  1. [REPORT_2026-11-30_owner-strengths-weaknesses_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/REPORT_2026-11-30_owner-strengths-weaknesses_v1.md#L158) already checked your own trade log on this exact question: *"Sideways days vs wide days for calls: no difference that survives size"* (puts on wide days were larger, [L43](file:///D:/0dte/ibkr_analysis/anatomy/REPORT_2026-11-30_owner-strengths-weaknesses_v1.md#L43)).
  2. [ZDTE_INVENTORY_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L86) (row 15) and [L212](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L212) (§3i) already found Layer-1 trend-state / regime gates fail out of sample.
  3. Every cue named — `d_stack` (EMA 8/20/60/120/250 stack), `h1_slp`, `h4_push`, `b240p`, `bdp`, `bw5_r` — is **already inside `Xctx`** of all four forward books ([ag_a16_prep_symbol_train2_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_a16_prep_symbol_train2_v1.py#L284-L343)).
  4. Splitting 60–180 forward days in half yields a standard error of `~30–40c` per subset — nowhere near enough power to separate flat from trending days within a year.
* **If you still want it logged for free (no plan, no trade change):** one fixed, strictly causal definition built purely from already-saved `Xctx` columns at decision time is `flat_trend = (abs(d_stack) <= 2) and (abs(h1_slp) < 0.35) and (abs(h4_push) < 0.50)` (EMA stack not fully aligned, 1-hour slope flat, 4-hour candle inside half an ATR), reported once per read as a two-row table with no pass/fail rule attached.

---

# 3. Up to Three Things That Might Be Better

Every single-index intraday direction family (`15–60m`), overnight ES/gap family, calendar/Fed/holiday eve, Mag-7 pre-earnings run-up, and EOD SPX option-surface signal has been tested across Cycles `0–44` and `ZDTE_INVENTORY`. What genuinely has **not** been tested yet comes from three different structural mechanisms: (1) post-announcement breadth after IV crush, (2) inverted volatility-ETN skew + contango roll on defined-risk puts, and (3) `Z14`'s unfinished midday real-SPX spread/package-fill test. *(Note: Ideas 1 and 2 are outside SPY/SPX; Idea 3 is defined-risk option selling, which you previously set aside — all three wait for your decision.)*

---

### Idea 1 — Post-Earnings Announcement Drift (`PEAD`): buying post-IV-crush options (`D+1` open to `D+5`/`D+10` close) after large earnings gaps across `~150–178` liquid stocks

* **What:** Enter the morning *after* an earnings release (`D+1` open -> `D+5` or `D+10` close) in the direction of a large (`>= 1.5` daily-ATR) beta-adjusted earnings gap across `~150–178` optionable stocks, buying options right *after* implied volatility collapses rather than into peak pre-earnings IV.
* **Nearest earlier test & why this differs:** `Cycle 43` ([CYCLE_LOG_0dte_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L2442-L2464)) tested only 7 mega-caps (`Mag 7`) and only **pre-earnings / through-earnings** windows (`RUNUP`, `THROUGH`, `RUNUP5`, where option IV is most expensive; `-0.02%` in `2022–2026`); the earlier `D:\0dte\mag7` tests were also pre-earnings ([ZDTE_INVENTORY_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L149), [ag_HANDOVER_CLAUDE_2026-12-01_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_HANDOVER_CLAUDE_2026-12-01_v1.md#L95)). This tests **post-announcement continuation** across `~20×` as many names (`~120–150` staggered, low-correlation events per year) when options are cheapest (post-crush).
* **Data already on disk & sealed status:** Free SEC EDGAR `8-K` Item `2.02` timestamps (already proven in `Cycle 43`, [L2444](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L2444)) + free Yahoo daily bars (`2015–2026`, unsealed) for Stage 1. Stage 2 (only if Stage 1 passes and Candidate A's cost map passes) would use only the **pre-2024** files of the `178`-stock archive (`2024+` `*_dte0to7_2024.parquet` stays sealed; `May–Oct 2026` SPY untouched).
* **First cheap test & expected `t`:** Free daily Stage 1 (`2015–2026`, splitting `2015–2021` vs `2022–2026` and mega-cap vs non-mega-cap): beta-adjusted `D+1` open -> `D+5` / `D+10` close return after a `>= 1.5`-ATR earnings gap, clustered by earnings date. On `~1,000–1,200` events (`~450` in `2022–2026`) with `~4.5%` 5-day SD, a `+0.50%` drift gives expected **`t ≈ 3.5` overall (`t ≈ 2.3` in `2022–2026` alone)** — a real pass/fail test, not a weak measurement.
* **What would close it:** Day-clustered `t < 2.5` overall, OR `2022–2026` mean `<= +0.15%`, OR Candidate A's cost map showing single-stock option spreads eat the drift.
* **Honest estimate of clearing real costs on new days:** **15–20%** (strongest structural combination of high breadth + post-crush IV, tempered by post-2021 earnings-anomaly decay seen in `Cycle 43` and single-stock spreads).

---

### Idea 2 — Defined-risk `VXX` put debit spreads (`7–21 DTE`) after `VIX > VIX3M` backwardation spikes

* **What:** Buy defined-risk `VXX` (`7–21 DTE`) put debit spreads (or long puts — never naked shorting, max loss strictly capped at debit paid) on the first causal turn after a volatility backwardation spike (`VIX / VIX3M > 1.05` and/or `VIX >= 25`), aligning with spot-VIX mean reversion, contango roll decay, and inverted `VXX` put skew (cheap puts vs rich crash-hedge calls).
* **Nearest earlier test & why this differs:** `VXX`/`VIXY` and `VIX9D`/`VIX`/`VIX3M` were tested only as **inputs to SPY** ([ZDTE_INVENTORY_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L106) row 34; `Cycles 12, 21, 24, 37`; `A15`; `A16` Arm E); **`VXX` options were never traded**. When buying SPY calls on panic dips, post-panic IV crush destroys `~25%` of option premium ([ZDTE_INVENTORY_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L285)); a `VXX` put debit spread reverses the skew direction and caps risk at the debit paid. *(Overlap check required: severe spikes overlap SPY `Trigger A` crisis episodes, so Stage 1 must split `Trigger-A` vs non-`Trigger-A` spikes separately.)*
* **Data already on disk & sealed status:** `train2:~/mm/in/moomoo/1m/VXX/` (`2018–2026`), `train2:~/mm/oos/VIX_History_ext.csv`, `train2:~/mm/ag_work/a16_inputs/VIX9D_History.csv` & `VIX3M_History.csv`, plus free Yahoo `VXX`/`VIXY` daily closes (`2018–2026`, unsealed; zero sealed SPY/SPX data touched). Stage 2 real `VXX` option quotes are **not** on disk and would only be proposed (with an exact Databento cost quote for your approval) if Stage 1 clears a high bar.
* **First cheap test & expected `t`:** Free Stage-1 underlying yardstick on `VXX` (`2018–2026`, plus VIX front-month proxy `2009–2017`): `5`-day and `10`-day `VXX` return after `VIX / VIX3M > 1.05` once `VIX` posts its first lower close, clustered by episode and split into `Trigger-A` vs non-`Trigger-A` episodes. Across `~60–80` distinct episodes (`2018–2026`) with `~20%` 10-day `VXX` SD, a `-7%` mean drop gives expected **`t ≈ 2.3–3.0`** (`t ≈ 3.5+` back to `2009`).
* **What would close it:** Episode-clustered `t < 2.0` on `VXX` underlying drop, OR non-`Trigger-A` episodes flat (meaning it adds no independent bets beyond SPY `Trigger A`), OR Stage 2 real `VXX` put-spread quotes showing put-call parity already prices the full expected drop into the option chain.
* **Honest estimate of clearing real costs on new days:** **10–15%** (real structural roll and inverted skew, but the classic trap is that `VXX` option forward prices already discount expected VIX mean reversion; only real quotes in Stage 2 can confirm whether any net edge remains).

---

### Idea 3 — Midday (`12:00` / `14:00` NY) cash-settled `SPXW` `0DTE` OTM credit spreads & iron condors on `friend_spx` + complex-order package-fill threshold *(defined-risk selling — requires your OK to reopen)*

* **What:** Run `Z14`'s unfinished real-SPX step — `12:00` and `14:00` NY cash-settled `SPXW` `0DTE` OTM call credit spreads (`CCS`) and iron condors (`IC`, `z = 1.0`, `20`-point wide = `\$2,000` max risk, `\$0` exit crossing and `\$0` exit commission) on full-day real `SPXW` quotes now on disk, measuring both `100%` leg-crossed P&L and the exact CBOE complex-order package-fill fraction (`REVIEW_INDEPENDENT` §D3) needed to keep the `0DTE` variance premium.
* **Nearest earlier test & why this differs:** `Z14` ([PREREG_2026-11-26_zdte-search_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-11-26_zdte-search_v1.md#L946-L960)) found `44/54` settlement cells positive (`18/18` at `14:00`, `+2.6%` to `+8.6%`) on 1 year of SPY stand-in and explicitly left earlier entries on real SPX quotes unfinished because `friend_spx` was not yet on disk ([ZDTE_INVENTORY_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L56), [L326](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_INVENTORY_2026-11-26.md#L326)). `Cycle 10 / Z15` ([CYCLE_LOG_0dte_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/CYCLE_LOG_0dte_v1.md#L271-L289)) tested only `15:00` and `15:30` (widest spread vs smallest remaining credit), and `Cycle 5b` closed SPY ATM iron butterflies early at `15:55` (paying 8 crossings). Both `Cycle A4` ([ag_HANDOVER_CLAUDE_2026-12-01_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_HANDOVER_CLAUDE_2026-12-01_v1.md#L40)) and Almeida et al. ([ZDTE_LITERATURE_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_LITERATURE_2026-11-26.md#L140)) show **`12:00–14:00` is simultaneously SPX's tightest spread window and peak variance-premium window**.
* **Data already on disk & sealed status:** `train2:~/mm/gex/friend_spx` (`3 Apr 2023 – 29 Oct 2026`, `09:30–16:00` SPXW `cbbo-1m`, strikes within `±5%`, cited in [PREREG_2026-12-02_owner-fill-cost_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-12-02_owner-fill-cost_v1.md#L52)). Restrict strictly to **`Apr 2023 – Apr 2026` (`~765` days)** so `May–Oct 2026` stays untouched and sealed.
* **First cheap test & expected `t`:** Free `train2` CPU replay across `~765` non-Fed days (`Apr 2023 – Apr 2026`), `20`-point wide spreads (`\$2.60` / `\$5.20` entry commission, cash-settled at `16:00` official close): 4 fixed cells (`12:00`/`14:00` × `CCS`/`IC` at `z = 1.0`), reported at `100%` leg-crossed, `50%` complex-order fill, and mid, plus the exact break-even crossing fraction. On `~765` days with `~25%–35%` per-trade SD on risk, a `+2.5%` net edge gives expected **`t ≈ 2.0–2.7`** (real pass/fail power before any 1-lot live complex-order test per [REVIEW_INDEPENDENT_2026-12-01_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/REVIEW_INDEPENDENT_2026-12-01_v1.md#L131)).
* **What would close it:** Net mean `<= 0%` even at `50%` package fill (or negative in one of the yearly splits, confirming Vilkov's Aug 2026 warning in [ZDTE_LITERATURE_2026-11-26.md](file:///D:/0dte/ibkr_analysis/anatomy/ZDTE_LITERATURE_2026-11-26.md#L40)), OR your decision that defined-risk selling stays off the table.
* **Honest estimate of clearing real costs on new days:** **5–10%** if filled at `100%` single-leg crossing; **20–25%** if CBOE complex-order book package fills clear at `<= 50%` of the legs' spread (which can only be verified later with live 1-lot orders).
