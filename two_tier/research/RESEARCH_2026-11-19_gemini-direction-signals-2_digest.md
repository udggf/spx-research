# Gemini report 2 digest: SPY direction signals (pasted by the owner, 19 Nov 2026, second run)

**This run also answered the intraday / 0DTE framing** (entries 09:35-15:30 to the close, "plausible for a 0DTE buyer"),
not the widened 0-5 days-to-expiry / 1-7 day hold prompt. Gemini says it read several primary PDFs this time.
Status key: Gemini's own label is kept; **nothing has been checked by us** unless marked.

| # | Signal | Source (Gemini) | Claimed effect | Claimed 2020+ status | Our view |
|---|---|---|---|---|---|
| 1 | FOMC press-conference reversal: at 14:30 trade against the SPY move from 14:00 to 14:29, exit about 15:30-15:55 | Narain & Sangani, Int. J. Central Banking 22(1), 2026 (VERIFIED by Gemini) | Slope -0.73 (SE 0.32) on the 14:00 move, 73 conferences 2011-Mar 2024; Q&A variance > 3x | Stronger after 2022: correlation -0.48, slope -0.75 | **Test.** SPY 1-min + FOMC dates. N about 8 a year (press conference every meeting since 2019, quarterly before). Our 2018-2023 data sits inside the paper's sample, so a pass replicates rather than confirms; true out-of-sample is after Mar 2024 (2024 is locked). |
| 2 | 0DTE upside variance risk premium | Almeida, Freire & Hizmeri, Dec 2025 WP (VERIFIED by Gemini) | Coef -0.09 to -0.22, t -3 to -4; R2 up to 3.9% | R2 fell about 5x after May 2022 (0.6-0.8%) | Skip: needs a quoted OTM cross-section; signal says options are overpriced (bad for buyers). |
| 3 | 60/40 month-end rebalancing: equities over-weight vs bonds -> SPY falls | Harvey, Mazzoleni & Melone, NBER w33554 (abstract VERIFIED by Gemini) | -17 bp next-day equity return per 1 SD of the calendar signal (-16 bp threshold signal), gross | Paper revised Jan 2026, data to about 2024 | **Test** (multi-day; fits 1-5 day options). 17 bp is well above our measured hurdle of about 3-4 bp. Exact signal timing must be read from the paper before pre-registering. TLT 1-min exists. |
| 4 | 0DTE 1-minute signed delta flow | Pan 2026, Princeton senior thesis | +9 bp per 1 SD, mostly within the first minute | 2024 only | Skip: needs quotes to sign trades; move is over within a minute. |
| 5 | Opening gamma-weighted put/call ratio | Preprint, authors unknown | Weaker next hour | Reported to fail out of sample, before and after costs | Skip. |
| 6 | Noise-area breakout + VWAP stop | Zarattini, Aziz & Barbon, Feb 2025 WP | 3-5 bp a trade on SPY shares, 44% hit | 2020-2024 positive at 4x leverage but in-sample | Skip: close to the failed breakout family; 3-5 bp is at our hurdle. |
| 7 | Dealer net-gamma reversal | Adams, Dim, Eraker, Fontaine, Ornthanalai & Vilkov, Jul 2026 WP | -1 to -2 bp over 1-2 h | Authors: not a feasible strategy | Skip. |
| 8 | Expiry Friday -> Monday rollover | Anonymous NFA 2025 | -0.43% in non-expiring delta-hedged options | Ends 2021 | Skip (not a spot direction effect). |

Carried from report 1: third-Friday price-spike reversal (Baltussen, Terstegge & Whelan 2023) -> **test**.

Event notes (Gemini): FOMC cycle (Cieslak, Morse & Vissing-Jorgensen) reported decayed since 2017; CPI / NFP no 09:35->close
edge found; Treasury auctions and mega-cap earnings: no SPY direction study found.

Evidence against (Gemini): Beckmeyer, Branger & Gayda (retail 0DTE losses, single legs lose gross and net); Almeida et al.
(all blind long 0DTE positions lose on average; no intraday index predictability from RV, skew, kurtosis); Pan & Poteshman
(put/call volume predicts single stocks, not the index); Adams et al. (0DTE dampens intraday volatility).

**Correction to Gemini's arithmetic:** it says a 0DTE buyer needs 40-100+ bp of directional move. Our measurement
(`ml/decay_1to5.log`) puts break-even near 3-4 bp of expected SPY move in the signal's direction (ATM leg about 27 bp of
SPY at 0DTE, 7.9% lost after costs, delta about 0.5), and about the same at 1-5 days to expiry. Expected-value break-even
is small; the difficulty is finding a signal with that edge, not the size of the hurdle.
