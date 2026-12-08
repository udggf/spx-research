# Plan: does the size resting on same-day option quotes lean the next 15 minutes of SPY? (v1), written 17:55 AEST 8 Dec 2026 before any number

Why this one: today's power screen says only a lead with 300+ independent trades a year can be confirmed forward. This asks a question with up to 23 decisions a day. Label: IDEA. Not in the record: SPY share order-flow per second was tested (A-line) and option prices as votes (implied move, skew: no vote); the SIZE quoted on the options has never been used.

- Data: stored SPY same-day option quotes at each minute (`~/mm/in/opra_0dte`, sizes at the best bid and ask), SPY minute bars. Screening periods only: 2019-20 and 10 Jan 2022 - 29 Dec 2023. 2017-18 is read only if the screen passes, in its own run. 2021 and every day from 2 Dec 2025 are not loaded.
- Decision minutes: every 15 minutes 09:45 to 15:15 (23 a day), expiry days only.
- Pressure at minute t, from quotes stamped t-4..t: over calls and puts within $3 of SPY, (call bid size + put ask size - call ask size - put bid size) / (all four), averaged over the five minutes. Positive = more size wanting to buy calls and sell puts.
- Two tries only: (1) LEVEL: pressure itself; (2) CHANGE: pressure minus pressure 15 minutes earlier. A decision trades when the absolute value is above the 80th percentile of the previous 20 expiry days (nothing from the day itself or later); side = its sign.
- Outcome: SPY shares from the close of minute t+1 to the close of minute t+16, cents per $680, signed by side, less 9c cost (the frame's cost). The opposite sign is not rescued: a negative result is a fail, not a reversed rule.
- Screen bar (each try): after-cost mean above 0 and day-unit score 2.5 or more on BOTH periods. With two tries the bar is not loosened. Pass -> 2017-18 check in a new plan, then real option quotes. Otherwise NO LEAD, with where it won and lost (by time of day, by period, before cost).
- Also printed for the power screen whatever the verdict: trades a year, edge and noise per trade before cost.
- One run, `oqs_train2_v1.py`, result `oqs_result_v1.json`.

## RESULT, 17:57 AEST 8 Dec: NO LEAD on both tries (`oqs_result_v1.json`, one run; 308 + 412 expiry days, 16,541 decisions)
- LEVEL: 2019-20 1,366 trades, before cost -1.9c, after cost -10.9c (score -4.03); 2022-23 1,849 trades, +2.6c before, -6.4c after (-2.66).
- CHANGE: 2019-20 1,292 trades, -1.6c before, -10.6c after (-3.76); 2022-23 1,738 trades, +2.4c before, -6.6c after (-2.57).
- Mechanism: the size on the option quotes says nothing about the next 15 minutes. Before cost the mean is within 3c of zero on a 15-minute swing of about 100c (right 47-52% of the time), so the 9c cost is the whole result. The 2022-23 "up" side made +5 to +6c before cost and the "down" side about zero: that is the market's own drift in those hours, not the signal.
- Where it won and lost: 11:00-13:59 slightly positive before cost in both periods (+1 to +8c), 14:00 onward negative in both periods and both tries (-7 to -16c). The late-day reversal was seen after the fact and is not rescued here. Its power arithmetic: about 175 trades a year at about 10c on 110c of noise needs about 1,300 trades, 7+ years: not testable, so no check on 2017-18 is planned.
- Trade rate was what the design wanted (650-940 a year); the edge was not there. 2017-18 not read.
- Next test: ideas round with the lead idea AI under the power constraint (designs that give 300+ independent trades a year with a stated reason the edge should exceed a tenth of the noise), prompt without our strategy; each idea is grepped against the record and power-screened before any code.
