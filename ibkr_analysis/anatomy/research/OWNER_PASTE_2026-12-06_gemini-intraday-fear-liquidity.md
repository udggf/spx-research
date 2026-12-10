# Owner paste, 6 Dec 2026 (~23:10 AEST): Gemini Deep Research answer to Claude's prompt "fear-driven intraday selling, 5-30 minutes to next morning"

Summary in our words (the full text was pasted in chat; the papers are cited by name below):
- Plain intraday dip-buying on 5-30 minute drops does not survive costs; profit depends on conditioning: liquidity-driven versus news-driven selling, breadth
  collapse (co-jumps), dealer gamma. Single-asset / no-news drops revert within 1-60 minutes; index-wide drops with news or negative gamma tend to continue
  into the close and revert overnight or at the next open.
- Cited: Rif & Utz 2021 (1-minute crash reversals, Nasdaq-100); Xiao, Yin & Zhao 2020 (15-minute ETF jumps: no-news jumps reverse within 60 minutes,
  unscheduled-news jumps continue); Lobao & Costa 2019 and Choi & Jayaraman 2009 (extreme daily drops: reversal mostly gone at quote midpoints); Gao et al.
  2018 and Baltussen et al. 2021 (index intraday momentum into the last half-hour); Soebhag, Baltussen & Da 2024 (single-stock end-of-day reversal);
  Brogaard et al. 2018 (HFTs supply liquidity in single-stock extremes, demand it in co-jumps); Easley et al. 2012 (VPIN); Nagel 2012 (liquidity-provision
  returns scale with VIX); Hendershott & Menkveld 2014; Kirilenko et al. 2017; Barbon et al. 2021 (LETF vs option-hedging close flows); Barbon & Buraschi 2020
  (gamma fragility); Adams et al. 2026, Amaya et al. 2025/26, Brogaard, Han & Won 2024/26 (0DTE effects); Almeida et al. 2024 (0DTE pricing kernel);
  Muravyev 2016, Muravyev & Ni 2020 (option returns positive intraday, negative overnight); Beckmeyer et al. 2023, Bryzgalova et al. 2023 (retail 0DTE costs);
  Lou, Polk & Skouras 2019; Bogousslavsky 2021.
- Its ranked signals for SPY / SPX 2024-2026: (1) late-day selloff -> buy at the close, sell at the next open; (2) fade scheduled-macro overreactions with
  positive dealer gamma and VIX > 18; (3) no-news 15-minute air pocket with contained breadth; (4) sell 1DTE put spreads into late-day IV spikes; (5) mega-cap
  loser basket hedged with SPY, 15:30-16:00.

Claim status (Claude, 6 Dec 2026):
- Consistent with our own results: unconditional intraday dip-buying under cost (cycle 24: +3 to +12 cents vs 6-7 cents cost); option buyers pay overnight
  (greek check); same-day option costs dominate. These match; not re-tested.
- Signal 1: TESTABLE NOW (SPY minutes 2016-2025, SPX quotes 2022-2025): `PREREG_2026-12-06_late-selloff-overnight_v1.md`.
- Signal 2: partly testable (macro calendar 2021+ only, GEX daily file held); our release-day test showed FOLLOWING the move loses (-3.9%); the fade is untested.
- Signal 3: NOT TESTABLE with data held (needs a real-time news feed and intraday breadth); cycle 24 is the nearest test (under cost).
- Signal 4: EXCLUDED by the owner's rules (no option selling).
- Signal 5: OUT OF SCOPE (single stocks hedged with SPY, not options).
- Numbers quoted for papers (effect sizes, citation counts, practitioner studies 2021-2026, "Adams et al. 2026 R&R RFS") are UNVERIFIED here; the paste flags
  several practitioner claims itself. The referenced video was not watched.
