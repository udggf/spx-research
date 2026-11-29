# Long-history check of the two confirmed rules, 1994-2015 (written 24 Nov 2026, 19:42 AEST, BEFORE the data is downloaded or seen)

**Owner:** "Yes" (19:40 AEST) to the download asked for twice this evening: daily SPY prices and dividends 1993-2014 from Yahoo Finance,
fetched on train2. Reason given to the owner: the sizing arithmetic of this evening ("SPY always + a rule on top", borrowing, the
owner's "up to 50%") has only 2020 and 2022 as bad years; 2000-02 and 2008 are where doubling into a fall hurts most.

**This is a check, not a search.** Nothing is tuned. Two rules are run exactly as written. No new rule is added to the day's ledger
(17 rules, one found); the two runs are recorded here as checks of rules already counted.

## 1. Data
- **Download (train2, `~/mm/in/long_hist/`):** Yahoo Finance chart endpoint, SPY, daily, 1993-01-29 .. 2014-12-31, with dividend
  events. One request, about 5,500 rows, under 1 MB. No key, no personal data in the request.
- **Stitched series:** Yahoo 1993-2014 + the project's own daily file and SSGA dividends from 2015-01-02 on (already on train2:
  `spy_daily_to2023.csv`, `spy_dividends_to2023.csv`).
- **Period scored:** 1994-01-03 .. 2015-12-31 (22 years; 1993 is the 200-day warm-up). 2015 was only a warm-up year in every earlier
  test, so it has not been used for a decision.
- **Checks before any result is read:**
  1. the engine on the stitched series must reproduce Playbook B's 67 trades of 2016-23 (dates and returns) and G3's 1,616 nights
     (+0.038% a night, +82.0% compounded) exactly;
  2. data sanity for 1993-2014, reported: rows per year, days with open outside the day's low-high range, days with open equal to the
     previous close (a sign of a filled-in open), the seam at 31 Dec 2014 / 2 Jan 2015.

## 2. Rules (unchanged)
- **B, dip-buy in an uptrend:** 2-day RSI today + yesterday < 35 and adjusted close > SMA(200) -> buy at the close; sell at the first
  close above SMA(5); one position at a time; no stop. Engine: `playbook_F_below200_v1.py` definitions (`rsi`, `simulate`), forward
  total-return adjustment.
- **G3, overnight in an uptrend:** adjusted close > SMA(200) -> buy at the close, sell at the next open. For 1994-2015 the open is the
  daily file's open (no minute data).
- **Costs:** $0.009 a share round trip, as today. Shown again at $0.05 a share round trip, because spreads were wider before 2001
  (prices in sixteenths) and SPY traded at $45-$150. The $0.05 figure is a sensitivity line, not a second test.

## 3. What is reported and how it is read
- For each rule on 1994-2015: trades, winners, mean a trade, one-sided 95% bootstrap bound (10,000 resamples), mean without the 2 best,
  years positive among years with at least 5 trades, worst trade, compounded total, and the same by era:
  1994-99, 2000-02, 2003-07, 2008-09, 2010-15.
- **Reading, fixed now:** a rule "holds on the long history" if it meets today's four conditions on 1994-2015 (at least 30 trades;
  mean > 0 with the bound > 0; mean > 0 without the 2 best; two-thirds of such years positive). Otherwise it "does not hold", and
  its confirmation rests on 2016-26 alone.
- **The cleaner half:** both rules were published from this data (Connors' 2-day RSI book of 2008, built on about 1995-2007; the
  overnight-return papers of 2008 on 1993-2006). So 1994-2007 is the authors' own sample and proves little. **2008-2015 is after
  publication** and is reported separately with the same four conditions; it is the part that counts as evidence.
- **Sizing arithmetic (descriptive, as this evening):** SPY held all the time; both rules at 1 x and 2 x; SPY + dip-buy on top, SPY +
  overnight on top, SPY + both on top, each at full and at half size; borrowing at 0% and 6% a year on the part above 1 x; $0.0045
  a share on every share traded. Reported: a year, $10,000 end value, largest drop, worst year, and the drop inside 2000-02 and
  inside 2007-09 for every line. No margin calls are modelled.

## 4. Known limits, written before the run
- Yahoo's early opens and the opening / closing mechanics of the 1990s differ from today's auctions; G3 before about 2001 is
  indicative only. B uses closes only and is less exposed.
- Costs before 2001 are understated at $0.009 a share (hence the $0.05 line).
- No option data exists for these years in the project: nothing here says anything about calls.

## RESULT (24 Nov 2026, 19:45 AEST; run once on train2; `longhist_B_G3_1994_2015_v1.py`, outputs `longhist_out_v1\`)

**Download:** one request, 533,316 bytes, 5,522 daily rows 1993-01-29 .. 2014-12-31, 89 dividends (sum $44.81). Kept on train2 in
`~/mm/in/long_hist/`.

**Check 1, the engine reproduces 2016-23:** B 67 trades against the official 67, identical dates and returns. G3 1,616 nights, +0.038%
a night, +82.0% compounded. PASS.

**Check 2, data sanity:** no open outside the day's low-high range in any year; no zero volume. The open equals the previous close on
33 / 24 / 12 days in 1993 / 1994 / 1995 and on 0-10 days a year afterwards, so some early opens are filled in. Seam: 31 Dec 2014 close
205.54, 2 Jan 2015 open 206.38.

### B, dip-buy in an uptrend ($0.009 a share)
| Period | Trades | Winners | Mean a trade | Bound | Without 2 best | Years + | Worst | Compounded | Reading |
|---|---|---|---|---|---|---|---|---|---|
| 1994-2015 | 173 | 76.3% | +0.583% | +0.389% | +0.546% | 17 / 19 | -10.17% | +168.3% | **HOLDS** |
| 1994-2007 (authors' sample) | 117 | 78.6% | +0.682% | +0.494% | +0.628% | 12 / 12 | -3.77% | +119.4% | holds |
| 2008-2015 (after publication) | 56 | 71.4% | +0.378% | -0.071% | +0.281% | 5 / 7 | -10.17% | +22.3% | **DOES NOT HOLD** (bound below zero) |

- By era, mean a trade: 1994-99 +0.821% (65 trades), 2000-02 +1.028% (8), 2003-07 +0.413% (44), 2008-09 +1.550% (8), 2010-15 +0.183% (48,
  66.7% winners).
- Worst trade: bought 27 Jul 2011 at 130.60, sold 11 Aug 2011 at 117.33, 11 trading days, -10.17% (the August 2011 fall began above the
  200-day average). Three of 173 trades lost more than 3%. Years below zero: 2011 -5.9% (9 trades), 2014 -0.3% (8).
- About 7.9 trades a year; average hold 3.2 trading days, longest 11.
- At $0.05 a share: 1994-2015 +0.543% (bound +0.349%), still holds; 2008-2015 +0.349% (bound -0.099%), does not hold.

### G3, overnight in an uptrend ($0.009 a share, daily-file open)
| Period | Nights | Winners | Mean a night | Bound | Without 2 best | Years + | Worst | Compounded | Reading |
|---|---|---|---|---|---|---|---|---|---|
| 1994-2015 | 4,115 | 56.3% | +0.044% | +0.032% | +0.042% | 17 / 20 | -3.24% | +477.4% | **HOLDS** |
| 1994-2007 (authors' sample) | 2,664 | 57.6% | +0.056% | +0.042% | +0.054% | 12 / 13 | -3.24% | +328.3% | holds |
| 2008-2015 (after publication) | 1,451 | 53.8% | +0.022% | -0.000% | +0.018% | 5 / 7 | -2.68% | +34.8% | **DOES NOT HOLD** (bound at zero) |

- By era, mean a night: 1994-99 +0.079% (1,368 nights, +190.7% compounded), 2000-02 +0.042% (201), 2003-07 +0.029% (1,095), 2008-09
  +0.060% (155), 2010-15 +0.017% (1,296).
- **At $0.05 a share it fails in every period:** 1994-2015 +0.005% a night (bound -0.007%, 9 of 20 years); 2008-2015 -0.006%. The edge
  is thinner than the costs of the sixteenths era, and the 1994-99 figures rest on opens that are partly filled in.

### Sizing arithmetic, 1994-2015, borrowing at 6% a year ($10,000 at the start of 1994)
| Line | A year | Ends at | Largest drop | Worst year | Drop in 2000-02 | Drop in 2007-09 | 1994-2007 | 2008-15 | 2011 |
|---|---|---|---|---|---|---|---|---|---|
| SPY held all the time | +8.94% | $65,680 | 55.4% | -36.8% | 47.7% | 55.4% | +298.8% | +65.0% | +1.9% |
| Both rules, 1 x | +9.52% | $73,935 | 22.7% | -14.7% | 8.2% | 5.7% | +453.4% | +33.8% | -14.7% |
| Both rules, 2 x | +13.81% | $171,991 | 44.1% | -31.2% | 16.6% | 11.6% | +1,345.2% | +19.1% | -31.2% |
| SPY + dip-buy on top | +12.78% | $140,813 | 55.1% | -36.8% | 47.1% | 55.1% | +653.2% | +87.1% | -6.1% |
| SPY + dip-buy on top, half | +10.90% | $97,284 | 55.2% | -36.8% | 47.4% | 55.2% | +451.8% | +76.4% | -2.0% |
| SPY + overnight on top | +12.37% | $130,074 | 56.7% | -37.1% | 48.6% | 56.7% | +758.5% | +51.4% | -8.0% |
| SPY + overnight on top, half | +10.70% | $93,484 | 56.1% | -36.9% | 48.2% | 56.1% | +489.1% | +58.9% | -3.1% |
| SPY + both on top | +13.20% | $152,789 | 56.0% | -37.1% | 48.0% | 56.0% | +942.9% | +46.5% | -17.8% |
| SPY + both on top, half | +11.15% | $102,274 | 55.7% | -36.9% | 47.9% | 55.7% | +552.5% | +57.0% | -8.3% |

At 0% borrowing: both rules 2 x +19.05% a year ($462,836), SPY + overnight on top +17.49% ($346,136), SPY + both on top +18.41%
($411,163), SPY + dip-buy on top +13.46% ($160,609). The sub-period columns are compounded from the yearly figures.

### Reading (by the rule fixed in section 3)
1. **Both rules hold on the full 22 years, and neither holds on the after-publication half.** 2008-2015 is positive for both (B +0.378% a
   trade, G3 +0.022% a night) but about half the authors'-sample size, with the bound just under or at zero. The part that counts as
   evidence is weaker than the part the authors built the rules on.
2. **The "on top" lines did not deepen 2000-02 or 2008.** The rules stop buying below the 200-day average, so the largest drop of every
   "on top" line is SPY's own (55-57% against 55.4%). The worry that prompted this check is not supported.
3. **The rules' own bad year is 2011**, not a bear market: a sharp fall that began above the average. Both rules 1 x -14.7% and 2 x -31.2%
   in a year SPY made +1.9%; one dip-buy trade lost 10.17%.
4. **Since 2008 the rules at normal size have earned less than holding SPY** (+33.8% against +65.0% in 2008-15; also 2016-23 and
   2024-26), with far smaller drops (22.7% against 55.4% over the 22 years). Their lead over the whole 22 years comes from 1994-2007.
5. **Of the "on top" lines only the dip-buy beat SPY after publication** (+87.1% / +76.4% against +65.0% in 2008-15). Adding the
   overnight rule on top gave less than SPY alone there (+51.4%, +46.5%) once borrowing at 6% is charged.
6. **G3 does not survive wider costs**, and 1994-99 (most of its total) is indicative only (opens, costs). B is less exposed: closes
   only, and it holds at $0.05 a share on the full period.

No rule was changed and nothing is added to the ledger. Descriptive sizing on data now used; no margin calls modelled; not advice.
