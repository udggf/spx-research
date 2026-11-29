# PREREG 2026-11-27: the owner's 98 Replay Desk calls, priced on real same-day option quotes (v1)

Filed 2026-11-27 22:36 AEST (clock read with Python zoneinfo), BEFORE any result. Owner: "yes run it" (would his own calls have made money on
real options after the bid / ask). Research only.

## Data
- Calls: the owner's 120 Replay Desk decisions (`replay_desk_answers\`, incl. his two fixes m109 / m115); 98 are Buy / Sell, each with his own
  holding time (5 / 15 / 30 / 60 min). Real dates and decision minute t from `paper_bots\replay_desk_key_v1.json` (local only).
- Quotes, one-minute bid / ask:
  - dates up to 2023-12-31: SPY same-day options (train2 `~/mm/in/opra_0dte`, cbbo-1m, a row stamped T = the quote at T);
  - dates from 2024-01-01: SPXW same-day options (train2 `~/mm/gex/friend_spx`, cbbo-1m).
  - Before Nov 2022, SPY listed same-day expiries only on Mon / Wed / Fri: moments on other days have no same-day option and are left out
    (reported, not replaced by a longer expiry).
- Privacy: only (date, minute) pairs go to train2 to cut the quotes; the owner's directions stay on the laptop.

## Trade rule (fixed now)
- Buy -> the call, Sell -> the put, strike nearest the underlying at the decision (SPY: the clean 1-minute close of bar t-1; SPX: put-call
  parity at the quote stamped t+1, i.e. K + call mid - put mid at the strike where |call - put| is smallest).
- Entry at the ASK of the quote stamped t+1 (one minute after the decision). Exit at the BID of the quote stamped t+1+h (h = his holding time);
  if that minute has no two-sided quote, the last one before it. A quote with bid <= 0 at exit counts as 0.
- Return = (exit bid - entry ask) / entry ask, % of premium. Also reported: mid to mid (no spread), and $ per contract (x100).
- Commissions not included (about $0.65 a contract plus exchange / index fees: reported separately as a note).

## Controls and pass rule
- Placebo: the same moments, contracts chosen the same way, same holding times, random Buy / Sell (10,000 runs), ask in / bid out.
- **Pass (worth forward paper):** mean return after the bid / ask > 0, AND above the 95th percentile of the placebo means, AND still > 0
  without the 2 best trades. Otherwise: his direction calls do not pay for same-day options as they are.
- Also reported (no verdict): by period (m000-m068 vs m069-m119, the 4h / D charts), by holding time, buys vs sells, SPY vs SPX part.

## RESULT (2026-11-27 ~22:38 AEST; `owner_calls_options\price_owner_calls_v1.py` -> `owner_calls_priced_v1.csv`)
Priced 74 of the 98 calls (49 SPY 2018-23, 25 SPX 2024-25; 24 fell on days without a same-day expiry or quote). Entry spread median 1.6% of mid.
**Pre-registered verdict: FAIL.** Mean +2.2% of premium a trade after the bid / ask (mid +4.8%), win 35%, median -9.0%; random Buy / Sell on
the same moments matched or beat it 11.3% of the time (needs < 5%); without the 2 best trades -3.4%.
Not pre-registered (read as leads only): before the 4h / D charts (m000-m068) 38 calls -7.1%; with them (m069-m119) 36 calls +12.1%
(placebo 1.3%), +2.2% without the 2 best (+258%, +103%); 60-min holds 34 calls +11.2% (placebo 5.4%) vs 5-min holds 28 calls -8.0%;
with 4h / D AND 60 min: 20 calls +22.1% (placebo 1.0%), +4.5% without the 2 best. Commissions not included.
