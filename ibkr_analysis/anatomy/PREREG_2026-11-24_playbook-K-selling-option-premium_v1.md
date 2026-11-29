# PREREG: playbook candidates that SELL option premium (written 24 Nov 2026, 17:22 AEST, before any was tested)

Owner, 24 Nov 2026, 17:15 AEST: "Go", to testing the one family the playbook search had not tried: selling option premium instead
of picking a direction. Told beforehand: odds about 1 in 10, and the check needs 2024-25 option quotes.

## 0. What is already known (disclosed before testing)

- **This project's own research notes point the other way for same-day selling.** `research\books\BOOKS_INDEX.md`, item 17 (Sinclair,
  citing Muravyev and Ni 2018 and Jones and Shemesh 2017): S&P 500 option premium decays OVERNIGHT (about -1.0% a night for a
  hedged option) and over weekends, while during the day session hedged option returns are slightly POSITIVE (about +0.3% a day).
  A seller during the day is on the wrong side of that. I found this after the owner's "Go" and before writing any code.
- L5-O v1 (this morning): credit spreads lost 3.5% to 4.8% of risk after costs when held 15 to 120 minutes; iron butterflies 15% to
  17%. Before costs the picks were about break-even.
- P1 (23 Nov): selling an at-the-money same-day straddle and holding to expiry won 60.6% of the time after a haircut (losses larger
  than wins; the mean was not reported); no model could tell which straddles were mispriced.
- So K1 and K2 below are run because they were agreed and the data are in hand, with a prior below the 1 in 10 quoted; K3 is the
  version the research supports and needs a small download first.

## 1. Candidates

| | Situation | Rule | Reason |
|---|---|---|---|
| **K1 same-day premium, quiet uptrend days** | SPY above its 200-day average and the VIX in the low third of its last year (39% of days, where no direction rule has worked) | On a day with a same-day SPY expiry: at 10:00 ET sell the call and the put at the strike nearest the price and buy the call $2 above and the put $2 below (an iron butterfly, defined risk). Close all legs at 15:55. | The volatility risk premium (Carr and Wu 2009): option sellers are paid for bearing jump risk. Quiet uptrend days are where the day's range is smallest. |
| **K2 same-day premium, every expiry day** | Any day with a same-day expiry | The same trade on every such day. | The unconditional premium, with three times the sample. |
| **K3 overnight premium, every night** (DATA PENDING) | Every night | At 15:55 ET sell the call and the put at the strike nearest the price in the nearest expiry AFTER today, and buy the call and the put W dollars further out, W = the straddle's mid price rounded up to a whole dollar (at least $2). Buy everything back at 09:45 ET the next session. | Muravyev and Ni (2020), "Why do option returns change sign from day to night?": the premium is earned overnight. This is the option-selling counterpart of G3, but a bet on volatility, not on direction. |

**Details, K1 / K2.**
- Data: Databento OPRA 1-minute quotes of same-day SPY expiries, 2016-2023 (1,204 days, `train2:~/mm/in/opra_0dte`). The download
  holds every strike within $2 of the price at any minute, so the $2 wings are always there; wider wings are not guaranteed, which
  is why the wings are fixed at $2 (choosing wings by availability would select days by how far the market later moved).
- Decision at 10:00 (close of the 09:59 bar); fills at the quotes stamped 10:01: sell at the bid, buy at the ask. Exit at the quotes
  stamped 15:55 (the last valid quote in 15:50-15:55): buy the short legs back at the ask, sell the long legs at the bid if there is one.
- Costs: $0.70 a contract on each leg traded (four at entry; at exit the two short legs, and a long leg only if it is sold).
- A day is skipped if any leg has no usable quote at entry, the net credit is under $0.05, or the risk ($2 minus the credit) is under
  $0.05. Skips are counted and reported.
- Unit and measure for the pass rule: one trade a day; return = profit or loss per share divided by the $2 width ("return on
  width"), after costs. Return on money at risk ($2 minus the credit) is reported beside it; it is not the measure because it
  explodes on days when the credit is close to $2.
- Day labels (uptrend, VIX third) are known at the previous close and are the ones used all day today (`playbook_K_day_flags_v1.csv`).

**Details, K3.** Needs OPRA 1-minute quotes at 15:50-16:00 and the next 09:30-09:50 for the next expiry, strikes within 5% of the
price, 2016-2025. Estimated at about $1; the owner runs the download with their own key. Test 2016-23, check 2024-25. Costs as above.
Measure: return on the wing width W. Its script is written and its result read only after the data arrive.

## 2. Pass rule and periods

Test 2016-2023 with Playbook F's rule on the measure above: at least 30 trades; mean above zero with the one-sided 95% bootstrap
bound above zero; mean above zero without the 2 best trades; two-thirds of the years positive. FOUND as defined in
`PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md` section 0, with N = 20 (15 rules from this session, 3 from the other
session's Playbook B on other funds, and K1 / K2) for K1 / K2, and N = 21 for K3. **K1 and K2 have no check period today:** same-day
quotes for 2024-25 are not on disk (`hf_gemini\spy_0dte_2024.parquet` holds trade bars, not quotes). A test pass would be "check
pending", not FOUND.

Reported beside the rules: the result before costs (mid price in, mid price out); the plain straddle before costs as a share of its
price (the cleanest measure of the day-session premium); winners; the worst five days; by year; K2 split by situation (uptrend and
VIX third; below the 200-day average).

## 3. Risk note

Selling options has small frequent gains and occasional large losses; the wings cap the loss at the width minus the credit. SPY
options are settled in shares and can be assigned early, which is why every leg is closed at 15:55 and nothing is held to expiry.
Ledger: +2 rules now (K1, K2), +1 when K3 runs.

## AMENDMENT 1 (24 Nov 2026, 17:24 AEST, after a check run on 16 days that printed fills, before the full run)

The check run showed one accounting artefact: when the price ends beyond a wing, both options on that side are deep in the money
with wide quotes, and closing them at the quotes cost more than the $2 width (for example $2.16), which no trader would pay: the
pair can simply be left to expire, where it is worth exactly the width. Fix, in the seller's favour only up to what is certain:
each side's closing cost is capped at the $2 width, and a capped side pays no closing commission. Nothing else changes. The 16
check days are not a result (they were the first two expiry days of each year).

## RESULT, K1 / K2 (24 Nov 2026, 17:25 AEST; `playbook_K_same_day_premium_v1.py` on train2, output copied to `playbook_K_out_v1\`)

1,204 expiry days in the store, 1,196 trades (8 skipped: 6 a strike not in the file, 1 no entry quote, 1 no SPY price); 6 trades
had an exit leg valued at intrinsic.

**Both FAIL, decisively. Costs are six to eight times the premium.**

| Candidate | Trades | Winners | Mean per butterfly after costs | Before costs | Costs | Mean return on the $2 width | One-sided 95% bound | Years positive | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| K1 quiet uptrend days | 529 | 44.8% | -$9.91 | +$1.52 | $11.43 | -4.95% | -6.80% | 0 of 8 | **FAIL** |
| K2 every expiry day | 1,196 | 42.8% | -$10.93 | +$2.15 | $13.07 | -5.46% | -6.71% | 1 of 8 | **FAIL** |

- Average credit $109 (K1) and $121 (K2) against a risk of $91 and $79; return on risk -13.6% and -18.5% a trade.
- **There is a small premium before costs, and the wings give most of it back.** Selling the plain straddle at 10:00 and buying it
  back at 15:55 at mid prices earned +4.2% (K1 days) and +4.5% (all days) of the straddle's price, about $7 to $9 a straddle. The
  butterfly keeps only $1.50 to $2.15 of that before costs, because the wings it buys are overpriced too.
- By situation, before costs: uptrend with the VIX in its middle third is the only cell with a visible premium (+4.3% of the width,
  plain straddle +11.0% of its price, 247 trades) and it is still -1.6% after costs. Quiet uptrend +0.8% before costs; high VIX and
  below the 200-day average about zero before costs.
- No check period is needed: the test failed.

## K3 (overnight premium): NOT RUN, recommendation to drop it (24 Nov 2026, 17:26 AEST)

No data were bought and no outcome has been seen. The arithmetic from K1 / K2 argues against buying them: a four-leg round trip in
one-lot SPY options measured here costs $11 to $13, while the published overnight premium (about 1% of the option's value a night)
is about $2.50 to $4 on a one-day straddle worth $250 to $400. The premium would have to be three to four times the published
figure to cover costs. K3 stays un-run and un-counted unless the owner asks for it (about $1 of data and one command).

**Ledger: K1 and K2 add 2. The session's count is 17 rules tried on 24 Nov, one FOUND (G3).**

## Disclosure added the same day

The v2 structural sleeves of 22 Nov 2026 (SPEC, "v2 STRUCTURAL SLEEVES RESULT") had already tested, in other forms and on the same
2016-23 data, an FOMC rule (+41.9 bp, t 1.75), the turn of the month, Connors-style dip buying, option-expiry week and VIX gates;
none passed there. Today's G1 (turn of the month) and I3 (before the Fed) were therefore second looks at ideas already tried, with
the same outcome (I3 positive, unproven). This was not in view when those two were written down; it does not change any verdict.
