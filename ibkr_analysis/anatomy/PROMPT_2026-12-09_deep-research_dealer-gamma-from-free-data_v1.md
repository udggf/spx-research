# Deep research prompt: estimating dealer gamma for SPY / SPX from free public data, daily and intraday (v1, 9 Dec 2026)

Paste everything below into a deep research tool.

---

## Who this is for and why
I research intraday direction in SPY to buy same-day and next-day options. Across about 40 tested ideas on 2016-2023 minute data,
the only input that showed a lean on both halves of my years is the options dealers' gamma state: on days when a published daily
dealer-gamma estimate (SqueezeMetrics GEX, the previous day's value, compared with its own 6-month median) is low, a move away from
yesterday's close larger than expected volatility kept going over the next hour 55.9% of the time against 51.8% for "always up";
on high-gamma days, falls continued only about 46% of the time. That estimate is one number per day from an outside source, built
on assumptions I cannot see. I want to build my own, better measure from data I can get for free, ideally one that updates during
the day.

## What I need
1. **Methods.** Every published or well-documented method to estimate options dealers' (market makers') net gamma exposure for the S&P
   500 complex (SPX, SPY, ES options) from public data: open interest by strike and expiry, daily or intraday option volume, option
   quotes and implied volatility, trade prints with buyer / seller side. For each method give: the exact formula (including the sign
   convention: which side dealers are assumed to hold, and how calls and puts are treated), the inputs, how often it can be updated,
   and its known weaknesses (for example the assumption that customers buy puts and sell calls).
2. **Same-day options.** Since 2022 most SPX volume is same-day expiry, and open interest is only published once a day, before those
   positions exist. What methods estimate intraday gamma from same-day option volume and trade direction, and with what evidence
   (for example work by Adams, Dim, Eraker, Fontaine, Ornthanalai & Vilkov on 0DTE options; Amaya, Garcia-Ares, Pearson & Vasquez for
   Cboe; Baltussen, Da, Lammers & Martens; Barbon & Buraschi; Dim, Eraker & Vilkov)? Which of their measures could be rebuilt from free
   data, and which need dealer-level data?
3. **Validation.** Evidence that a given estimate actually tracks dealers' real positions (comparisons with regulator or exchange data
   on market-maker inventories, for example Cboe Open-Close or Dutch / European regulator data) and evidence that it predicts
   intraday return autocorrelation, momentum or reversal out of sample. Effect sizes, samples, years, and whether the effect weakened
   after 2020-2022.
4. **Free data sources.** Where daily open interest by strike for SPY and SPX can be had for free (exchange or OCC files, broker APIs,
   public archives), how far back it goes, and its known gaps. Same for intraday option volume with trade side.
5. **Practical traps.** Known reasons home-made gamma estimates disagree with each other and with vendors (SpotGamma, SqueezeMetrics,
   others): strike range, expiry weighting, index vs ETF options, dividends, the sign assumption, scaling by price or dollar volume.

## What to return
A list of methods (at least 8), each with formula, inputs, update frequency, free data source, evidence (author, title, year, link,
sample, effect size, out-of-sample or not), and an evidence rating (strong / moderate / weak / anecdotal). Then a short section on
which one or two methods you would expect to beat a single daily vendor number for predicting next-hour continuation in SPY, and why,
with the evidence. Mark clearly where something has no data behind it. No trading advice; facts and sources only.
