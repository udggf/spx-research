# Brief for Antigravity: 29-30 Nov 2026 findings, input for v4

Rules unchanged:
- Do not touch the frozen bots or s045-s079 (not even to look).
- Owner trade rows stay on the laptop and are reported as totals only.
- No paid pulls, no live trading.
- The owner has no trading money now, so everything is research and paper only.

Pre-register before any test.

## 1. v3 audit (full: AUDIT_2026-11-29_ag-v3-stage2_v1.md, BRIEF_2026-11-29_to-antigravity_v3-audit_v1.md)
- **No leak.** Weaknesses:
  - The threshold came from TEST scores.
  - The random-timing null was too narrow. A day-block shift gives p 0.015-0.061.
  - Only 37 owner days were tested.
- **Side AUC 0.303 is real.** The embedding-only model bets against the owner. It is a market-timing model, not a clone.
- **Drop v3+TP2+Sharp36.** It is a long bias: always-long at the same minutes beats it.
- **Real 0DTE options:** +26% to +34% means, but only +0.7% to +1.9% without the best 3 trades.
- **Pending (needs the owner's yes after the prereg):** freeze ONE candidate, Emb_Only + BandWalk_EMA5 with a TRAIN-only threshold, then run one test on the unused days after the cutoff.
  - The encoder weights file (/content/ag_m2_encoder_v3_weights.pt) is not on the laptop.

## 2. Playback Desk early check: FAIL (PLAN_2026-11-29_playback-desk_v1.md)
- 48 charts, 117 entries. Fixed exit E2_15: +0.0125%, against a shifted-timing null of +0.0086%; p = 0.34 (bar 0.2).
- Playback entries do not yet show his real-trade timing edge. **Do not train v4 on Playback alone.**
- The owner finds Playback mentally exhausting. Do not plan anything that needs heavy grinding.
- Excluded charts: 9 (p008), 118 (p117), 297 (p296) and p397 (gambles or tired play), plus every chart marked `excluded` in the DB.

## 3. Owner's real trades (641 US-hours entries; totals only)
- **Holding time:** trades closed in under 15 min made +$34.6k; longer holds lost $22.7k. His exits under real money are the leak.
- **Third call after 2 failed calls in a row:** 28 trades, −$2,992, 50% win. Capped at half size it would have lost $258. Rule: half size max; if it fails, no more calls that day.
- **Quick re-entry within 10 min of a failed call:** 76 trades, **+$12,231**. That is a strength. Never penalise it, and no cool-off rule.
- **Time of day (New York), the strongest lead:**
  - Calls 10:00-11:00: +$15,191 (n 191). Puts 10:00-11:00: **+$11,743** (n 137).
  - Puts at the open, 9:30-10:00: −$6,897 (n 99).
  - Calls 11:00-13:00: −$12,284 (n 52). Puts 11:00-13:00: −$5,262 (n 42).
  - Win rate is about 60% in every slot. The losing slots lose through size of loss, not hit rate.
- **Calls with the last-30-min direction:** +$9,434 (n 127). Against it: −$6,765 (n 127).
- **Caveat:** the time slots and the 30-min split were chosen after looking at this data. They are leads, not proof.

## 4. Playback trades (125 trades, his own exits, SPY move)
- **Direction:** with the last-30-min direction +6.12% (n 74); against it +0.04% (n 51). The first trade per chart is best (+4.56%, 70% win).
- **Biggest losers:** calls held to the 16:00 close, mostly against the 30-min direction. Exits under 5 min lost (−0.75%, 28% win).
- **In Playback (no money) his longer holds did fine.** The 15-minute problem appears only with real money.

## 5. 3YI29 GitHub indicators: FAIL, do not use
- **Daily RSI/KDJ/BOLL stars, the 60-day MA diamond and the forward MA5:** no edge once days are compared with normal days and each sell-off is counted once.
- **Intraday 5m / 15m:** every t below 1. 0DTE calls on the signals did worse than at random bars.
- Files: PREREG_2026-11-30_3yi29-spy-buy-indicator_v1.md.

## What v4 should be (owner: "target my weakness and also learn my strength")
1. **Strength = his entry timing**, mostly 10:00-11:00 in both directions, with the 30-min direction. Learn entries only; never his exits.
2. **Weaknesses are guards, not learned behaviour:**
   - a fixed exit within 15 min (or the pre-tested E2_15);
   - no calls after 11:00 and no puts in the first 30 min (pre-register these as candidates; they came from looking);
   - the third-call half-size cap.
3. **Score only on data not used here:**
   - his post-cutoff Playback charts once there are more;
   - or forward paper.
   - Never the 37 v3 test days again, and never s045-s079.
4. **One pre-registered test per idea:**
   - report the day-block shift null, always-long at the same minutes, and the result without the best 2 days;
   - price real 0DTE options with `claude_spy0dte_quotes_v1.py`, reporting the mean without the best 3 trades.

## What I (Claude) would have done
Not train another big model yet.
1. Pre-register the time-of-day gate (10:00-11:00) plus the with-30-min filter as one rule on his entries, tested on market data alone: does SPY at 10:00-11:00 with the 30-min direction beat other hours on unused days?
2. Finish the frozen v3 one-shot test before building v4 on top of it.
3. Keep the owner's workload near zero: no new desks to grind.
