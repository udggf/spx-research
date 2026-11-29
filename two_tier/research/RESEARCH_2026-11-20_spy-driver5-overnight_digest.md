# Digest: SPY direction driver 5 - overnight trading and global markets (Claude deep-research workflow, 20 Nov 2026)

Run: workflow wf_1bffc230-ae7 (23 sources fetched, 25 claims verified by 3-vote adversarial check, 20 confirmed, 5 killed).
Raw result: RESEARCH_2026-11-20_spy-driver5-overnight_claude-deepresearch.json (same folder).

## Headline
Overnight trading mostly EXPLAINS SPY, it does not PREDICT it. ES and SPY move one-for-one from 1 minute up (corr 0.98 at
1 min, 2011; the median ES-SPY arbitrage lasted 7 ms), so any futures lead is a colocation game. The famous 2-3 am ET
"overnight drift" (Boyarchenko-Larsen-Whelan, ~3.7%/yr in ES 1998-2020) lost money after costs (Sharpe 1.1 gross, -0.5 net)
and has averaged ~0 since 2021 (authors' own July 2026 NY Fed post; includes 2024-25). Asia and Europe were NOT shown to lead
the US open (all three FTSE / S&P lead-lag claims were killed 0-3 / 1-2). The best short-horizon predictor sits inside the
US session: the prior close -> 15:30 return predicts the last half hour.

## Confirmed claims (vote 3-0 unless noted)
| Claim | Source | Note for us |
|---|---|---|
| Overnight 2-3 am drift: Sharpe 1.1 gross / -0.5 net (1998-2020); ~0 since 2021 | NY Fed SR 917 Table IX; Liberty Street July 2026 | Dead. Chart averages, no SE for post-2021 |
| Overnight share of the premium ~60% (CRSP VW 1993-2013, open = 09:30-10:00 VWAP); QQQ 1999-2006 overnight +23.7%/yr vs intraday -23.3% | Lou-Polk-Skouras JFE 2019; Kelly-Clark 2011 | Explains; old samples; open definitions differ |
| Smoothed past overnight returns forecast lower NEXT-QUARTER SPY returns (OOS R2 16.5%, 2000-2023) | Lou-Polk-Skouras DP961 2026 (unpublished) | Quarterly only; not our horizons |
| Predictive part of overnight returns sits in US 7-10 am, not the Asian/European sessions (quarterly test) | DP961 | Against "Europe leads the US open" |
| GHLZ first half hour -> last half hour, SPY 1993-2013, "significant" | Gao-Han-Li-Zhou JFE 2018 | **Ours D1 (2018-23): FAIL.** Baltussen: r_ONFH alone has NEGATIVE out-of-sample R2 (-1.71%) to 2020 |
| Prior close -> 15:30 (r_ROD) predicts last 30 min: pooled equity futures beta 4.18, t 7.29, OOS R2 2.88%; sign rule Sharpe 1.73 gross, hit 0.55, ~2.7 bp/day gross (1974-May 2020) | Baltussen-Da-Lammers-Martens JFE 2021 | ~2.7 bp gross vs 1-2 bp costs: little left on one instrument |
| Only on negative dealer gamma days (coef 6.63, t 4.78) vs ~0 (t 1.03) when gamma >= 0 | same | **Ours D3 (short-gamma days, 15:30 sign rule, 2018-23): FAIL** |
| SPY noise-band breakout 19.6%/yr net 2007-Apr 2024 (in-sample, own backtest) | Zarattini-Aziz-Barbon SFI 24-97 | **Ours: MES version failed its 2024-25 holdout (19 Nov)** |

## Not settled (no verified claim)
Gap fill vs continuation; 1-hour and 5-day horizons; whether European/Asian moves predict the US day after removing
co-movement. Only blog sources on gaps.

## Testability on OUR data
- Both rules offered (r_ROD last half hour with gamma split; original GHLZ) overlap our D1 / D3 tests (2018-23, FAIL) and
  propose June 2020-2025, which includes our spent 2024-25 lock. **Forward only.** At ~2-3 bp/day gross the research itself
  says 1-2 bp costs take most of it and t = 2 needs ~350-1,100 days.
- Open, untested by us and not settled by the literature: gap fill vs continuation (our D5 gap-fade at 0.3% failed in
  batch 1, so only a different, pre-registered question would be new), and Europe -> US-day direction at daily horizon.
