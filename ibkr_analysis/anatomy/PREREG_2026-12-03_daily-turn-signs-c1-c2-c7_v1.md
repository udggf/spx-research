# PREREG: three daily turn signs from the Gemini divergence report (3 Dec 2026, before any run)

Owner: "go". Claude (A-line). SPY. Signs, not trades (returns in %, no cost). No model fitted. Decision days and every outcome day must be allowed dates (no 2021 and its margins; nothing after 19 Nov 2025). Look block: up to 2020; check block: 10 Jan 2022 - 2024; 2025 reported apart. Three tests, so p at most 0.0167 each.

**C1, hidden counter-selling (Liu et al. 2023).** At each close: trend = sign of the 20-day return. RS+ / RS- = sums of squared positive / negative 5-minute returns over the last 5 sessions. Signal: trend up AND RS- above its 80th percentile of the previous 250 sessions AND RS+ not above its own (mirror for a down trend). Outcome: next-day close-to-close return in the trend direction. Pass: signal days continue less than other trend days, one-sided weekly bootstrap, check block, same sign on the look block.

**C2, overstretched trend (Schmidhuber 2021).** phi = t-statistic of the last 60 daily log returns (mean x square root of 60 / standard deviation). Outcome: next 5-day return in the direction of phi. Pass: days with |phi| above 1.74 continue less than days with |phi| between 0.5 and 1.5. Daily closes 1993 onward (look block 1993-2020).

**C7, late-day run reverses (Baltussen et al. 2021).** LH = SPY return from 15:30 to the close. Strong = |LH| at or above its 80th percentile of the previous 250 sessions. Outcome: the next 2 sessions' close-to-close return AGAINST the sign of LH. Pass: strong days reverse more than other days.
