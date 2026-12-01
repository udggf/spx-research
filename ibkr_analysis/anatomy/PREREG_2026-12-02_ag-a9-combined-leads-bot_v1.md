# PREREG Cycle A9: Combined-Leads Minute-by-Minute State-Machine Bot (`Combined-Bot v1`)

Filed **2 Dec 2026 08:25 AEST** (clock-read) and **committed to git BEFORE any Cycle A9 code is run**.
Assigned directly by the owner:
1. Combine the proven leads/strengths from each of the earlier bots (`Step Zero` Wait shield, `TP3/A8` + `MB1.1` Two-Playbook routing + all 5 missing layers, `v3` `BandWalk_EMA5` runner hold, `v4` chop-box shield, `Cycle 28` / `Exit Bot` fast loser invalidation) into **one unified minute-by-minute bot** first, before revisiting calm-replay imitation.
2. **No artificial 15-minute exit & no 5-minute grid / forced trade quota:** Scan **every 1-minute close** continuously (`09:40–15:45` NY); default when flat is **`UNCERTAIN -> WAIT`** (0 trades on an uncertain day is normal); default when open is **`HOLD`** unless underwater invalidation cuts the loser fast (zero "hold and hope") or `BandWalk_EMA5` / `5m`-mid / HTF-climax harvests the winner.
3. **Zero real-money trades (`moomoo` or `IBKR`) used in formulation or fitting:** Real-money records reflect emotional aggression and hope-holding on losers; strategy formulation uses **0 real trades**, and follow-on alignment is checked strictly against **calm, non-emotional Replay / Playback (`excluded != true`) / SPX (`s000–s044`)** decisions.

---

## 1. Nearest Earlier Tests & Why This Differs
- **Nearest earlier tests:**
  1. `Step Zero` (`stepzero_teacher_v1.py`, git `b12aedc`: `+0.93c` on `2018–Jul 2024`, `+0.39c` on `Aug 2024–Apr 2026` at fixed `15m`; Wait gate beat random timing by `+5c` at `p = 0.004`, while omitting `forming 4h/D`, `NEW0`, `1h flip`, and `2–3 bar rejection`, firing `3.5/d` into a rigid `15m` exit);
  2. `Cycle A8` (`ag_a8_selective_two_playbook_v1.py`: `+3.03c` at `15m`, `+1.75c` on crude `60m` `5m`-20MA, evaluated only on a `5m` grid with top-quantile daily trade forcing and mixed `moomoo` training clicks);
  3. `Colab v3 Encoder + BandWalk_EMA5` (`AUDIT_2026-11-29_ag-v3-stage2_v1.md`: `BandWalk_EMA5` runner held moves cleanly, while the encoder alone inverted reversal puts `0.303` side AUC);
  4. `Cycle 28` (`cycle28_owner_entries_exit_v2.py`: rigid `15m` `E3` saved `$28,800` on IBKR losers while turning `+$9,264` `moomoo` profit into `-$1,439` by chopping off working runners at minute 15).
- **Why Cycle A9 differs (one frozen rule-set, zero parameter search):**
  1. **1-minute continuous clock (`09:40–15:45` NY) with pure certainty gating** (zero forced daily quota).
  2. **All 5 missing layers included alongside `Step Zero` + `v4` shields:** `forming 4h/Daily` push & rejection tails, `1h/4h NEW0` oversold/overbought zones, `1h candle flip`, `2–3 bar flush -> wick -> stopped extremes -> reclaim`, `30m` trend alignment on pullbacks, and dead-chop bandwidth/crosses shield.
  3. **Asymmetric Anti-Hope Stop + `BandWalk_EMA5` Runner Hold (NO 15-minute timer):**
     - **Fast anti-hope cut:** immediate `+1m` exit if `1m` close breaks entry 10-bar swing low/high (`-0.15 ATR_1m`) OR if after `>= 4m` the trade is **underwater (`move < 0`)** AND closes across `1m` 20MA for 2 consecutive bars.
     - **Uncertain / developing above support:** **`HOLD`** (no 15m guillotine).
     - **Winner harvesting:** once `5m` band reaches `>= +0.85` (`BandWalk` armed), trail `5m EMA5` (`ema25_1m`, 2 closes) or take climax at `1h` band `>= +1.05` stall; once green `>= +0.50 ATR_15m`, trail `5m` middle line (`ma100_1m`, 2 closes); EOD flat at `15:55` NY.
     - Reported side-by-side against fixed `15m` and `E3` (`15m` cap) **on the exact same entries** to isolate the effect of removing the 15-minute exit.

---

## 2. Blocks, Primary Contract, Expected `t`, and Pass Bars
- **Chronological blocks on `train2` (`nice -n 10`, pure market data):**
  - **Block A (`2018-12-03 .. 2024-07-31`, ~1,420 market days — pre-owner-history):** Primary index yardstick (`+1m` entry & `+1m` exit fill delay).
  - **Block B (`2024-08-01 .. 2025-10-31`, ~315 market days):** Out-of-era index confirmation.
  - **Block C (`2025-11-03 .. 2026-04-30`, ~122 market days — real OPRA quotes):**
    - **Pre-committed primary option contract:** **`SPY 1DTE ATM`** (chosen *before* running because runner holds of `20–90m+` avoid `0DTE` theta decay; `SPY 0DTE ATM` reported alongside), `ask` in at `t + 1`, `bid` out at `exit_m` (`+1m` after exit signal), `missing / <= 0 bid = $0.00`, **`$1.40` round-trip commission per contract**, every drop counted.
  - **`May–Oct 2026` (`2026-05-01 .. 2026-10-30`):** **KEPT SEALED** during this test; opened **only** in a separate follow-up if Block A AND Block C both clear their bars below.
- **Expected `t` (written first):**
  - At `~0.4` to `1.0` high-conviction trades/day (`~600–1,400` trades in Block A; `~50–120` trades in Block C), a 20–60m SPY move has `SD ≈ 180c` (`SE ≈ 5.0–7.0c` in Block A), so a true `+15c` lean gives **`t ≈ 2.2` to `3.0`** in Block A; on `1DTE` options (`SD ≈ 25%` of premium, `SE ≈ 2.5–3.5%` in Block C), a true `+6%` net edge gives **`t ≈ 1.8` to `2.4`**.
- **Bars (to earn one read of `May–Oct 2026` + forward paper):**
  1. **Block A (`2018–Jul 2024`):** State-machine SPY mean **`>= +12.0 cents`** at `$680` with day-clustered **`t >= 2.5`**, positive w/o best 5 days, and beating `>= 95%` of `500` random-minute draws (same days, sides, and hold durations).
  2. **Block B (`Aug 2024–Oct 2025`):** State-machine SPY mean **`>= +5.7 cents`**.
  3. **Block C (`Nov 2025–Apr 2026`, `SPY 1DTE ATM` real quotes after `$1.40` comm):** Mean net return **`> 0%`** with day-clustered **`t >= 2.0`** and positive w/o best 3 days.
- **Calm-Replay Alignment Diagnostic (descriptive, laptop `< 2 s`, totals only, saved to `ag_a9_calm_replay_alignment_v1.json`):**
  - Score `Combined-Bot v1` against calm non-emotional desk/playback labels (`Playback` `excluded != true`, `Replay`, `SPX s000–s044`, `Teach-back`; **zero `moomoo` or `IBKR` real trades**) beside two 1-line baselines (`close vs 1m 20MA`, `close vs 1h 20MA`) to map the exact disagreement gap for the next calm-replay imitation stage.
