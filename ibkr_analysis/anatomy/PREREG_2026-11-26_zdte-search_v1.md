# Search for a same-day / next-day option strategy on SPY / SPX (not tied to the dip signal)

Opened 2026-11-26 00:20 AEST (clock-read). Owner, 26 Nov 2026: "check all research and strategy that can be applied for 0dte, not
necessarily on dip; if a new strategy can be found as well, keep trying" and, before sleeping, "once the previous one failed, think
of another one and continue ... you don't have to wait for me. Skip with your recommendation."

## Ground rules for every candidate in this file
- One section per candidate, **filed with the clock time before its result is run**. The rule, the cells, the fills and the reading
  are fixed in that section. Results are appended below it. Nothing is tuned after a result.
- Fills: every leg crossed (buy at the ask, sell at the bid) at entry and at exit; $0.007 a share per leg each way; mid-to-mid shown
  as a diagnostic. Structures: long options and defined-risk spreads only (the owner's rule: no margin, no naked short option).
- Evidence levels. **LEAD** = passes its pre-set rule on the data named. A lead goes to forward paper; it is not a strategy.
  No untouched SPY price history is left. One sealed sample exists (SPX last-hour quotes, 625 days, 2024 - Jul 2026): it may be
  opened ONCE, for one last-hour candidate that has first passed on the 2016-2023 SPX last-hour quotes.
- No new paid data tonight. If a candidate needs a pull, its free estimate is written here for the owner.
- Inputs: `ZDTE_INVENTORY_2026-11-26.md` (73 earlier tests, the real effects, the gaps), `ZDTE_BOOK_RULES_2026-11-26.md`,
  `ZDTE_LITERATURE_2026-11-26.md`, `book_skills\SYNTHESIS.md`.
- **Count of tries** is kept at the end of this file. Every cell that is read counts.

## What the inventory says (short)
Three kinds of failure so far: no move behind the signal (reversal rule, MACD + KDJ, direction models); a real move too small for
the option (close-drift, rebalancing, the dip-buy's first night); a premium at the middle price that the legs' spreads eat (every
iron butterfly). The only effect that passed its own test in the underlying, twice, is **the overnight drift in an uptrend**
(playbook G3: buy the close, sell the next 09:30 open when SPY is above its 200-day average: +0.038% a night 2016-23, +0.061%
2024-26, about 3 standard errors each). It was never tried with long options: only the short side of overnight was tested.

---

## Z1 (filed 2026-11-26 00:20 AEST, BEFORE it is run): the overnight drift with a next-day in-the-money call

**Idea.** A call that expires tomorrow and is a little in the money behaves almost like shares overnight but needs no margin and
has a defined loss. If the overnight drift is bigger than the call's overnight decay plus two crossings of its spread, the call
keeps part of it.

**Arithmetic before running (so the result can be judged against it).** At SPY 690 a drift of 0.06% is $0.41 a share. A call 1%
in the money has a delta near 0.8, so it would gain about $0.33. Against that: the next-day at-the-money straddle lost a median
10.4% overnight in the same year (the Augen test), which is about $0.25 for the call side of a $4.80 straddle and less for an
in-the-money call, plus about $0.03-0.05 of spread each way. So an every-night version is expected near zero, and the nights after
a weak close (2.5 times the drift, seen after the fact) are where it could pay.

**Data.** The owner's SPY chain, Databento OPRA cbbo-1m, every expiry, 3 Nov 2025 - 29 Oct 2026 (train2). 248 night pairs.
Disclosed: this year is NOT fresh for the overnight drift (playbook G3's check period includes it: +0.061% a night on 2024-26),
so the year is known to be favourable. The option quotes of these nights were read once, for the overnight butterfly (Augen test).

**Signal (fixed).** Night D -> N is traded when N is the next trading day, a SPY option expiring on N exists, and:
- **G (uptrend):** SPY's dividend-adjusted close on D-1 is above its 200-day average as of D-1 (known all day on D).
- **W (weak close), a subset of G:** IBS at 15:50 on D below 0.20, where IBS = (price at 15:50 - day's low so far) / (day's high so
  far - day's low so far) from 1-minute bars to 15:49 (playbook J1's own definition). Minute bars exist to 9 Jul 2026, so W covers
  3 Nov 2025 - 9 Jul 2026 only.

**Structure (fixed).** One call expiring on N, bought at the 15:55 ask on D, sold at the 09:35 bid on N.
- **Primary cell: strike nearest 0.99 x SPY (1% in the money).** Secondary: nearest 1.00 x (at the money) and nearest 0.98 x.
- SPY's price at 15:54 from put-call parity on the expiry-N chain (as in the Augen test).
- Secondary exits: 09:31 and 10:00. A leg without a valid quote at the stamp uses the first valid one up to 2 minutes later, else
  the night is dropped and counted.
- Beside each cell: the SPY move itself over the same window (parity price 15:55 to 09:35), so the share of the drift the call keeps
  is visible.

**Reading (fixed).** Primary = set G, 1% in-the-money call, 09:35 exit, full crossing. It is a **LEAD** only if ALL hold:
1. mean dollars a contract > 0 in both halves (3 Nov 2025 - 30 Apr 2026; 1 May - 29 Oct 2026);
2. night bootstrap (10,000) one-sided 95% lower bound of the mean > 0;
3. mean > 0 without the 2 best nights of each half;
4. positive in at least 8 of the 12 months.
Set W with the same call is reported with the same four numbers; it can be a lead only with a 97.5% bound (second cell).
The other strikes and exits are reported, none can pass in the primary's place.
A lead here would still be one known-favourable year: the next step would be a longer check (2016-2025 entries from the end-of-day
quote file with the exit priced by a formula fitted on this year) and forward paper.

### Z1 RESULT (26 Nov 2026 00:24 AEST, clock-read; `zdte_z1_overnight_call_v1.py`, train2 `~/mm/zdte_v1/z1` -> `optB_out_v1\zdte_v1\z1.log`, `z1_result.json`, `z1_trades.csv`): NOT A LEAD
248 night pairs, 2 dropped (no price from parity), none for a missing quote.

**Primary (uptrend nights, call 1% in the money, 15:55 -> 09:35): -$30.52 a contract** (234 nights, 44% winners, bound -$62.96;
halves -$42.5 / -$20.1; 2 of 12 months positive). Fails every rule.
- Why: SPY's own overnight move on these nights was only +2.3 bp this year ($16 per 100 shares), and an in-the-money next-day call
  is very wide at 15:55: spread $0.54 a share for the 1% call and $1.72 for the 2% call, against $0.024 at the money.
  At mid prices the 1% call made +$3.23. The arithmetic written before the run assumed a spread of $0.03-0.05: wrong by ten times.
- At the money: -$1.88 a contract (mid +$1.71), 7 of 12 months. Flat.

**Weak-close nights (28, to 9 Jul 2026).** SPY rose +17.9 bp to 09:35 (+24.0 bp to 09:31).
| Call | Exit | $ a contract | % of premium | Winners | 95% bound | Halves | Without 2 best (each half) |
|---|---|---|---|---|---|---|---|
| 1% in the money (the pre-set cell) | 09:35 | +54.7 | +5.5% | 57% | -49.8 | +48.0 / +74.9 | -8.6 / -74.0 |
| at the money | 09:35 | +46.3 | +11.3% | 61% | -15.3 | +35.3 / +79.3 | -4.8 / -17.8 |
| at the money | 09:31 | +78.4 | +22.8% | 61% | +10.9 | +52.7 / +155.6 | +9.0 / +39.0 |
The pre-set weak-close cell is not a lead (bound below zero; negative without the 2 best). The at-the-money call looks better but
is one of 18 cells read on 28 nights, in a year known to be good for this night. It is an observation.
Uptrend nights that were NOT weak closes lost (at the money -$12.9; SPY -1.4 bp), so all of this year's overnight gain sat in the
weak-close nights, as playbook J1 found for 2016-23 and 2024-26 in shares.

**Reading.** The every-night version is dead: the drift is a few basis points and in-the-money calls are too wide at the close.
The weak-close night is the part worth one clean check on other years, with the at-the-money call (the only strike whose spread is
small). That check is Z1b below.

---

## Z2 (filed 2026-11-26 00:22 AEST, clock-read, BEFORE it is run): a next-day call bought on the eve of scheduled news

**Source.** Johannes, Kaeck, Seeger and Shah, "Expected 1DTE Option Returns" (seen second-hand: `ZDTE_LITERATURE_2026-11-26.md`,
rule 1): at-the-money calls expiring the next day, bought at 15:55 on the day before CPI, payrolls, GDP or a Fed decision, averaged
+22% of premium against +3% on other days; puts -28% (2012-2023, **mid prices**). It is the best-supported idea not yet tested here.

**Known before running (disclosed).** In SHARES, CPI and payroll days close-to-close failed here on 2018-23 (round 2, H4), and the
pre-Fed drift was +0.18% then +0.12% to 13:55, too few meetings to prove. So the share move on these days is small; the claim rests
on the option being cheap for the day's range, not on drift alone. The end-of-day quote file was used for the dip-buy tests, never
for next-day options around news.

**Data.** SPY end-of-day option quotes 2014-2025 (`spy_oi_by_strike_kaggle.parquet`), SPY daily closes. News dates: the project's
calendar `us_events_2018_2024.csv` (CPI, payrolls "NFP", advance GDP, Fed rate decisions; scheduled only) plus the 2025 CPI /
payroll / Fed dates written in `stage6_1dte_build_cache_local_v1.py` (no 2025 GDP dates on hand: left out). Period 2018-2025.

**Trade (fixed).** On the trading day before the news date E, at the close: the option expiring ON E (next trading day).
If SPY has no expiry on E (before late 2022 only Monday / Wednesday / Friday expiries exist), the event is skipped and counted.
- **A (primary): buy the call nearest SPY's close, at the ask.** Held to expiry: sold at the end-of-day bid on E if the file has a
  valid quote, else valued at intrinsic from SPY's close on E (count printed).
- B: the same call, and sell the call nearest 1.01 x SPY (debit spread; bid for the sold leg), held to expiry.
- C: sell the put nearest SPY, buy the put nearest 0.99 x SPY (credit spread), held to expiry; return on width - credit.
- Commission $0.007 a share per leg, at entry and again at exit for legs closed in the market.
- **Control:** the same three trades on every other day that has a next-day expiry (not the eve of any of the four releases).

**Reading (fixed).** A is a **LEAD** only if ALL hold on the news eves:
1. mean return on premium > 0, one-sided 95% bootstrap bound (10,000) > 0;
2. mean > 0 in both halves (2018-2021 and 2022-2025);
3. mean > 0 without the 2 best trades of each half;
4. the news-eve mean exceeds the control mean, with a one-sided 95% bound of the difference > 0 (the paper's claim is the gap).
B and C are reported with the same numbers; one of them is a lead only with a 97.5% bound on tests 1 and 4.
Also reported: by release type, by year, mid-to-mid, the put (to compare with the paper's -28%).

### Z2 RESULT (26 Nov 2026 00:26 AEST, clock-read; `zdte_z2_news_eve_call_v1.py` -> `optB_out_v1\zdte_v1\z2.log`, `z2_result.json`, `z2_trades.csv`): NOT A LEAD
1,524 days with a next-day expiry; 230 news eves traded of 274 (44 had no expiry on the news day); 98% of exits priced from a real
end-of-day quote. The at-the-money next-day call cost $1.72 on average, spread 1.2% of mid.

| Structure, held to expiry | News eves (230) | Other days (1,294) | Gap, 95% bound |
|---|---|---|---|
| A long ATM call | **+5.6%** of premium (mid +13.8%), 39% winners, bound -8.3; halves +11.8 / +0.4; without 2 best +5.1 / -5.8 | -6.3% (mid +2.0%) | +11.9 points, bound -3.2 |
| B call debit spread ATM / +1% | -0.2% (mid +13.1%) | -9.7% | +9.5, bound -3.8 |
| C put credit spread ATM / -1% | -1.6% on risk (mid +2.2%), 67% winners | -2.0% | +0.5, bound -6.0 |
| Long ATM put (comparison) | -20.9% | -15.7% | -5.1 |

- The paper's direction shows up: calls did better on news eves than on other days, puts worse. But the gap is not clear of zero
  (bound -3.2), the mean is not clear of zero (bound -8.3), and the second half is +0.4% (-5.8% without its 2 best). Fails rules 1,
  3 and 4.
- At mid prices the call made +13.8% on news eves against the paper's +22%; crossing the spread at entry takes most of it.
- SPY itself rose the same on news days and other days (+5.8 bp against +5.6 bp): the call's gain came from the size of moves.
- By release (descriptive, read after the fact, not a rule): payrolls +20.4% (82), advance GDP +50.3% (14), CPI -7.9% (52),
  Fed decisions -14.0% (54).
**Reading.** A real but small tilt, not tradable at the spread. Not a lead. Do not split by release type and re-test: that would be
choosing after the result.

---

## Z1b (filed 2026-11-26 00:24 AEST, clock-read, BEFORE it is run): the weak-close night with an at-the-money next-day call, on 2016-2023

**Why.** Z1's one clear observation: on the 28 nights after a weak close in an uptrend (Nov 2025 - Jul 2026) an at-the-money call
expiring the next day, bought near the close and sold at the next open, made +$46 a contract at 09:35 (+11% of premium) and +$78 at
09:31. That was a secondary cell on a favourable year. This section tests the same trade on eight earlier years.

**Known before running (disclosed).** In SHARES this night earned +0.094% on 2016-23 (251 signals) and +0.178% on 2024-26
(playbook J1; its night part). So the direction of the share move on these years is known and positive. What is NOT known is whether
an at-the-money call keeps any of it after its overnight decay and the spread. No option quote of these nights has been read.

**Data (all real quotes, nothing modelled).**
- Entry: SPY end-of-day option quotes (`spy_oi_by_strike_kaggle.parquet`), the call expiring on the next trading day N, on day D.
  Its quote time is after 15:59 (not recorded); Z1's entries were at 15:55. That difference is a stated limit.
- Exit: the same contract in the same-day quote files of day N (`rev0_mm\in\opra_0dte`, Databento cbbo-1m, 2016-2023).
- Signal: SPY 1-minute bars (IBS at 15:50) and daily adjusted closes (200-day average), exactly as Z1.
- Nights: D from 2016-01-04 to 2023-12-28 where N is the next trading day and SPY has an expiry on N (Monday / Wednesday / Friday
  expiries until late 2022, every day after).

**Trade (fixed).** Signal W: adjusted close on D-1 above its 200-day average, and IBS at 15:50 on D below 0.20.
Buy the call nearest SPY's close on D at the end-of-day ask. Sell at the bid stamped 09:35 on N (first valid quote 09:35-09:37).
If the strike is not in N's file (the file holds strikes near N's range) the call is valued at intrinsic from SPY's 09:35 price,
because a strike outside the range is deep in or far out of the money; counted. $0.007 a share each way.
Secondary exits 09:31 and 10:00. Reference rows: uptrend nights that were not weak closes; all nights.

**Reading (fixed).** Primary = W, at-the-money call, 09:35 exit. It is a **LEAD** only if ALL hold:
1. mean dollars a contract > 0, night bootstrap (10,000) one-sided 95% lower bound > 0;
2. mean > 0 in both halves (2016-2019 and 2020-2023);
3. mean > 0 without the 2 best nights of each half;
4. positive in at least 5 of the 8 years.
09:31 and 10:00 are reported; they cannot pass in the primary's place.
If it is a lead: it has then held on 2016-23 (this test) and on Nov 2025 - Jul 2026 (Z1, observation), and goes to forward paper
with real quotes. If it fails: the weak-close night is closed for options.

### Z1b RESULT (26 Nov 2026 00:26 AEST, clock-read; `zdte_z1b_weakclose_call_v1.py` -> `optB_out_v1\zdte_v1\z1b.log`, `z1b_result.json`, `z1b_trades.csv`): FAIL
1,201 nights with real quotes at both ends (261 exits valued at intrinsic because the strike had left the morning file's range;
2 nights without an exit quote). 156 weak-close nights.

| Set | Exit | N | $ a contract | % of premium | Winners | 95% bound | Halves | Years positive | SPY move |
|---|---|---|---|---|---|---|---|---|---|
| **Weak close in an uptrend (primary)** | 09:35 | 156 | **-12.65** (mid -8.77) | -9.4% | 37% | -25.97 | -22.4 / -7.8 | 1 of 8 | +7.9 bp |
| same | 09:31 | 156 | -10.62 | -8.3% | 40% | -23.74 | -21.2 / -5.3 | 1 of 8 | +7.9 bp |
| Uptrend, not a weak close | 09:35 | 797 | -9.18 | -12.1% | 38% | -14.71 | -15.3 / -3.9 | 1 of 8 | +2.1 bp |
| All nights | 09:35 | 1,199 | -10.08 (mid -6.21) | -9.8% | 39% | -15.69 | -14.5 / -7.2 | 1 of 8 | +3.1 bp |

- The share move was there (+7.9 bp on weak-close nights against +2.1 bp on the others, as playbook J1 found), and the call still
  lost: an at-the-money next-day call loses about 10% of its price overnight, which is more than a delta-0.5 share of 8 bp.
- It loses at mid prices too (-$8.77), so this is the option's price, not the spread.
- Z1's good result on Nov 2025 - Jul 2026 was those nights' unusually large moves (+17.9 bp), not a general rule.
**The weak-close night is closed for options. The overnight drift cannot be bought with next-day calls: owning a next-day option
overnight costs about 10% of its price, at every strike and on every kind of night tested (Z1, Z1b, and the Augen butterfly from
the other side).**

---

## Z3 (filed 2026-11-26 00:27 AEST, clock-read, BEFORE it is run): a day calendar, short the same-day option and long the next-day one

**Source.** McMillan p. 228 and pp. 338-344, Passarelli pp. 205-214 (notes: `ZDTE_BOOK_RULES_2026-11-26.md`, candidate C1):
sell the option that decays fastest and own the next expiry at the same strike. Never tested here. It is defined-risk (the loss
cannot exceed the debit) and has two legs where the iron butterfly has four.

**Known before running (disclosed).** At mid prices a same-day straddle sold at 10:00 and bought back at 15:55 keeps 4-5% of its
price (2016-23); the four-leg butterfly loses that to the spread. A next-day straddle loses a median 10% of its price overnight
(this same year). How much the next-day option loses during the DAY is not known here: if it is small, the calendar keeps most of
the same-day decay with half the legs. The books' arithmetic (agent's estimate) puts the calendar's break-even band at 0.64 of the
expected move against 0.42 for a butterfly.

**Data.** The owner's SPY chain, 3 Nov 2025 - 29 Oct 2026 (not fresh: used for the overnight tests; never for intraday calendars).

**Trade (fixed).** Every day D whose next trading day N also has an expiry. Strike K = the $1 strike nearest SPY (from put-call
parity on the same-day chain) at the entry stamp.
- **Primary: call calendar at 10:00.** Sell the call expiring on D at its bid, buy the call expiring on N at its ask. At 15:55 buy
  back the D call at its ask and sell the N call at its bid. $0.007 a share per leg each way (4 leg-trades).
- Secondary: the put calendar (same strike); both together (double calendar); entries at 12:00 and 14:00.
- A leg without a valid quote at a stamp uses the first valid one within 2 minutes, else the day is dropped and counted.
- Result in dollars per calendar (100 shares) and as a share of the debit paid. Mid-to-mid beside it.
- Measured alongside, no verdict: the day-session change at mid of the same-day, next-day and 2-day at-the-money straddles
  (10:00 to 15:55), and results split by McMillan's gate (same-day straddle at least 2/3 of the next-day straddle).

**Reading (fixed).** The primary is a **LEAD** only if ALL hold:
1. mean dollars a calendar > 0 in both halves (to 30 Apr 2026; from 1 May 2026);
2. day bootstrap (10,000) one-sided 95% lower bound > 0;
3. mean > 0 without the 2 best days of each half;
4. positive in at least 8 of the 12 months.
The other cells are reported; none can pass in the primary's place. A lead would be one used year: next step forward paper.

### Z3 RESULT (26 Nov 2026 00:30 AEST, clock-read; `zdte_z3_day_calendar_v1.py`, train2 `~/mm/zdte_v1/z3`): NOT A LEAD
248 day pairs; 42 dropped at 10:00 for a leg without a valid quote.

| Entry -> 15:55 | Call calendar, crossed | At mid | Winners | Costs (4 crossings + fees) | Halves | Months positive |
|---|---|---|---|---|---|---|
| **10:00 (primary)** | **-$2.02** a calendar (-1.1% of the $134 debit), bound -7.79 | +$12.31 | 52% | $11.53 + $2.80 | +2.1 / -5.4 | 5 of 12 |
| 12:00 | -$2.56 | +$8.17 | 54% | $7.93 + $2.80 | +6.2 / -10.1 | 5 of 12 |
| 14:00 | -$3.06 | +$6.12 | 55% | $6.38 + $2.80 | -2.0 / -4.0 | 5 of 12 |
The put calendar is the same within a dollar; the double calendar is the two added.

- **What the day session does to each expiry (at mid, 10:00 -> 15:55):** the same-day straddle loses 31% (median), the next-day
  straddle 12%, the 2-day straddle 7%. So the next-day option does decay during the day, about a third as fast.
- **At mid the calendar is the best premium-selling structure measured here**: +$12.31 on a $134 debit, against +$1.50 to +$2.15
  for the $2 iron butterfly. Its costs ($14.33) are just above that.
- It is a pure quiet-day bet: +$32 on the quieter half of days, -$37 on the busier half.
- McMillan's gate (same-day straddle at least two-thirds of the next-day one) passed on only 7 of 206 days, so it selects nothing.
**Reading.** Not a lead: negative after costs, 5 of 12 months. The books' claim that a calendar keeps more than a butterfly is true
at mid and still not enough to pay four crossings. Closed for market-order fills. (It would be the first structure to revisit if
fills near the middle price could ever be shown.)

---

## Z4 (filed 2026-11-26 00:29 AEST, clock-read, BEFORE it is run): Fed-decision afternoons with same-day options, on quotes

**Source.** The inventory's gap "around the 14:00 Fed release: never on quotes as its own test"; an earlier trade-bar test of a
13:55 straddle had t = 1.9 (not proven). Books: Passarelli pp. 285-301 (long straddles only paid around one event day; buy "after
the rush, before the crush"); book-rules candidate E1.

**Known before running (disclosed).** In the price map, Fed days were the worst days for short butterflies at 15:00 / 15:30
(descriptive, 56 days). Long straddles lose at every hour on average over all days. Fed days as a group were never read for long
straddles on quotes.

**Data.** SPY same-day quotes 2016-2023 (`rev0_mm\in\opra_0dte`), SPY 1-minute bars. The 64 scheduled Fed decision days 2016-2023
(the list in `zdte_price_map_v1.py`; all Wednesdays, which have a same-day expiry throughout).

**Trades (fixed).** Strike = the $1 strike nearest SPY at the decision minute. Fills one minute after the decision stamp, crossing
every leg; $0.007 a share per leg each way; a missing quote uses the first valid one within 2 minutes, else the day is dropped.
- **F1 (primary): buy the at-the-money straddle at 13:55, sell it at 14:30.**
- F2: the same, sold at 15:00. F3: the same, sold at 15:55.
- F4: buy the straddle at 14:35 (after the statement), sell at 15:55.
- F5: sell a $2 iron butterfly at 14:35, buy it back at 15:55 (four legs each way).
- Reference: F1 on the Wednesdays that are not Fed days.

**Reading (fixed).** F1 is a **LEAD** only if ALL hold: mean return on premium > 0 with a one-sided 95% bootstrap bound > 0;
mean > 0 in both halves (2016-19, 2020-23); mean > 0 without the 2 best days; positive in at least 5 of 8 years.
F2-F5 are reported; one of them is a lead only with a 98.75% bound (5 cells). 64 days cannot prove anything: a lead means
forward paper on the eight meetings a year.

### Z4 RESULT (26 Nov 2026 00:30 AEST, clock-read; `zdte_z4_fed_day_v1.py` -> `optB_out_v1\zdte_v1\z4.log`, `z4_result.json`, `z4_trades.csv`): PRIMARY FAILS; ONE SECONDARY CELL IS WORTH A SECOND LOOK
56 Fed days with quotes (of 63 in the panel's years; 1 dropped), 321 other Wednesdays.

| Cell | Fed days | Other Wednesdays |
|---|---|---|
| **F1 straddle 13:55 -> 14:30 (primary)** | **-12.1%** of premium (mid -7.7%), 16% winners, 0 of 8 years | -9.0% |
| F2 straddle 13:55 -> 15:00 | -16.5% | -11.5% |
| F3 straddle 13:55 -> 15:55 | -13.6% | -13.7% |
| **F4 straddle 14:35 -> 15:55** | **+15.6%** (mid +25.0%), +$42.74 on $201, 52% winners; bound95 -0.75, bound98.75 -5.56; halves +23.3 / +8.9; without 2 best +6.7; 5 of 8 years | -13.5% |
| F5 short $2 butterfly 14:35 -> 15:55 | -42.6% on risk (mid -27.3%), 0 of 8 years | -11.9% |

- **Before the statement the straddle is overpriced** (F1-F3 lose in every year): the well-known pre-announcement premium.
- **After the statement it is the other way round.** Bought at 14:35 and held through the press conference, the straddle made
  +15.6% after the spread and +25% at mid; the short butterfly over the same window lost in all 8 years. SPY moved 66 bp from 14:35
  to 15:55 on Fed days against 24 bp on other Wednesdays, and the straddle cost $201 against $111: about 1.8 times the price for
  2.75 times the move.
- F4 by year: 2016 -0.7, 2017 +16.3, 2018 +54.1, 2019 +12.4, 2020 -18.8, 2021 -12.2, 2022 +57.6, 2023 +2.1.
- **By the rule it is NOT a lead:** it is one of five cells, its 98.75% bound is -5.6 (95%: -0.75), on 56 days.
**Reading.** F1 fails. F4 is an observation with a mechanism (the market marks options down after the statement, and the press
conference then moves the index). It is the first same-day cell in this project that is positive after the spread with both halves
positive. It gets one clean follow-up on days not yet read: Z4b.

---

## Z4b (filed 2026-11-26 00:31 AEST, clock-read, BEFORE it is run): the after-statement straddle on Fed days not yet read

**Rule (fixed, exactly Z4's cell F4).** On a scheduled Fed decision day: at 14:35 take the $1 strike nearest SPY, buy the same-day
call and put at the ask one minute later, sell both at the 15:55 bid. $0.007 a share per leg each way.

**Days not yet read.**
- **Now:** the 8 Fed decision days inside the owner's SPY chain year: 2025-12-10 and 2026-01-28, 03-18, 04-29, 06-17, 07-29, 09-16,
  10-28 (the Fed's published calendar). Real quotes on hand. Reference: the other Wednesdays of that year.
- **Later, needs the owner's OK for a small pull:** the 14 Fed days of 2024 - Oct 2025 (SPY same-day quotes 14:30-16:00; cost a few
  cents by the earlier pulls' arithmetic; no estimate has been run).

**Reading (fixed).** 8 days decide nothing. Reported: mean, median, winners, each day, and the 15:00 and 15:30 marks of the same
position (descriptive). The combined record is then: 56 days (2016-23, +15.6%) plus these.
**The rule becomes a LEAD for forward paper only if, on the 22 unread days together (these 8 plus the 14 of 2024-25), the mean
return on premium is > 0 and more than half the days win.** Until the 14 are pulled it stays an observation.
Forward paper costs nothing and could start at the next meeting (9-10 Dec 2026) either way; that is the owner's call.

### Z4b RESULT (26 Nov 2026 00:31 AEST, clock-read; `zdte_z4b_fed_presser_chain_v1.py`, train2 `~/mm/zdte_v1/z4b`): NO SUPPORT ON THE 8 NEW DAYS
8 Fed days, straddle cost $367 on average; one day (18 Mar 2026) had no 15:55 quote at the strike.
- Sold 15:55: **-5.6% of premium** on 7 days (median -0.5%, 3 winners; mid -1.3%). Sold 15:00: -5.4% (8 days). Sold 15:30: -10.0%.
- Day by day at 15:55: -41.0%, -42.5%, (no quote), -0.5%, +27.3%, +48.2%, +6.0%, -36.4%.
- SPY moved 41 bp from 14:35 to 15:55 on these days, against 66 bp on the 2016-23 Fed days; the straddle cost more.
- Other Wednesdays of the year: -15.4% (43 days), as in 2016-23.
**Reading.** Eight days decide nothing, and they do not help: the after-statement straddle stays an unconfirmed observation
(56 days +15.6%, then 7 days -5.6%). It is not a lead. Fed days still beat ordinary Wednesdays by about 10 points in both samples,
which says the option is less overpriced after the statement, not that it is cheap. The 14 Fed days of 2024 - Oct 2025 remain
unread and would need a small pull.

---

## Z5 (filed 2026-11-26 00:33 AEST, clock-read, BEFORE it is run): fading the day in the last half-hour with a same-day option

**Source.** Inventory effect 7 and gap "last 30 minutes with long options: never". Playbook I1 followed the day into the close
(SPY above / below yesterday's close at 15:30): +0.003% a day on 2016-23, but **-0.028% a day on 2024 - Jul 2026 (625 days, about
3 standard errors)**: since 2024 the last half-hour has gone AGAINST the day. The published explanation fits: market makers are
now mostly long gamma in same-day options (Adams, Fontaine and Ornthanalai), and their hedging pushes against the day's move.
It was never tried with options.

**Arithmetic before running.** 2.8 bp of SPY at 690 is $0.19 a share. An at-the-money option has a delta near 0.5, so about
$0.10 on an option that costs roughly $0.6-0.9 at 15:30: +11% to +16% of premium if the effect holds, against two crossings
(about 5% of premium late in the day) and $0.014 of commission (about 2%). So a real effect would leave a few percent a trade,
and one same-day option's result swings by more than 100% of its premium: 250 days can only show a large effect.

**Known before running (disclosed).** The share effect was measured on days up to 9 Jul 2026, so the chain-year days up to then are
IN-SAMPLE for the direction (the option prices of those days at 15:30 were never read). The days from 10 Jul to 29 Oct 2026
(about 78) are new for both. On 2016-23 the effect had the other sign, so the SPX last-hour quotes of 2016-23 cannot be used to
pass it, and by this file's own rule the sealed SPX set stays sealed.

**Data.** The owner's SPY chain, 3 Nov 2025 - 29 Oct 2026; SPY's official closes (daily file).

**Trade (fixed).** Every day with a same-day expiry. At 15:30: S = SPY from put-call parity on the same-day chain. If S is above
the previous official close, buy the same-day PUT; if below, buy the CALL (exactly equal: no trade). Fill at the ask stamped
15:31; sell at the bid stamped 15:59 (first valid quote within 2 minutes each time; a missing exit is valued at intrinsic from the
day's official close and counted). $0.007 a share each way.
- **Primary: the $1 strike nearest S (at the money).** Secondary: one strike in the money; the same trade WITH the day (to show the
  mirror); entry at 15:00.
- The share effect itself on the same days (fade return from parity S at 15:30 to the official close) is reported beside it.

**Reading (fixed).** Primary = at-the-money fade, all days. It is a **LEAD** only if ALL hold:
1. mean return on premium > 0 with a one-sided 95% day-bootstrap bound > 0;
2. mean > 0 on the in-sample days (to 9 Jul 2026) AND on the new days (10 Jul - 29 Oct 2026);
3. mean > 0 without the 2 best days of each of those two parts.
Anything less is reported as an observation. A lead would go to forward paper with real quotes; nothing else.

### Z5 RESULT (26 Nov 2026 00:35 AEST, clock-read; `zdte_z5_late_fade_v1.py`, train2 `~/mm/zdte_v1/z5`): NOT A LEAD; THE DIRECTION IS REAL, THE OPTION PRICE EATS IT
247 days (168 in-sample to 9 Jul 2026, 79 new); 2 days without a same-day expiry file.

**The share effect on these days:** fading from 15:30 to the close +1.48 bp a day (se 1.03); in-sample days +1.14 bp, new days +2.21 bp
(se 1.62). Smaller than the +2.8 bp of 2024 - Jul 2026, same sign, on the new days too.

| 15:31 -> 15:59 | Crossed | At mid | Winners | In-sample / new days | 95% bound |
|---|---|---|---|---|---|
| **FADE, at the money (primary)** | **-2.3%** of premium (-$2.21 on $61) | +4.6% | 39% | -4.9% / +3.5% | -12.4 |
| FADE, one strike in the money | +0.6% (-$0.92 on $126) | +5.3% | 45% | -1.6% / +5.3% | -5.6 |
| WITH the day, at the money | -19.9% | -13.8% | 28% | -18.2% / -23.5% | -29.5 |
| WITH the day, one strike in the money | -12.2% | -8.1% | 35% | -11.1% / -14.4% | -18.5 |
Entry at 15:00 is the same picture (fade -3.4% / -0.5%, with the day -19.0% / -11.6%).

- **Fading beats following by 18 points of premium**, in both parts of the year: the direction effect is in the option prices too.
- But an option bought at 15:31 loses about 4.6% of its premium to the clock by 15:59 even at mid (the average of the two sides),
  and crossing twice plus $1.40 of commission on a $61 option costs about 7 more points. The fade side ends at zero.
- Fails rule 1 (mean below zero, bound -12.4) and rule 2.
**Reading.** The last half-hour does lean against the day, and following the day into the close with options is clearly a loser
(-12% to -20% a trade). Fading it is break-even after costs on SPY. On SPX the cost is lower (cash settlement: one crossing; the
commission is a fraction of a percent of a larger premium), so the same trade might keep 2-3% a trade, but an effect that small
cannot be shown on any sample on hand (625 sealed SPX days would give a standard error near 5%). Not a lead.

---

## Z6 (filed 2026-11-26 00:37 AEST, clock-read, BEFORE it is run): a same-day call on the day AFTER a fear-dip signal

**How it was found (disclosed in full).** After five failures on effects of 1-8 bp, I measured where the dip signals' known multi-day
gain falls: the first night, or the next day session. SPY, close -> next open -> next close, on the day after each signal day:

| Signal day | Period | N | First night | Next day session |
|---|---|---|---|---|
| A fear (2-day RSI sum < 35 and VIX >= 30) | 1994-2015 | 113 | +16.9 bp (se 15.2) | **+43.2 bp** |
| A fear | 2016-2023 | 29 | +19.7 bp (se 32.2) | **+116.5 bp** |
| A fear | 2024-2026 | 6 | +34.6 bp | +175.0 bp |
| B deep | 1994-2015 / 2016-23 / 2024-26 | 71 / 26 / 11 | +19.8 / +10.8 / +42.3 bp | +8.3 / +12.8 / +30.1 bp |
| C ordinary | same | 144 / 50 / 24 | +17.6 / +12.3 / +16.9 bp | -1.2 / +10.6 / -5.6 bp |
| All days | same | 5,540 / 2,012 / 725 | +3.3 / +2.6 / +5.4 bp | +0.1 / +2.3 / +0.4 bp |

So the SHARE move on the session after a fear signal is known for every period, including 2016-23, and it is 20 to 60 times an
ordinary day. This is the fear trigger of Dip-buy calls v2.0 seen on its first day; it is not a new signal. What is new and unread
is whether a SAME-DAY option bought that morning keeps it: on such days options are also expensive (VIX 30 or more).
An ordinary-dip (B, C) day session is too small to pay for an option and is not tested.

**Data.** SPY same-day quotes 2016-2023 (`rev0_mm\in\opra_0dte`), SPY 1-minute bars, the v2.0 fear signal exactly as coded in
Part BE (`TR["A"]["sig"]`), every signal day (also inside a 5-day holding window, since each morning is its own same-day trade).

**Trade (fixed).** Signal at the close of D. On the next trading day N, if SPY has a same-day expiry:
- **Primary: at 09:35 take the $1 strike nearest SPY, buy the call at the ask stamped 09:36, sell at the bid stamped 15:55.**
- Secondary: one strike in the money; one strike out of the money; entry at 10:00 (fill 10:01); exit at 12:00.
- First valid quote within 2 minutes at each stamp; a missing exit is valued at intrinsic from SPY at that minute and counted.
  $0.007 a share each way.
- Reference: the same primary trade on every other day with a same-day expiry.

**Reading (fixed).** Signals come in clusters (March 2020 alone has many), so days are grouped into EPISODES (signal days less than
10 trading days apart). The primary is a **LEAD** only if ALL hold:
1. mean return on premium > 0, with a one-sided 95% bound > 0 from a bootstrap that resamples episodes (10,000);
2. mean > 0 without the 2 best trades;
3. at least 60% of episodes have a positive mean;
4. the mean is above the reference days' mean by a bound-clear margin (95%).
Stated limits: perhaps 15-20 trades; the direction on these very days is already known to be favourable (table above), so this
measures only how much of a known move the option keeps. A lead goes to forward paper beside trigger A, which already trades
these days with a 30-day call from the close before.

### Z6 RESULT (26 Nov 2026 00:37 AEST, clock-read; `zdte_z6_morning_after_fear_v1.py` -> `optB_out_v1\zdte_v1\z6.log`, `z6_result.json`, `z6_trades.csv`): **LEAD by the pre-set rule** (15 trades)
29 fear-signal days in 2016-2023; on 14 the next day had no same-day SPY expiry (before late 2022 only Monday / Wednesday / Friday);
**15 traded days in 11 episodes**; 1,189 reference days.
On the traded days SPY rose +80.6 bp from 09:35 to 15:55 (reference +1.3 bp). The at-the-money call cost $264 (0.76% of SPY),
spread 1.8% of mid; on reference days $109, 1.7%.

| Cell | Mean on premium | Median | Winners | At mid | $ a contract | 95% bound (episodes) | Without 2 best | Episodes positive | Reference days |
|---|---|---|---|---|---|---|---|---|---|
| **ATM, 09:35 -> 15:55 (primary)** | **+63.9%** | +11.2% | 53% | +74.3% | +$136 | **+17.7** | +23.4 | 64% | -6.2% (gap bound +23.2) |
| ATM, 09:35 -> 12:00 | +41.5% | +43.7% | 73% | +45.1% | +$118 | +11.0 | +24.0 | 73% | -5.9% |
| 1 in the money, -> 15:55 | +53.0% | +26.4% | 53% | +62.1% | +$146 | +13.8 | +19.2 | 64% | -5.5% |
| 1 out of the money, -> 15:55 | +82.1% | -6.3% | 47% | +92.3% | +$130 | +23.2 | +26.6 | 55% | -16.9% |
| ATM, 10:00 -> 15:55 | +60.1% | -6.2% | 47% | +70.7% | +$132 | +2.5 | +11.8 | 64% | -8.1% |
| ATM, 10:00 -> 12:00 | +30.8% | +36.8% | 60% | +33.8% | +$85 | +6.3 | +8.7 | 64% | -6.4% |

Primary, trade by trade: 2018-12-24 -101%; 2018-12-26 +326%; 2020-02-28 -82%; 2020-03-02 +258%; 2020-06-15 +233%; 2020-09-09 +137%;
2020-10-28 -100%; 2022-01-26 -100%; 2022-01-28 +329%; 2022-03-09 +11%; 2022-05-11 -100%; 2022-05-13 +72%; 2022-06-15 -52%;
2022-09-28 +208%; 2022-10-12 -79%.

All four rules hold: mean > 0 with the episode bound at +17.7; +23.4 without the 2 best; 64% of episodes positive; the gap to
ordinary days is clear (bound +23.2). Every cell is positive.

**What this is, and is not.**
- It is the first same-day option trade in this project that passes a rule written before its result.
- It is 15 trades, 7 of them losers of 50-100% of the premium. The mean is carried by five days of +200% to +330%.
- The direction on these days was known beforehand (+117 bp on the 29 signal days, disclosed above). This test shows only that a
  same-day call keeps the move: on a morning after a fear dip the option costs 2.4 times a normal day's and the index moves far more.
- It is not a new signal. It is day one of trigger A, bought in the morning with a same-day call (trigger A buys a 30-day call at the
  close before).
- Support outside these days: the share move after a fear signal was +43 bp on 1994-2015 (113 days) and +175 bp on 2024-26 (6 days).
  No option quotes of those days have been read.
**Status: LEAD -> two follow-ups below (Z6b, Z6c), then forward paper. Not a strategy yet.**

---

## Z6b and Z6c (filed 2026-11-26 00:39 AEST, clock-read, BEFORE they are run): the morning-after-fear call on days outside the 15

**Z6c, real quotes, new days.** The same primary rule (at-the-money same-day call, 09:35 -> 15:55) on the fear-signal next-days
inside the owner's SPY chain year. The signal list since 2024 was printed before filing: signals on 2024-08-05, 2025-04-04, 04-07,
04-08, 2026-03-27, 03-30 and 2026-11-20. Trade days with quotes on hand: **2026-03-30 and 2026-03-31** (two days; SPY's open-to-close
on them is already known: -127 bp and +178 bp). Reported as two trades; they decide nothing.
Trade days that need a small pull (owner's OK): 2024-08-06, 2025-04-07, 2025-04-08, 2025-04-09, 2026-11-23.

**Z6b, a formula estimate on 1994-2015 (no option quotes exist).** For each fear-signal day D, on the next day N:
- payoff = max(close / open - 1, 0) of SPY's daily bar, less 1% for selling at the bid;
- premium = k x VIX(D) / 100 / sqrt(252) as a share of SPY, where k is the average of [call ask / SPY] / [VIX / 100 / sqrt(252)] over
  the 15 real trades of Z6 (so the estimate is anchored to real asks on fear mornings, spread included);
- return = (payoff - premium) / premium.
**Estimator check first:** the same formula on the 15 real trade days (SPY 09:35 -> 15:55 from minute bars) must give a mean within
15 points of the real +63.9%; if not, Z6b is reported as unreliable and supports nothing.
**Reading (fixed):** Z6b SUPPORTS the lead only if, on 1994-2015: the mean estimated return is > 0 with a one-sided 95% episode
bootstrap bound > 0; it is > 0 without the 2 best days; and both halves (1994-2004, 2005-2015) are > 0. Otherwise it does not.
Either way it is an estimate; only forward trades on real quotes can confirm the lead.

### Z6b RESULT (26 Nov 2026 00:39 AEST, clock-read; `zdte_z6b_estimate_v1.py` -> `optB_out_v1\zdte_v1\z6b.log`, `z6b_result.json`): POSITIVE, BUT DOES NOT MEET THE SUPPORT RULE
- **Estimator check passed:** k = 0.355 (the call's ask is 0.355 of one day's sigma implied by the signal day's VIX). On the 15 real
  days the formula gives +60.0% against the real +63.9% (3.9 points apart; day-by-day correlation 0.98).
- **1994-2015 (113 signal days, 41 episodes):** SPY open-to-close +43.2 bp, up on 58% of days. Estimated call return **+26.1% of
  premium** (median -67%, 40% winners), +9.0% without the 2 best, 61% of episodes positive. **Episode bound -2.9: just below zero.**
  - 1994-2004 (55 days): +46.7%, bound +4.2, +11.6% without the 2 best.
  - 2005-2015 (58 days): **+6.6%, bound -28.5, -12.2% without the 2 best.** SPY rose on only 48% of those mornings.
- For scale (not tests): the same estimate on all 29 signal days of 2016-23 is +87.8%; on the 6 of 2024-26, +162% (bound -3.1).
**Reading.** On the 22 years before the test period the trade is estimated positive in both halves, and that is all: the bound is
below zero and 2005-2015 is close to nothing. By the rule filed above, Z6b does not support the lead. It does not contradict it.

### Z6c RESULT (26 Nov 2026 00:39 AEST, clock-read; `zdte_z6c_chain_days_v1.py`, train2 `~/mm/zdte_v1/z6c`): two trades, one each way
| Day | SPY 09:35 | Call | Paid | SPY to 15:55 | Sold 12:00 | Sold 15:55 |
|---|---|---|---|---|---|---|
| 2026-03-30 | 638.86 | 639 | $2.05 | -107 bp | -57.8% | **-100.2%** |
| 2026-03-31 | 639.70 | 640 | $2.03 | +159 bp | -18.9% | **+381.1%** |
Mean +140% on two trades: the same all-or-nothing profile as the 15. They decide nothing.

### Where Z6 stands
- Real quotes: 17 trades (15 + 2), 9 winners, mean about +73% of premium, carried by six days above +200%.
- Estimate on 1994-2015: +26%, not clear of zero; weak in 2005-2015.
- **Verdict: a LEAD worth forward paper, not a strategy.** The honest expectation is nearer the long-run estimate (+26%, with half
  the trades losing most of the premium) than the +64% of 2016-23.
- About 1.6 fear signals a year start a 5-day trade under v2.0; counted by signal DAYS there are about 5 a year (148 in 33 years),
  bunched in crises. This is a rare trade.
- Days that could add real-quote evidence with a pull of a few cents (owner's OK): 2024-08-06, 2025-04-07, 04-08, 04-09, 2026-11-23,
  and the 14 signal next-days of 2016-2022 that had no same-day SPY expiry (those would need SPX or a next-expiry option instead).

### Exploration after Z6 (26 Nov 2026 00:40 AEST; share prices only, no options; recorded so it is not mistaken for a test)
Next day's session (open -> close) by what the signal day looked like, 1994-2015 / 2016-2023 / 2024-2026:
- VIX >= 30 and RSI dip (trigger A): +43.2 bp (se 25.5, 113) / +116.5 bp (se 36.8, 29) / +175.0 bp (6).
- VIX >= 30 without the dip: +7.2 / -7.0 / -56.2 bp. VIX 25-30 with the dip: +14.0 / -30.7 / -93.2 bp. VIX 20-25 with the dip:
  -13.5 / +8.9 / +49.6 bp. VIX under 20 with the dip: -0.7 / +1.4 / -28.0 bp. VIX >= 40 (any): +13.5 / +32.8 bp.
- Days 2 to 5 after a trigger-A signal day: +2.9, +0.9, +25.0, +43.4 bp (1994-2015); +30.1, +11.4, +5.9, +43.8 bp (2016-23).
**Reading.** The next-session move belongs to the fear dip alone: neither a high VIX without the dip nor a dip without a high VIX
has it. There is no broader rule here, so Z6 cannot be widened to trade more often. (Day 5 is +43 bp in both periods; noted, not
tested, and not to be tested as a same-day trade without a reason written first.)

---

## Z6d (filed 2026-11-26 00:46 AEST, clock-read, BEFORE it is run): is the "session after a fear dip" a general thing? Five other markets, shares only

**Why.** Z6 rests on one fact about SPY: the session after a fear dip rises far more than an ordinary day. If that is a real feature
of panics, it should show in other stock markets on their own fear dips. If it is a quirk of SPY's 148 days, it should not.

**Data.** Daily open / high / low / close of Nikkei 225, FTSE 100, DAX, Hang Seng and ASX 200 (Yahoo files already on train2 from
Part AF, `~/fwdD/hist`), and the VIX. 1994 to the files' end. Used before for the dip-buy's multi-day test (Part AF), never for a
next-session reading.

**Rule (fixed).** For each market: signal day D = its own 2-day RSI of the close, today plus yesterday, under 35, AND the last VIX
close known at that market's close (the US session BEFORE date D) at 30 or more. Outcome: the next session's open-to-close return.
A market is left out if more than 20% of its opens equal the previous close (stale opens make an open-to-close return meaningless);
the count is reported.

**Reading (fixed).** The external check SUPPORTS the mechanism only if (a) at least 4 of the markets kept have a positive mean
next-session return after signal days, and (b) the pooled mean is > 0 with a one-sided 95% bound > 0, resampling calendar MONTHS
(crises hit all markets together). Reported beside it: the same on all days of each market, and the 1994-2015 / 2016-on halves.
This is about shares. It says nothing about option prices in those markets.

### Z6d RESULT (run 2026-11-26 00:46 AEST, `zdte_z6d_other_markets_v1.py`, train2 `~/mm/zdte_v1/z6d`): DOES NOT SUPPORT

| Market | Signal days | Next session after a fear dip | All days | 1994-2015 | 2016 on |
|---|---|---|---|---|---|
| Nikkei 225 | 150 | +2.8 bp (se 19.8), up 51% | -1.8 bp | +9.0 bp | -15.0 bp |
| Hang Seng | 161 | +18.1 bp (se 18.4), up 55% | -3.0 bp | +28.6 bp | -12.8 bp |
| DAX | 149 | +8.6 bp (se 25.0), up 51% | -0.2 bp | +5.8 bp | +18.3 bp |
| ASX 200 | 151 | left out: 36% of opens equal the previous close | | | |
| FTSE 100 | 134 | left out: 77% of opens equal the previous close | | | |

Pooled over the three kept: 460 signal days in 70 months, mean +10.0 bp, month-resampled 95% bound -9.1 bp. Three of three are
positive, but the rule needed four positive markets and a bound above zero; neither is met. **Reading: the other markets do not
confirm it.** The sign is right everywhere and the size is a tenth to a quarter of SPY's (+43 bp 1994-2015, +117 bp 2016-23), with
standard errors as large as the means. Two of the three turn negative after 2016. So the large next-session rise is, on this
evidence, a US feature (or SPY luck), not a general property of panics. This lowers my confidence in Z6; it does not change the
forward-paper plan, which is the only test that counts.

---

## Z7 (filed 2026-11-26 00:51 AEST, clock-read, BEFORE it is run): a same-day call on Fed-decision mornings, sold before the statement

**Why.** Tonight's arithmetic: a same-day at-the-money call pays when the session's expected rise is more than about a tenth of the
day's usual move (Z6 fits: +117 bp expected, +64% on premium). The one other share effect of that size on record is the drift
before a Fed decision: +0.18% from the prior close to 13:55 on 63 meetings, +0.12% on 20 later ones (inventory row 38). And before
the statement a same-day option should lose little time value, because most of the day's expected move is still ahead.

**Known before running (disclosed).** The share drift is measured from the PRIOR CLOSE; how much of it falls after 09:35 is not
known to me. Z4 showed that from 13:55 on the straddle is overpriced on Fed days. Morning option prices on Fed days have not been
read. My prior: more likely to fail (the drift has weakened since it was published, and part of it is overnight).

**Data.** SPY same-day quotes 2016-2023 and the SPY 1-minute panel; the 64 scheduled Fed decision days in Z4's list (56 had quotes).

**Trades (fixed).** Strike = the $1 strike nearest SPY at 09:35 (the close of the 09:34 bar). Buy at the ask stamped 09:36, sell at
the bid stamped 13:55. $0.007 a share each way; a missing quote uses the first valid one within 2 minutes, else the day is dropped.
- **G1 (primary): the call.**
- G2: the straddle (does it hold its value before the statement?). G3: the put. G4: the call sold at 12:00.
- Reference: G1 on the Wednesdays that are not Fed days. Reported beside it: SPY's own move 09:35 to 13:55, and prior close to 09:35.

**Reading (fixed).** G1 is a **LEAD** only if ALL hold: mean return on premium > 0 with a one-sided 95% bootstrap bound > 0; mean > 0
in both halves (2016-19, 2020-23); mean > 0 without the 2 best days; positive in at least 5 of 8 years. G2-G4 are reported; one of
them counts only with a 98.75% bound. A lead means forward paper on eight meetings a year, nothing more.

### Z7 RESULT (26 Nov 2026 00:51 AEST, clock-read; `zdte_z7_fed_morning_call_v1.py` -> `optB_out_v1\zdte_v1\z7.log`, `z7_result.json`, `z7_trades.csv`): FAIL
56 Fed days with quotes (2 dropped), 319 other Wednesdays.

| Cell, 09:35 -> 13:55 | Fed days | Other Wednesdays |
|---|---|---|
| **G1 call (primary)** | **-13.0%** of premium (mid -9.5%), 32% winners, halves -25.2 / -2.4, 2 of 8 years | +3.1% (median -30%; bound -9.6) |
| G2 straddle | -9.7% (0 of 8 years) | -10.6% (0 of 8 years) |
| G3 put | +1.4% (median -10%; 3 of 8 years) | -17.4% |
| G4 call sold 12:00 | -6.2% | -5.6% |

- **The drift before the Fed is an overnight thing.** SPY from the prior close to 09:35: +14.9 bp (se 6.0) on Fed days against +4.6 bp
  on other Wednesdays. From 09:35 to 13:55: +3.0 bp (se 3.6), up on only 41% of Fed mornings.
- Fed mornings are quiet (SPY moves 20 bp to 13:55 against 43 bp), but the option costs more ($142 against $104), so the straddle
  loses the same 10% as on any Wednesday. The idea that it "holds its value before the statement" is wrong: it holds dollars, and the
  quiet morning takes them anyway.
**Reading.** Fail, closed. The overnight part (+15 bp) is the size of the overnight effects Z1 / Z1b / Z2 already could not turn into
an option profit (a night costs about 10% of a next-day option's price).

---

## Z8 (filed 2026-11-26 00:58 AEST, clock-read, BEFORE it is run): a screen of day-types for a session drift big enough to pay for a same-day option

**Why.** Z6 and Z7 agree with one piece of arithmetic: a same-day at-the-money option costs about 0.4 of the day's usual move, so
it pays only where the session's EXPECTED move (open to close, one direction) is at least about a tenth of its usual size. Rather
than guess day-types one at a time, screen a fixed list once, on share prices, and send only what passes to an option test.

**Data.** SPY daily open / high / low / close 1994 - 20 Nov 2026 (`optB_out_v1\stitched_daily_now.csv`, not dividend-adjusted) and the VIX close.
Outcome: the NEXT session's open-to-close return. Conditions 1-20 are known at the close of day D; 21-24 at the open of the session itself.

**The list (fixed; 24 conditions).** RS = 2-day RSI of the close, today plus yesterday.
1 RS < 35, close above SMA200. 2 RS < 35, close below SMA200. 3 VIX at least 20% above the mean of its previous 10 closes.
4 the same with close above SMA200. 5 day down 2% or more. 6 day down at least 1.5 x the prior 20-day standard deviation.
7 day up 2% or more. 8 three down closes in a row. 9 five-day return -5% or worse. 10 close in the bottom tenth of the day's range.
11 close in the top tenth. 12 lowest close in 20 days. 13 highest close in 20 days. 14 VIX 30 or more and a down day.
15 VIX 30 or more and close below the lower Bollinger band (20, 2). 16 RS > 165 (overbought), close above SMA200. 17 RS > 165, close below SMA200.
18 last trading day of the month (the session is the first of the next). 19 VIX 30 or more and an up day of 2% or more.
20 trigger A (RS < 35 and VIX 30 or more; known, the yardstick).
21 open at least 1% below the prior close. 22 open at least 1% above. 23 open at least 1% below with prior VIX 25 or more.
24 open at least 1% above with prior VIX 25 or more.

**Reading (fixed).** For each condition, in 1994-2015 and in 2016-2023: n, mean, standard deviation, mean / sd. A condition is a
**CANDIDATE** only if mean / sd has the same sign and is at least 0.10 in size in BOTH periods, with at least 30 days in 2016-23 and
a pooled |t| of 2 or more. 2024-26 is shown, not used. With 23 new conditions and two periods each I expect about half a false
candidate by luck, so a candidate earns only an option test on the 2016-23 quotes with its own pre-set rule (a call for a rise, a
put for a fall, 09:35 to 15:55, as Z6), and that test can only earn forward paper.

### Z8 RESULT (26 Nov 2026 00:57 AEST, clock-read; `zdte_z8_session_drift_screen_v1.py` -> `optB_out_v1\zdte_v1\z8.log`, `z8_result.json`): SIX CANDIDATES, IN THREE FAMILIES
All days, next session open to close: +0.1 bp (1994-2015), +2.3 bp (2016-23), +0.4 bp (2024-26); a session's standard deviation is 85-100 bp.

| Condition | 1994-2015 | 2016-2023 | 2024-2026 (shown only) | Pooled t |
|---|---|---|---|---|
| 05 day down 2% or more | +24.7 bp, ratio 0.12 (246) | +23.0 bp, 0.15 (78) | +26.1 bp (15) | 2.24 |
| 09 five-day return -5% or worse | +58.1 bp, 0.22 (130) | +38.7 bp, 0.20 (53) | +63.4 bp (7) | 2.85 |
| 14 VIX 30 or more and a down day | +25.9 bp, 0.12 (299) | +43.7 bp, 0.26 (85) | +82.6 bp (11) | 2.75 |
| 10 close in the bottom tenth of the range | +15.6 bp, 0.13 (628) | +11.8 bp, 0.10 (194) | +6.3 bp (58) | 3.49 |
| 22 open 1% or more above the prior close | +21.6 bp, 0.12 (234) | +23.5 bp, 0.18 (88) | -8.1 bp (28) | 2.40 |
| 24 the same with prior VIX 25 or more | +30.9 bp, 0.15 (151) | +40.4 bp, 0.29 (67) | -51.7 bp (10) | 2.65 |
| 20 trigger A (yardstick) | +41.5 bp, 0.15 (114) | +115.5 bp, 0.59 (30) | +175.0 bp (6) | 2.64 |

- **Family 1, the session after a hard fall in a stressed market (05, 09, 14, and trigger A).** The same thing seen four ways; trigger A
  is its sharpest form. Near misses of the same family: RS < 35 below the 200-day average (+13.7 / +28.9 bp), VIX 30+ below the lower band.
- **Family 2, the session after a weak close (10).** Small (12-16 bp) but on 820 days, the best t of the list.
- **Family 3, a session that opens 1% or more higher keeps rising (22, 24),** more so in a stressed market. Both turn negative in 2024-26.
- Nothing on the short side: no condition has a falling next session in both periods.
More candidates than luck alone would give (about half of one expected), but they are three families, not six findings.
Ratios of 0.10-0.29 put the expected option result between about zero and +25% of premium by the arithmetic above: thin.

---

## Z9 (filed 2026-11-26 00:59 AEST, clock-read, BEFORE it is read): the six Z8 candidates as same-day calls, 2016-2023 quotes

**Trade (fixed, the Z6 primary cell).** On the session the condition points to: the $1 strike nearest SPY at 09:35, the same-day call
bought at the ask stamped 09:36, sold at the bid stamped 15:55, $0.007 a share each way. These results already sit in
`z6_trades.csv` for all 1,204 expiry days; they have been read only for the trigger-A days (+63.9%, 15 trades) and as one reference mean (-6.2%).

**Disclosed.** Conditions 05, 09 and 14 contain most of the 15 trigger-A trades, which are known to have won. So every cell is read
two ways and **the verdict is on the second: (a) all its days; (b) without the 15 trigger-A trade days** (what is new).

**Reading (fixed).** A condition is a **LEAD** only if, on (b): mean return on premium > 0; one-sided day-bootstrap bound > 0 at the
99.17% level (six cells); mean > 0 in both halves (2016-19, 2020-23); mean > 0 without the 2 best days; positive in at least 5 of 8
years. Passing all of these with the plain 95% bound only = an **observation** (recorded, no paper yet). Until late 2022 only
Monday, Wednesday and Friday had a same-day expiry, so each cell holds about half of its condition days.

### Z9 RESULT (26 Nov 2026 00:59 AEST, clock-read; `zdte_z9_candidates_calls_v1.py` -> `optB_out_v1\zdte_v1\z9.log`, `z9_result.json`): NONE PASSES
1,201 expiry days with a call result; all days -5.3% (mid +1.5%). Verdict column is reading (b), without the 15 trigger-A trade days.

| Condition | (a) all days | (b) without trigger-A days | Halves (b) | Years + | Verdict |
|---|---|---|---|---|---|
| 05 day down 2%+ | -12.3% (45) | **-20.4%** (41), SPY +13.5 bp | -15.9 / -21.6 | 2 of 7 | no |
| 09 five-day return -5% | -4.2% (29) | **-32.0%** (21), SPY -19.0 bp | -27.7 / -33.7 | 0 of 4 | no |
| 14 VIX 30+ and a down day | +17.7% (52) | **+2.4%** (39), mid +9.1%, bound95 -26.5 | +9.3 (1 day) / +2.2 | 3 of 4 | no |
| 10 close in bottom tenth | -10.5% (107) | **-13.9%** (102), SPY -0.7 bp | -29.9 / -7.5 | 3 of 8 | no |
| 22 open 1%+ higher | +6.5% (55) | **+4.7%** (51), mid +12.7%, bound95 -18.4 | -16.9 / +12.1 | 4 of 7 | no |
| 24 open 1%+ higher, prior VIX 25+ | +24.0% (40) | **+23.3%** (36), mid +32.5%, 53% winners, bound95 -5.3, bound99.17 -17.2, without 2 best +7.7 | +53.6 (4 days) / +19.6 | 6 of 7 | no (near miss) |

- **The hard-fall family is trigger A and nothing else.** Take the 15 trigger-A days out and the calls lose (-20%, -32%) or do nothing
  (+2%). A hard fall or a high VIX alone is not enough; it takes the 2-day RSI dip with VIX 30 or more. This is the second independent
  reading tonight that says so (the first was the share exploration after Z6).
- **The weak close is not there on expiry days** (SPY -0.7 bp, call -14%): the 12-16 bp of the daily screen does not survive.
- **The 1% higher open in a stressed market is the one near miss:** +23% on 36 trades with SPY +58 bp in the session, positive in 6 of
  7 years and in both halves, but its 95% bound is below zero and the share screen shows it REVERSED in 2024-26 (-52 bp on 10
  sessions, 3 up). Not a lead, not an observation by the rule. Noted because 23 Nov 2026 was such a session (open +5%, prior VIX 35.9).
**Reading.** No new lead. The screen answers the question it was built for: across 24 day-types there is no second place, besides
the fear dip, where the session's expected move is large enough to pay for a same-day option after the spread.

---

## Z10 (filed 2026-11-26 01:00 AEST, clock-read, BEFORE it is run): are puts overpriced at the open after a big fall? (McMillan p. 509)

**Source.** Book-rules candidate O1: the morning after a large down day puts are "notoriously overpriced" in the opening minutes.
This is a claim about the option's PRICE in the first half-hour, not about direction. Never tested here.

**Known before running (disclosed).** Z9 just showed that calls bought at 09:35 after a 2% down day lose (-20%), with SPY +13.5 bp
in the session. Opening spreads are the widest of the day. My prior: the measurement may show something at mid; a two-leg trade
across the opening spread probably cannot keep it.

**Data.** SPY same-day quotes and 1-minute panel, 2016-2023.

**Step 1, a measurement at mid (no trade).** Days: expiry days whose previous session fell 1.5% or more close to close ("after a
fall"); control: all other expiry days. Strike = the $1 strike nearest SPY's first 1-minute close (09:30 bar). The at-the-money
straddle and the put alone, at the middle price, stamped 09:32, 09:35, 09:45 and 10:00 (first valid quote within 2 minutes).
Read: the change from 09:32 to 10:00 as a percent of the 09:32 price, after-fall days against control days.

**Gate (fixed).** Step 2 runs only if the straddle's mean change on after-fall days is at least 5 points BELOW the control's.

**Step 2 (only if the gate passes).** Sell the put at that strike and buy the put $2 lower, at the quotes stamped 09:32 (sell at the
bid, buy at the ask); buy the spread back at 10:00 (buy at the ask, sell at the bid); $0.007 a share per leg each way. Result in
dollars a spread and as a share of the risk ($2 less the credit). **LEAD** only if: mean > 0 with a one-sided 95% day-bootstrap
bound > 0, both halves > 0, mean > 0 without the 2 best days, positive in at least 5 of 8 years.

### Z10 RESULT (26 Nov 2026 01:00 AEST, clock-read; `zdte_z10_open_after_fall_v1.py` -> `optB_out_v1\zdte_v1\z10.log`, `z10_result.json`, `z10_days.csv`): GATE FAILS, STEP 2 NOT RUN
1,201 expiry days; 79 after a fall of 1.5% or more; 1,122 control.

| Middle price, 09:32 -> 10:00 | After a fall | Control | Difference |
|---|---|---|---|
| Straddle | -2.84% (median -4.6%) | +0.38% (median -2.2%) | **-3.22 points** (se 1.12) |
| Put alone | +7.40% | -0.81% | +8.21 (se 5.09) |
| Call alone | -9.54% | +0.35% | -9.89 (se 3.74) |
SPY 09:31 to 10:00: -10.5 bp after a fall (average size 32 bp) against +0.8 bp (19 bp). Straddle at 09:32: $387 against $210; the
spread is 1.9% of the middle price on both kinds of morning.

- **Half of the book's claim holds:** the opening straddle after a fall is marked down about 3 points more by 10:00 (nearly 3 standard
  errors). That is under the 5-point gate, and under what two crossings of a 1.9% spread cost, so no trade follows from it.
- **The other half is wrong on these days:** puts were not the overpriced side. SPY kept falling in the first half-hour (-10.5 bp), so
  puts GAINED 7% at mid and calls lost 10%. Selling puts into that opening would have lost on direction.
- This fits Z9: the session after a hard fall recovers later in the day if at all (+13.5 bp from 09:35 to 15:55), not at the open.
**Reading.** Gate fails; closed. (The first-half-hour continuation, -10.5 bp, is a secondary reading on 79 days; not tested, not a lead.)

---

## Z11 (filed 2026-11-26 01:02 AEST, clock-read, BEFORE it is run): same-day options on CPI and jobs-report mornings (book-rules candidate E1, cell a)

**Source.** The books disagree about options after a scheduled release (Augen: volatility falls after a report and the first
reaction often reverses; Passarelli: sell before, buy back after; Elder: stand aside). The inventory gap "CPI and jobs-report
mornings: never with options".

**Known before running (disclosed).** Over all days the long straddle loses at every hour of the price map and the short butterfly
was worst at 09:35. SPY shares on these days showed nothing (row 27). The release is at 08:30, an hour before the open, so by 09:35
the first reaction is in the price. My prior: nothing; if anything the straddle is LESS overpriced than on an ordinary morning.

**Data.** SPY same-day quotes and 1-minute panel; CPI and non-farm payroll dates 2018-2023 (`us_events_2018_2024.csv`, scheduled only).

**Trades (fixed).** Strike = the $1 strike nearest SPY at 09:35; fills at the quotes stamped 09:36, every leg crossed, $0.007 a share
per leg each way; exit at the quotes stamped 15:55 (12:00 for H3); first valid quote within 2 minutes, else the day is dropped.
- **H1 (primary): buy the straddle at 09:35, sell at 15:55.**
- H2: sell the $2 iron butterfly at 09:35, buy it back at 15:55. H3: the straddle sold at 12:00.
- Reference: the same cells on all other expiry days of 2018-2023.

**Reading (fixed).** H1 is a **LEAD** only if: mean return on premium > 0 with a one-sided 95% day-bootstrap bound > 0; mean > 0 in
both halves (2018-20, 2021-23); mean > 0 without the 2 best days; positive in at least 4 of 6 years. H2 or H3 counts only with a
98.33% bound (three cells).

### Z11 RESULT (26 Nov 2026 01:02 AEST, clock-read; `zdte_z11_release_mornings_v1.py` -> `optB_out_v1\zdte_v1\z11.log`, `z11_result.json`, `z11_trades.csv`): FAIL
113 release days with quotes (43 CPI, 70 jobs reports), 917 other expiry days, 2018-2023.

| Cell | Release days | Other days | CPI days | Jobs days |
|---|---|---|---|---|
| **H1 straddle 09:35 -> 15:55 (primary)** | **-13.5%** (mid -7.6%), 1 of 6 years | -8.6% | -30.9% (0 of 6 years) | -2.9% |
| H2 short $2 butterfly 09:35 -> 15:55, on risk | -24.1% (mid +0.8%) | -24.2% | -2.4% (mid +21.4%; bound -25.6) | -37.4% |
| H3 straddle 09:35 -> 12:00 | -3.7% | -5.2% | -12.3% | +1.6% (bound -7.1) |

- SPY moves no more on a release day after 09:35 than on any other day (61 bp both), and the straddle costs about the same ($256 / $244).
- **CPI mornings are the one place the same-day straddle is clearly dearer than the move:** bought at 09:35 it lost 31% (both halves,
  all 6 years); SPY moved 53 bp against 61. The matching short butterfly keeps +21% of its risk at mid and -2% after four crossings
  each way: the same story as every premium-selling structure here. 43 days; a secondary cell; not a lead.
- Jobs mornings are the opposite (the straddle about breaks even, the short butterfly loses 37%), so "release days" is not one thing.
**Reading.** Fail, closed. (CPI-morning short premium is the first thing to look at if fills near the middle price can ever be shown.)

---

## Z12 (filed 2026-11-26 07:30 AEST, clock-read, BEFORE the quotes are pulled): owner-approved small pull of unread days

**Owner, 26 Nov 2026 ~07:25 AEST: "123 all approved"** (1 start the Z6 recorder, 2 this pull, 3 the mid-fill question).

**Correction before any result.** Z4b said "the 14 Fed days of 2024 - Oct 2025". The count is **15**: 8 in 2024 (31 Jan, 20 Mar,
1 May, 12 Jun, 31 Jul, 18 Sep, 7 Nov, 18 Dec) and 7 in 2025 (29 Jan, 19 Mar, 7 May, 18 Jun, 30 Jul, 17 Sep, 29 Oct). All are
published Fed decision days; 7 Nov 2024 is a Thursday.

**Pull (fixed).** Databento OPRA cbbo-1m, SPY same-day calls and puts, $1 strikes round(S) - 4 .. round(S) + 4, where S is SPY's
1-minute close just before the first window (from the 2024-25 minute file). Windows, New York time, [start, end):
- Fear mornings 2024-08-06, 2025-04-07, 2025-04-08, 2025-04-09: 09:35-09:39, 12:00-12:03, 15:55-15:58.
- Fed days: 14:35-14:39, 15:00-15:03, 15:30-15:33, 15:55-15:58.
Cost check (free) before every request; a separate ledger capped at US$0.10 for this pull, US$0.01 a request; cost written before
each paid request. 2026-11-23 is not in this pull (the Z6 recorder took it: -30.7%, recorded as direction known).

**Trades (fixed, exactly the earlier rules).** Fear mornings = Z6 primary: strike = $1 strike nearest SPY from put-call parity at
09:35, call bought at the ask stamped 09:36 (first valid quote within 2 minutes), sold at the bid stamped 15:55 (12:00 shown).
Fed days = Z4b / F4: strike nearest parity at 14:35, straddle bought at the asks stamped 14:36, sold at the bids stamped 15:55
(15:00 and 15:30 shown). $0.007 a share per leg each way. A day without a valid exit quote: valued at the bid of 0 and counted.

**Disclosed.** SPY's own prices on all 19 days have been seen (the 2024-25 minute file was opened on 24 Nov; the four fear mornings
are among the six 2024-26 sessions behind "+175 bp"). Only the option prices are new.

**Reading (fixed).**
- **Fear mornings.** Four trades cannot confirm anything. They can count against: if their mean return on premium is below zero
  (SPY rose on most of them, so the option price would have eaten a known rise), Z6 is downgraded from LEAD to OBSERVATION; forward
  paper continues either way. Reported beside it: all real-quote trades together (15 + 2 + 1 + these 4).
- **Fed observation (Z4b rule, count corrected).** On the 23 unread-before-tonight Fed days together (the 8 of the chain year, read
  at 00:31 as -5.6% with 3 of 7 winners, plus these 15): the straddle becomes a LEAD for forward paper only if the mean return on
  premium is above zero AND more than half the days win. Otherwise it is closed.

### Z12 RESULT (26 Nov 2026 07:54 AEST, clock-read; pull `zdte_z12_pull_v1.py` US$0.00197, reading `zdte_z12_read_v1.py` -> `optB_out_v1\zdte_v1\z12_read.log`, `z12_fear.csv`, `z12_fed.csv`, `z12_result.json`)

**Fear mornings (Z6 rule): NOT downgraded; the lead stands as it was.**

| Morning | Call bought 09:36 | 12:00 | 15:55 | Note |
|---|---|---|---|---|
| 2024-08-06 | $3.43 (spread 0.9%) | +108.6% | **+24.1%** | SPY +74 bp 09:35-15:55 |
| 2025-04-07 | - | - | **dropped** | every quote 09:36-09:38 crossed (bid above ask): no valid entry, counted as dropped |
| 2025-04-08 | $5.12 | -61.4% | **-100.3%** | no valid 15:55 bid: valued at 0 by the rule (SPY reversed from +4% to a down close) |
| 2025-04-09 | $8.18 | -35.9% | **+485.0%** | the tariff-pause day |
Mean of the three trades +136.3% (12:00 exit +3.8%), two winners. By the rule a negative mean would have downgraded Z6; it did not.
**All real-quote Z6 trades so far: 21** (15 of 2016-23, 30-31 Mar 2026, 23 Nov 2026, these 3): mean **+77%** of premium, **11 winners**,
plus 1 dropped morning. Without the two largest (+485%, +381%) the mean is about +40%. The profile is unchanged: half the trades lose
most of the premium and one or two very large days carry the result. Every one of these had its direction already seen in share prices.

**Fed observation (straddle 14:36 -> 15:55): CLOSED.** 15 Fed days of 2024-25: **-2.6%** of premium (median -40.9%, mid +2.6%),
5 winners; 15:00 +3.0%, 15:30 +7.2%; SPY moved 46 bp after 14:35; straddle $322. With the chain year (7 days with a 15:55 quote):
**-3.6% on 22 days, 8 winners. The rule needed mean > 0 and more than half winning: neither.** The +15.6% of 2016-23 did not carry
forward; one day (18 Dec 2024, +310%) is most of what is left.

---

## Z13 (filed 2026-11-26 07:56 AEST, clock-read, BEFORE it is run): would a limit order at the middle price have filled? (owner's item 3)

**Why.** Three structures are positive at the middle price and negative when every leg crosses the spread (day calendar, CPI-morning
short butterfly, news-eve call). Owner, 26 Nov: item 3 approved. **I cannot place orders; real one-contract tests are the owner's to
place** (plan: `PLAN_2026-11-26_mid-fill-live-test.md`). This is the free part: a measurement from data on hand.

**Data.** SPY same-day quotes 2022-2023 (`opra_0dte`, book at each minute's start) and the free SPY option TRADE bars 2022-2023
(Hugging Face, 1-minute open / high / low / close of trade prices, all exchanges). Never used for fills before.

**Contracts and times (fixed).** Every same-day expiry day of 2022-23. Calls and puts at the $1 strike nearest SPY (at the money)
and 2 strikes away on each side (the butterfly wings). Posting stamps t: 09:36, 10:01, 12:00, 14:00, 15:30, 15:55.
- **Order:** a BUY limit and, separately, a SELL limit at the middle price M = (bid + ask) / 2 of the quote stamped t, rounded to the
  cent toward the worse side for us (buy: up, sell: down).
- **Fill proxies, over the N minutes after posting (N = 1, 3, 5):** loose = some trade printed at M or better for the counterparty
  (buy: a trade at or below M; sell: at or above M); **strict = a trade printed THROUGH M by at least one cent** (buy: at or below
  M - 0.01; sell: at or above M + 0.01). The strict one is the one I read: a trade through our price means our resting order should
  have been taken first (the loose one ignores the queue and is an upper bound).
- **Policy compared with crossing at once:** post at M, and if the strict proxy says no fill within N minutes, cross at the quote
  stamped t + N. Saving a leg = (cost of crossing at t) - (cost of the policy), in cents and as a share of the half-spread at t.
  This counts adverse selection: when price runs away, the fallback crosses at a worse quote.
- **Alignment check (diagnostic, fixed now):** share of trade-bar closes inside [bid, ask] of the quote stamped one minute later
  against the same minute; the trade bar for minute T is taken to cover T:00 - T:59 (the usual convention), and the check is reported.

**Reading (fixed).** Mid-price limits are **worth a real one-contract test** only if, on at-the-money legs, the strict-proxy policy
at N = 3 saves on average at least half of the half-spread, both at the entry stamps of the three structures (09:36, 10:01) and at the
exit stamp (15:55), in both years. If not, the free data does not support it and I will say so; the owner may still test it live.
No structure is re-priced in this step (that would be a new numbered test).

### Z13 RESULT (26 Nov 2026 07:57 AEST, clock-read; `zdte_z13_midfill_v1.py` -> `optB_out_v1\zdte_v1\z13.log`, `z13_result.json`, `z13_rows.csv.gz`): MID-PRICE LIMITS DO NOT HELP, BY THE FREE DATA
415 days of 2022-23, 20,615 order cases. Alignment check: a trade-bar close sits inside the quote of the NEXT minute's start 60% of
the time (32% for the same minute), so the bar for minute T does cover T:00 - T:59; but 40% of prints fall outside the quote (complex
multi-leg orders print outside it), so the fill proxy is generous.

| At the money, wait 3 minutes then cross | Spread | Filled (strict) | Saving a leg vs crossing at once |
|---|---|---|---|
| 09:36 buy / sell | 2 c | 93% / 94% | **-1.2 c / -0.6 c** (-0.92 / -0.46 of the half-spread) |
| 10:01 buy / sell | 2 c | 95% / 94% | **-0.6 c / -0.4 c** |
| 15:55 buy / sell | 3 c | 87% / 85% | **-2.6 c / -1.7 c** |
| Wings (2 strikes out), any time | 4-10 c | 77-90% | -0.4 to -3.1 c |
Not one at-the-money cell at the three test stamps saves anything in both years; the rule needed half the half-spread.

- **Why.** An at-the-money same-day SPY option is only 2 cents wide, so a fill at the middle saves about 1 cent. The orders that do NOT
  fill are the minutes when the option runs away (at 09:36 the middle moved +34 cents on the unfilled buys), and crossing late costs far
  more than the fills saved. This is adverse selection, and the generous proxy understates it.
- So the gap between "at mid" and "crossed" in the earlier tests is not money a patient order can collect leg by leg. For the
  structures that were positive at mid, the crossing cost comes from the many legs and the 4-10 cent wings, not from impatience.
- **Not answered by this data:** a multi-leg order sent as ONE package (a complex order), which market makers sometimes fill inside the
  legs' quotes. Only real orders can show that; the plan for the owner is in `PLAN_2026-11-26_mid-fill-live-test.md`.
**Reading.** By the pre-set rule the free data does not support mid-price limits. Closed for leg-by-leg orders.

---

## Z14 (filed 2026-11-26 08:59 AEST, clock-read, BEFORE it is run): selling same-day premium with defined risk, short strikes away from the money, held to the close (owner: "work out a viable short term strategy")

**Why.** The full Greek check (`PREREG_2026-11-26_greek-edge-0dte_v1.md`) found the one consistent short-term edge: same-day options are
priced 6-9% above the movement that follows, so it belongs to sellers. The defined-risk sale tested so far (the $2 iron butterfly AT the
money, four legs bought back at the close) lost it to the spread. Never tested on quotes: short strikes AWAY from the money (where most
of the premium survives and the price rarely gets to), and holding to settlement so that only the entry crosses the spread (SPX is
cash-settled; on SPY this is a stand-in). The SPY file of 2016-23 cannot do it (it only holds strikes near the day's range).

**Data.** The owner's full SPY chain, 3 Nov 2025 - 29 Oct 2026 (every strike, 1-minute quotes; used before, never for this). SPY's
official closes (daily file).

**Trades (fixed).** Every day (same-day expiry). Entry stamps 10:00, 12:00, 14:00; S = SPY from put-call parity at the stamp; M = the
at-the-money straddle's middle price at the stamp (the market's expected move for the rest of the day).
- Short strikes at distance z x M from S (z = 0.5, 1.0, 1.5; about 30, 18 and 8 delta), the $1 strike nearest; long strikes $2 or $5
  further out. Structures: put credit spread, call credit spread, iron condor (both).
- Entry: the quotes stamped one minute later, every leg crossed (sell at the bid, buy at the ask); $0.007 a share per leg.
- **Exit (a) "SPY as it is":** bought back at the 15:55 quotes, every leg crossed, $0.007 a share per leg (value clipped to 0..width).
- **Exit (b) "held to settlement" (stand-in for SPX):** settled at intrinsic value on SPY's official close; no exit crossing or fee.
- Result: dollars and return on the money at risk (width less credit; for the condor, width less both credits).

**Primary cell (fixed now): iron condor, z = 1.0, $5 wide, entered 12:00, exit (b).** It is a LEAD for step 2 only if ALL hold: mean
return on risk > 0; one-sided 95% day-bootstrap bound > 0; > 0 in both halves (Nov 2025 - Apr 2026, May - Oct 2026); > 0 without the 2
best days. Every other cell (108 in all) is reported; one counts only with a bound corrected for 108 cells. The worst day of each cell is
reported beside its mean.
**Step 2 (only after a lead, owner's OK for the pull):** the same rule on real SPX quotes 2016-2023 (cost estimated free first).

---

## COUNT OF TRIES AND WHAT IT MEANS (26 Nov 2026 00:40 AEST)

| Candidate | Pre-set primary | Cells read in all | Result |
|---|---|---|---|
| Z1 overnight in-the-money call, uptrend nights | 1 | 36 | not a lead |
| Z1b weak-close night, at-the-money call, 2016-23 | 1 | 9 | FAIL (closed) |
| Z2 next-day call on the eve of news | 1 | 8 + by type | not a lead (a small real tilt) |
| Z3 day calendar | 1 | 9 + splits | not a lead (best premium structure at mid) |
| Z4 Fed afternoons | 1 | 10 | primary fails; one secondary cell observed |
| Z4b the observed Fed cell on 8 new days | - | 6 | no support |
| Z5 last-half-hour fade | 1 | 8 | not a lead (direction real) |
| Z6 morning after a fear dip, same-day call | 1 | 8 | **LEAD** |
| Z6b / Z6c follow-ups | - | 7 | estimate positive but below the support rule; 2 new trades, one each way |
| Z6d the fear-dip session in 5 other stock markets (shares) | 1 (a support check) | 3 markets kept | does not support |
| Z7 Fed-morning call, sold before the statement | 1 | 8 | FAIL (the drift is overnight) |
| Z8 screen of 24 day-types (shares) | - (a screen) | 24 x 3 periods | 6 candidates in 3 families |
| Z9 the 6 candidates as same-day calls | 6 (at the 99.17% level) | 12 | none; one near miss |
| Z10 opening options after a big fall (measurement, gated trade) | 1 gate | 9 | gate fails; trade not run |
| Z11 CPI and jobs-report mornings | 1 | 12 | FAIL |
| Z12 owner-approved pull: Z6 on 4 mornings, Fed straddle on 15 days (follow-ups, no new primary) | - | 2 | Z6 stands (3 trades, +136%); Fed observation closed |
| Z13 mid-price limit fills (measurement, 2022-23 quotes + trade prints) | - (a measurement) | 36 cells | no saving; closed for leg-by-leg orders |

*(Table extended 26 Nov 00:59 AEST. The paragraph below was written at 00:40 with seven primaries; with Z7 it is eight, and the
chance of one lucky pass is about 34%; with Z11 nine, about 37%. Z9's six cells were read at a level corrected for six. Nothing added since Z6 passed.)*

**Seven primaries were tried tonight and one passed at the 95% level.** With seven tries the chance that at least one passes by
luck alone is about 30%. Z6's own numbers against that: the share of episode-resamples at or below zero is 1.35% (6.2% if single
trades are resampled); 15 ordinary days average +63.9% or more in 2.95% of random draws; its 99.3% bound (the level seven tries
would need) is -7.5%, below zero. **So Z6 does not survive a strict correction for the number of ideas tried.** What speaks for it
is not the p-value but that it is the known fear-dip effect (three periods in shares, back to 1994) seen on its first day.
That is enough for forward paper and not enough for money.

### Z14 RESULT (26 Nov 2026 08:59 AEST, clock-read; `zdte_z14_sell_otm_v1.py`, train2 `~/mm/zdte_v1/z14` -> `optB_out_v1\zdte_v1\z14.log`, `z14_result.json`): PRIMARY NOT A LEAD; A CONSISTENT PATTERN WHEN HELD TO SETTLEMENT
249 days, 12,944 trades.
- **Primary (iron condor, z 1.0, $5, 12:00, held to settlement): +1.72% of risk a trade**, 74% winners, both halves +1.8 / +1.7, without
  the 2 best +1.4, worst -100.7%; bound95 **-1.25**. Not a lead.
- **Held to settlement, 44 of 54 cells are positive** (11 with a 95% bound above zero, none with the bound corrected for 108 cells).
  By entry time: 10:00 cells +0.8% on average (13 of 18 positive), 12:00 +0.9% (13 of 18), **14:00 +2.6% (18 of 18 positive)**.
  Best: iron condor z 0.5 $2 at 14:00 +8.6% (bound95 +2.7, corrected -3.6), iron condor z 1.0 $2 at 14:00 +5.1% (+1.3), call spreads at
  12:00 / 14:00 +2.7 to +5.7%. Put spreads were about zero this year (a rising year); call spreads and condors carried it.
- **Bought back at the 15:55 quotes on SPY, 0 of 46 cells are positive** (-2% to -35%): crossing the spread a second time on small credits
  eats everything. Holding to settlement is the whole difference.
- Win rates 70-95%; every cell has days that lose the full width (worst -100%): the shape is many small gains and rare full losses.
**Reading.** Not a lead by the fixed rule (one year; the primary's bound is below zero). But the selling edge from the Greek check shows
up across the board once the exit crossing is removed, and grows later in the day. Next: the same idea on real SPX quotes, which settle
in cash, over 8 years: Z15 on the SPX last-hour file already on hand (2016-23, free), then, only if it passes, the sealed 2024-26 SPX
file once, and a paid pull for earlier entry times on the owner's word.
