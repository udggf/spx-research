# PREREG 2026-12-12 (~06:55 UTC) - w15 price-band candidates for the FRESH WEEK 19-25 Dec (owner: "sure, we just have the XRP one now"), v1

Written before any 19-25 Dec recording exists. Source: per-coin 5c band map (12 Dec; development data = PMData days, OOS = Zenodo Aug + 11 Dec; 20 cells, OOS 2-11 fills each).
## Live now: w15 v1.5 (since 12 Dec 06:40:43 UTC) = v1.3 + XRP only when ask <= 0.65 (DECISION_2026-12-12_w15-v15-xrp-cap_v1.md). It is the BASELINE here.
## Candidates (each = v1.5 with one change; nothing else changes)
- C1 "skip 60-65 on all coins": no entry when 0.60 < ask <= 0.65 (development: every coin negative there, 137 fills; OOS +1.7c (6) BTC, +36.8c (8) ETH - not confirmed).
- C2 "XRP 55-60 only": XRP only when ask <= 0.60 (development XRP 55-60 +12.9c (30), OOS +5.8c (11); XRP 60-65 -17.2c (22) development).
## Data / test (once)
Our ct-bookstream recordings 19-25 Dec (7 full UTC days; 19 Dec at the 100 ms taker hold), the same simulator as the judge (`iw15_imp6_origin_v1.py`, IW15_ORIGIN=market,
LAT 0.20 from 18 Dec on), model = the live w15 model of that week, the live E2 guard applied (step 3 addendum 7), fees 0.05 BTC / 0.01 others.
## Reading (fixed now)
A candidate replaces v1.5 only if its paired day-clustered difference vs v1.5 (c/share, same days) has lower 95% > 0 AND its own day-block lower 95% > 0.
Two candidates -> Bonferroni (97.5%). Otherwise v1.5 stays. Also reported per coin x 5c band (descriptive; no further band chosen from it).

## AMENDMENT 1 (13 Dec ~22:45 UTC, before any 19-25 Dec data exists): the live bot changed on 13 Dec (owner)
Live w15 since 13 Dec 06:40:42Z = v1.5 with XRP and SOL orders OFF (A_HI_COIN = {XRP: 0, SOL: 0}; BTC + ETH only), daily cap $400. The fresh-week BASELINE is therefore
"dip rule, BTC + ETH, asks 0.55-0.80". C2 (XRP <= 0.60) becomes a question about re-adding XRP: it is judged against "no XRP" (XRP 55-60 fills must have day-block lower 95% > 0).
C1 (skip 60-65) is judged on BTC + ETH. Also reported, not judged: SOL and XRP at all bands (should they come back), P2 and P6 of improvement 13.
The 19 Dec judge (13-17 Dec) is unchanged (four coins, as pre-registered); its BTC + ETH subset is reported beside it as description.

## AMENDMENT 2 (13 Dec ~22:50 UTC, before any 19-25 Dec data exists): w15 v1.6 staged (owner, 14 Dec)
Once restarted, live w15 = BTC + ETH dip rule with no entry at ask >= 0.65 after second 300. Fresh-week comparison (paper, same simulator, once): v1.6 against the same rule
WITHOUT the cut. The cut is kept only if (uncut cell: ask >= 0.65 and s > 300) has a day-block upper 95% of c/share below the kept trades' mean, i.e. it is clearly worse;
otherwise the cut is reported as "not shown" and the owner decides. The 5m ask < 0.54 cap is judged the same way on the 5m paper decision records of 19-25 Dec.

## Amendment 3 (14 Dec 2026, before the fresh week): two more candidates from RESULT_2026-12-14_m5-missing-price-fallback-and-e2-cap-rescore_v1.md

- E2 "limit = cap + 3c": on E2-model rows of 19-25 Dec, the order walks the logged ask levels up to cap + 3c at $4, minimum 5 shares. Gate on the trades the live cap does not take: window-clustered t >= 2, positive on at least 5 of the 7 days, >= 100 trades filling 5+ shares. Named secondaries, reported not gated: Up vs Down; asks 1c / 2c / 3c above the cap.
- 5m, windows with no VWAP35: Binance-only chance (p_n2) at a 3c margin under the v3.2 caps, paper only. Gate: >= 60 trades, mean > 0 with clustered t >= 2.
Judged once, with the other fresh-week candidates. Any live change is the owner's switch.

## Amendment 4 (14 Dec 2026, before the fresh week): 5m splits to report, from the owner's questions

- 5m, v3.2 trades of 19-25 Dec split by whether the Binance-only model (p_n2) is on the same side as the order. Lead: 4 of the 5 live XRP losers had it on the other side; on the used paper record 11-14 Dec the other-side trades did better (+17.8c on 42 against +3.8c on 89 same side with edge >= 3c), so no rule was made. Reported per coin, not gated; a rule is proposed only if the other-side trades are negative with clustered t <= -2 on at least 40 trades.
- 5m, BTC + ETH against SOL + XRP under v3.2 (used record: +13.9c on 100 against +1.5c on 62; live XRP 0 of 5). Reported per coin.

## Amendment 5 (14 Dec 2026, before the fresh week): 5m late jump, reported not gated
5m signals of 19-25 Dec split by z = our-side Binance move from second t0-6 to t0-5, divided by the 30-minute standard deviation scaled to 5 minutes: z <= -0.2 against the rest (`crypto_m5/PREREG_2026-12-14_m5-late-jump-and-engulfing_v1.md`). Also with / against the 4-hour move.

## Amendment 6 (14 Dec 2026, before the fresh week): 5m price caps
On the 19-25 Dec 5m paper decisions (BTC + ETH, R1 v3, margin 3c, real asks, every window recorded whether or not the bot is paused):
- **K60:** ask <= 0.60 (the cap before 14 Dec) against the caps of 14 Dec (BTC < 0.54, ETH < 0.50). K60 replaces them if it has >= 100 trades, >= +2c a share with window-clustered one-sided p <= 0.05, and more total dollars at $4 a trade than the 14 Dec caps.
- Reported: K60 for BTC alone and ETH alone; no cap at all.

## Amendment 7 (14 Dec 2026, before the fresh week): w15 band snap-back, reported not gated
w15 bets and paper signals of 19-25 Dec split by "snap" of `crypto_w15/PREREG_2026-12-14_w15-entry-quality_v1.md` (one of the last three 1m candles closed beyond the 20/2 band on our side and the price is now back inside) against the rest, and by distance ahead below / above 4.2 bp.

## Amendment 8 (14 Dec 2026, before the fresh week): w15 small BTC leads, and luck-free scoring
- **C2:** w15 takes no BTC bet when BTC is less than 8 bp ahead of the 60 s start average at the decision second. Judged on w15 bets and paper signals of 19-25 Dec at real asks. C2 passes if the bets it removes (>= 40) average below 0c luck-free with the window-clustered upper 90% bound below +2c, AND their plain result is below 0. Found on live 12-14 Dec and the Oct-Nov calibration; the simulated bets do not support it.
- Every fresh-week table (w15, 5m, E2) also prints the luck-free result of `crypto_w15/gemini_checks_v1.py` beside the plain one. The plain result stays the judge except where written.

## Note to amendment 8 (14 Dec 2026, before the fresh week)
C2 failed a larger check on Oct - 15 Nov prints (difference +0.4c, t 0.1). It stays in the fresh week as a reported split only; it can no longer pass into a rule from that week alone. The luck-free column is printed for ETH and the pre-open bots, not used for w15 on BTC.

## Amendment 9 (14 Dec 2026, before the fresh week): E2's limit at today's true fee
**FEE-MIN:** E2 also bets when its chance is at least the ask + the true fee (0.05 p(1-p) BTC, 0.01 others) + 3c, up to 60c, at the smallest order (5 shares); bets inside the old limit as now. From `crypto_e2/PREREG_2026-12-14_e2-deep-analysis-and-limit_v1.md`. Judged on E2's logged decisions of 19-25 Dec, BTC ETH SOL, real asks, first-level size >= 5 shares.
Passes if the extra bets number >= 60, average >= +1c, and the total is above NOW's. The week alone is small (about 70 extra bets, error about 6c), so it confirms the two earlier periods and cannot stand by itself. BNB and DOGE reported apart.
