# 9 Dec 2026 morning (AEST): what was done

## 1. Forward records, first session (NY 8 Dec)
- hc / hb / hv2 / DIA / bt: all stored 8 Dec, 5 decision hours each.
- Trades: none fired (busy-hour buy, card v2, DIA).
- Session check: no missing or thin day; bt_rows.csv has 8 Dec.
- RSI vote down in no hour: no forward put yet, so nothing to hand-check.
- Tonight (AEST): chain recorder 22:10, part 4 option book 22:40, put book 22:45.

## 2. DIX day as a two-session SPY call (buy 09:35, sell 15:55 next day)
- Quotes we held did not cover it; paid pull approved by you at US$0.32 (cap US$0.60).
- Pull running on train2: 145 of 4,402 requests at 09:35, US$0.011 spent, no errors. Done about 20:00-21:00 AEST.
- Then one pricing run. Expectation written first: FAIL, near break-even at best.
- Found on the way: Databento's look-up lists symbols that do not exist. Fixed in this script. The same loose check is in the forward
  helper fwd_realquotes_v1.py (not edited; your call).

## 3. Put candidate: improving it on open years only (2021 read on hold, your word)
All on the 335 open-year puts (+5.87% a put before any gate). "Kept" = the puts the gate would take.

Round 1, is the day weak? SAME on all four
- Below the open: kept +6.4% vs +3.0% (z 0.33)
- Below the close an hour earlier: kept +5.0% vs +7.5% (z -0.39)
- Lower half of the day's range: kept +6.3% vs +3.6% (z 0.29)
- Below VWAP: kept +5.9% vs +5.6% (z 0.03)
- Why: the RSI-down signal already fires almost only in weak hours (83-85% are on the kept side).

Round 2, how did the fall arrive? SAME on all three
- Sharp fall: kept +4.8% vs +6.9% (z -0.39)
- Heavy volume: kept +4.2% vs +7.5% (z -0.59)
- No bounce off the low yet: kept +6.0% vs +5.8% (z 0.04)
- Why: SPY's own hour tells the size of the next hour, not its direction.

Round 3, "trend only when it works" (26 Nov G4): SAME on all three
- Trending down day: kept +4.7% vs +7.0% (z -0.42)
- The put's own record (11+ of its last 20 settled signals fell): kept +5.9% vs +7.6% (z -0.31)
- Both: kept +8.5% vs +6.2% (z 0.43), 75 puts
- By period, both gates: 2022-23 kept +19.8% vs -1.2%; 2024-25 kept +1.3% vs +14.9%.
- Why: the put pays from sell-offs that keep going in a falling market (2022), and from sudden drops inside a rising market (2024-25).
  A gate that picks one kind drops the other.
- Also: the RSI-down vote alone is a coin (43-53% of its hours fall). The busy-hour condition makes the put.

10 gates, 0 separating. Next: the market around the hour (QQQ / small caps / bonds moving with SPY = a broad sell-off, vs a SPY-only
dip), after checking earlier work. Your hand-judged trend read tonight is tested on open years the same way.

Files: PREREG_2026-12-09_dix-two-session-call_v1.md, PREREG_2026-12-09_put-in-hour-gates-open-years_v1.md,
PREREG_2026-12-09_put-speed-volume-bounce-open-years_v1.md, PREREG_2026-12-09_put-trending-day-and-record_v1.md, CYCLE_LOG_0dte_v1.md.
