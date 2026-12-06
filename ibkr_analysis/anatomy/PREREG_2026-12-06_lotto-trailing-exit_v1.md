# PREREG 6 Dec 2026: trailing exits on the lottery tickets (written before any result is computed)

Owner, 6 Dec 2026: "are you failing on lottery because taking profit was an issue?" -> "yep trailing exit". The lottery test (`PREREG_2026-12-06_lotto-tickets_v1.md`,
FAIL) showed fixed targets of 2x-10x all lose about 55% per dollar, while selling every ticket at its best price (hindsight, impossible) would make +148% / +168%:
the value sits in short spikes. A trailing exit tries to catch part of a spike without knowing its top.

## Tickets (unchanged)
The same tickets as the lottery test v2 (`lotto/lotto_tickets_v2.csv`, one per date / time / side): 1-5 cent same-day SPY tickets at 10:00 and 13:00, bought at the
high of the first trade bar starting at or after T; day flags unchanged (ALL, FOMC, VIX25, GAP, DIPNEXT, FAST). Build 2022-2023, check 2024 - 19 Nov 2025.
## Exit (fixed now)
- ARM when a later bar of the session TRADES THROUGH A x the entry (high at least A x entry + 1 cent, whole cents), A = 2 or 3.
- After arming, peak = the highest bar high since (and including) the arming bar. At each bar's close, if the close is at or below (1 - g) x peak, SELL at the
  LOW of the next trade bar (within 15 minutes; else at the late rule), g = 0.30 or 0.50.
- Not armed, or armed but never triggered: sold at the low of the last bar in the session's last 10 minutes, or $0 if it does not trade then.
- Commission $0.65 in, $0.65 out when sold. Bars after the session's close never count. Half days close at 13:00.
## Cells, choice and read (fixed now)
4 exits (A x g) x 2 times x 6 day types = 48 cells. On BUILD the cell with the highest return per dollar among those with at least 15 days is chosen.
PASS: on CHECK (read once) return per dollar above 0 with trailing sales on at least 2 different days. FAIL otherwise. Reported beside: the same cells with the fixed
2x target, and the hindsight best-price bound.
Expectation written now: modest. Spikes in 1-5 cent tickets often reverse within a minute or two, faster than a close-based trail can act, and the fill is the next
minute's low.
## Checks
Independent code review before the run; the entry bar must be found again with the recorded entry price.

## Amendment 1 (6 Dec 2026, after the independent code review: no look-ahead, no unit error; a first run had been made, its output unread and overwritten)
1. The hindsight best-price bound is reported per cell (build and check) as prescribed above.
2. The trail test is in whole numbers (100 x close <= (100 - G) x peak, G = 30 or 50), so exact boundaries trigger.
3. Every entry bar must be found again (asserted before anything is written).
4. The fill bar must start after the decision bar and within 14 minutes of the decision; no duplicate bars per contract and minute.
5. Fills on a single print (high = low, or volume <= 1) are counted, and each cell also reports its return with those sold at the following bar's low (not used in
   the read). Tickets must pass `holdout_2021.keep`.

## RESULT (6 Dec 2026, after Amendment 1 and a fix of the cell filter; train2 `lotto/trail_result_v1.json`): PASS by the written (deliberately loose) rule; break-even in substance
- Entry bars all found again; 3,547 tickets.
- Build 2022-2023: every trailing cell negative and worse than the fixed 2x target (ALL days: trailing -56% to -71% per dollar; fixed 2x -49% to -58%). Best:
  A3_g50_T600_DIPNEXT (arm at 3x, trail 50%, 10:00 tickets the day after a dip-buy signal) -31.0% (21 days, trailing sales on 7).
- Check 2024 - 19 Nov 2025 (read once): +0.5% per dollar, total +$1.65 on 54 tickets over 27 days, trailing sales on 11 days -> PASS by the rule (above 0, 2+ days).
  Without the best day -$145; bootstrap positive 46%; 2024 -60.9%, 2025 +50.8%; with the 2 single-print fills sold at the next low -0.1%.
- Hindsight best-price bound (not achievable): +134% / +163% build, +163% / +174% check on all days; Fed afternoons +219% / +794%.
- Reading: trailing exits do not turn cheap tickets into money; the spikes reverse faster than a close-based trail can sell. The pass is noise around zero and is not a
  trading candidate; at most a forward paper record, the owner's decision.
