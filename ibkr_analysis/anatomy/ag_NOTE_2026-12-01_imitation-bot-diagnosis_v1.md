# Independent Diagnosis: Why the Imitation Bots Missed the Owner & What Would Learn Him Better (1 Dec 2026, 21:45 AEST, Antigravity)

Saved at the owner's request (*"note this down please"*). Laptop only; aggregate figures only (zero individual trades).
Code & outputs inspected: `bot_tp2_two_part_v1.py`, `bot_tp2_two_part_v1.out`, `PREREG_2026-11-29_two-part-bot-tp2_v1.md`, `PREREG_2026-11-28_must-haves-bot_v1.md`, `must_haves_bot_v1.out`, `PREREG_2026-11-29_method-bot-mb1_v1.md`, `PREREG_2026-11-29_method-bot-mb1-1-reversal_v1.md`.

---

## 1. Core Verdict (Model Design vs. Lack of Replays)
**~80% model & training-label design (not tailored to how the owner thinks), ~20% replay sampling/base-rate design — NOT a raw shortage of replays.** Adding 1,000 random desk clicks into the existing TP2 / Must-Haves setup would fail for the exact same mathematical reasons.

## 2. Four Concrete Code Findings Across TP2, Must-Haves & MB1

1. **Flat linear models (`Z @ w + b`) cannot learn a two-playbook trader (the XOR cancellation trap):**
   - Both `bot_tp2_two_part_v1.py` (`fitlog()`, L2 = 1.0 logistic regression) and `must_haves_bot_v1.py` (L2 = 1.0 one-vs-rest logistic) assign **one global weight per feature**.
   - The owner trades **two opposite higher-timeframe regimes**:
     - *Trend pullback:* 4h/Daily trending up (`htf_band > 0`), 5m dips to middle/lower band -> **Buy**.
     - *Stretched reversal:* 4h/Daily deeply oversold (`htf_band <= -1.0`) with rejection tail -> **Buy**.
   - Averaged in one linear model, higher-timeframe context cancelled out (`htf_band = -0.25 SD` on buys vs sells in `must_haves_bot_v1.out`), leaving the model dominated by last 1-minute candle color (`body1 = +0.60`) and calling Buy/Sell on **95 of 96** moments (`[74, 1, 21]` — only **1** Hold). TP2 already had `1,073` training rows (`533` entries + `365` waits + `175` desk) and still scored `0.480` side AUC on test days.

2. **Static bar `[-1]` snapshots discard the 3–10 bar transition sequence:**
   - `TP2` (`new_feats`) reads `Bollinger`, `RSI`, `MACD`, and `NEW0` at the current bar `[-1]` only.
   - A static snapshot (`5m band = -0.5`) cannot separate a *falling knife passing through `-0.5`* (instant Wait/Put) from a *flush -> long lower wick -> failed new low -> 1m middle-line reclaim back to `-0.5`* (A+ Call).

3. **Unfiltered "Act" labels + biased "Wait" sampling in TP2:**
   - **Noisy positive labels:** All `533` historical US-hours entries were weighted equally as `y = 1` — mixing sniper `< 15m` setups (`+$35,878` aggregate) with rapid chop re-entries and over-held trades (`-$35,781` aggregate; `decompose_v2` expanded 288 merged positions to `557` trips). Imitating *every* click trains the bot on B-/C-grade impulse clicks alongside A+ setups.
   - **Missing quiet-session "Waits":** `TP2` (`lines 108-116`) sampled `waits` **only** `5..30` minutes before an entry on active trade days (`365` waits vs `533` entries = **59% "act now"**), with **zero** samples from full no-trade days or multi-hour midday chop stretches. Evaluated on the full 5-minute test grid (`10:00-15:30`, ~94%+ true Wait), timing collapsed to chance (`AUC 0.482`).

4. **Brittle hard `AND` cutoffs in MB1 (the opposite extreme):**
   - `MB1` required 5 simultaneous hard thresholds (`body/range >= 0.50` passes, `0.49` fails), whereas discretionary chart reading trades off conviction across timeframes (strong 4h/Daily rejection wick at a multi-touch level requires less from the 1m body, and vice versa).
   - **Replay Desk base-rate distortion:** `72 of 96` (`75%`) full-screen desk moments were Buy/Sell clicks, teaching a hair-trigger prior compared with the real ~1–2% session action rate.

---

## 3. Design Requirements: What Would Actually Learn the Owner Better (If Cycle 28 Passes)

1. **Non-linear / two-playbook model**
   - Shallow interaction trees (e.g., depth 3–4 boosted trees with strong regularization) or explicit **two-playbook gating** (*HTF Trend-Pullback* vs *Multi-TF Stretched Reversal*) — **never** a single linear logistic regression (`Z @ w + b`) and **never** unregularized 5-way hard `AND` cutoffs.

2. **Short transition features over the last 3–10 bars**
   - Encode the *trajectory*, not just bar `[-1]`: band flush -> rejection wick ratio -> failed lower low / higher low over 3–10 bars -> 1m/5m middle-line reclaim, plus forming 4h/Daily candle shape (open-to-now direction and tail vs body).

3. **Selective teacher labels & true session Wait base rate**
   - Weight or filter positive training labels to the owner's **clean A-game entries** (e.g., verified under Cycle 28's disciplined E3 exit; exclude rapid chop re-entries).
   - Train "Wait" against **full-session quiet/chop hours AND near-miss fakeouts** (moments where 2–3 conditions looked close and the owner held off), calibrated to the true ~1–2% session action rate rather than a 59%–75% artificial sample share.
