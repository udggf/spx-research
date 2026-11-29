# Route 3: calling SPY's whole next session (open to close) from what is known at 09:30 (pre-registered)

Filed 2026-11-26 11:22 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Keep going" (direction research; route 3 was the
remaining planned direction route). Uses daily data only, so the 2024-25 minute holdout is not touched. Research, not advice.

## Known before (disclosed)
Predictability map (19 Nov): next-day direction 0 of the daily cells passed (DIX and past returns were tested); gap fades failed; the
2-day RSI dip works over several days, not reliably for one session. Asian same-day returns were never used.

## Data
SPY daily open / close 1993-01 .. 2026-11-20 (`stitched_daily_now.csv`), VIX daily, and the Nikkei 225, Hang Seng and ASX 200 daily
closes (Yahoo files on train2 `~/fwdD/hist`). The Asian sessions dated D close before 09:30 New York time on date D.

## Inputs at 09:30 on day D (15, fixed)
SPY overnight gap (open D / close D-1); SPY return on D-1; 5-day return to D-1; 2-day RSI sum at D-1; close D-1 against its 200-day and
5-day averages; VIX close D-1, its 1-day change, its 1-year rank; Nikkei, Hang Seng and ASX close-to-close returns dated D (0 and a flag
when that market was shut); Monday; Friday; last or first trading day of the month.

## Target, split, models
SPY up from the open to the close of day D. **Fit 1994-2013, read 2014-01 .. 2026-11-20** (the model and the Asian inputs are new to all of it).
Models: logistic regression (inputs standardised, C = 0.1) and LightGBM depth 2, 200 trees, learning rate 0.03, 50 days a leaf; and
their average (the primary).

## Reading (fixed)
The primary **PASSES** only if on 2014-2026: AUC >= 0.60 (owner's bar), bootstrap 95% interval above 0.50, and AUC above 0.50 in at least
9 of the 13 years. Reported: the most confident 10% of days each way (share up, mean open-to-close move in bp), and each input's weight.
A pass earns an option money test, filed separately.

---

## RESULT (26 Nov 2026 11:22 AEST, clock-read; `next_session_direction_v1.py` -> `optB_out_v1\next_session_direction_v1.json`): FAIL
Fit 1994-2013 (5,030 days), read 2014-01-02 .. 2026-11-20 (3,242 days).
| Model | AUC 2014-26 [95%] | On the fitting years | Years above 0.50 | Most confident 10% "up" days |
|---|---|---|---|---|
| Logistic | 0.503 [0.483, 0.523] | 0.530 | 5 of 13 | up 55.7% (+6.8 bp), base 53.7% |
| Trees | 0.503 [0.483, 0.523] | 0.638 | 6 of 13 | up 53.8% (+0.9 bp) |
| **Average (primary)** | **0.502** [0.481, 0.522] | 0.613 | **6 of 13** | up 56.3% (+1.2 bp) |
- What the models learned in 1994-2013 (0.53-0.64 there) did not carry to 2014-2026. Every input alone is 0.486-0.515 on 2014-26; the best
  are the overnight gap (0.515: a gap up is followed by a slightly higher chance of an up session) and the VIX level (0.512).
- The Asian markets add nothing: Nikkei 0.507, ASX 0.506, Hang Seng 0.494.
**Reading.** The whole next session cannot be called from what is known at 09:30 with these inputs. Route 3 is closed.
