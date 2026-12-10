**Short answer.** Twenty is not too few. N6 had 20 inputs but 898 fitted columns, all from one source: SPY's own last few minutes. More inputs never helped in your record. N6 lacked three things: any input saying how big today is, information that is not SPY's own bars, and a form with almost nothing fitted. My set is 24 inputs, 13 of them new information, feeding 7 fixed votes and one fitted direction number. It can only be confirmed forward, and I expect its ranking power to be small.

## 1. Is 20 too few?

No. What failed is the number of fitted numbers per independent day, not the number of inputs.

- **N6:** 20 inputs became 898 columns. Before the penalty fix the audit measured about 181 free parameters on 506 days. The fix shrank predictions to about 1 unit against outcomes of 9 to 14.
- **N2 tree, 112 columns:** +107 on seen days, +7.5 held out.
- **v3 tree, 34 inputs:** −1.5% a trade. Trees on 69 to 337 raw bodies and wicks gave out-of-fold R² about zero.
- **Scorecards on 46, then 127 factors:** a 2–3 bp lean, and fitted weights did worse than equal votes.
- **Stage 2's 14 inputs:** could not be fitted at all.

A rule of thumb explains all five. Let S = (correlation of score with outcome)² × independent observations. With p fitted numbers, about √(S ÷ (S + p)) of any true ranking survives out of sample.

- N6's correlation in its best sample was about 0.03 (my estimate from the gate's ranking table). I count about 8 independent observations a day.
- On the 2019–2020 fit block S is about 4. With 181 parameters, about 14% of a true ranking survives.
- On all of Nov 2018–2025 S is about 10. Ten fitted numbers keep 70%; 100 keep 30%.

Unfitted inputs are not free either. An equal-vote score of n votes, m of them carrying signal, has correlation proportional to m ÷ √n. Going from 10 votes to 20 with the same 5 good ones loses 30%.

The owner is right on one point: N6 was short of kinds of information. Stage 2 was dropped, so the frozen model had no regime, positioning, option or other-market input.

## 2. The input set (24)

Conventions:
- **Decisions:** every 30 minutes, 10:00 to 15:00. Going forward, use the 7 snapshot times so the option input exists at every decision.
- **Outcome:** SPY's 60-minute forward return, one signed number.
- **r(a→b):** SPY log return. C₋₁ is the prior close. Daily inputs are the prior day's.
- **usual[x]:** median of x at the same clock time over the prior 20 sessions.
- **u-scale:** x ÷ usual[abs x], clipped at ±3, divided by 3.
- **q-scale:** ln(x ÷ usual[x]), clipped at ±1.5.
- **Long rank:** percentile within the prior 750 sessions.
- Every threshold is fixed as written. None is searched.

**R. Size and regime (8). No direction.**

| ID | Definition | Data, history | Why it should hold across regimes |
|---|---|---|---|
| R1 | q of the sum of absolute 1-minute returns, 09:30 to t | SPY 1m, 2016+ | N6 divided this away. Size persists within a day: next-hour size against last-hour movement, rank correlation 0.51 / 0.39 |
| R2 | q of (high − low) over t−30..t | SPY 1m, 2016+ | The same at the hold's own length. Replaces c_range_exp3, s_bw5_r |
| R3 | q of volume over t−30..t | SPY 1m, 2016+ | N6's volume input at 30 minutes; it was already scaled against the same clock time |
| R4 NEW | ln(VIX₋₁ ÷ 20) | Cboe daily | An absolute level means the same every year. It ranks the size of later moves (0.44 / 0.35) |
| R5 NEW | ln(VIX₋₁ ÷ VIX3M₋₁) | Cboe daily, from 2009 | A ratio, free of level. No direction value in your tests: size only |
| R6 NEW | Same-day at-the-money straddle mid at t ÷ SPY, ÷ usual[abs r(t→15:55)] | Same-day quotes 2016–2023, expiry days only; chain Nov 2025–Oct 2026; forward snapshots | The market's own forecast of the rest of the day; close to your big-day flag (+0.46). Before Nov 2022 it exists one to three days a week |
| R7 NEW | Minutes to the next FOMC, CPI, jobs or ISM release today; minutes since the last | Public calendar | Scheduled, so regime-free. Direction after releases lost as options (−3.9%, −17.7%): size and standing aside only |
| R8 | sign(C₋₁ − 200-day mean); C₋₁ ÷ 252-day high − 1 | SPY daily | Absolute and slow. Overnight hold passed only above the 200-day; strong moves below it keep going (lean). Replaces s_htf_raw |

**D. Direction from SPY's own path (6).**

| ID | Definition | Data, history | Why it should hold across regimes |
|---|---|---|---|
| D1 | x = r(C₋₁→t) ÷ (σ√f). σ = min(VIX₋₁, 1.15 × RV20) ÷ 100 ÷ √252. f = usual share of a day's variance elapsed by t (250 sessions). Vote sign(x) if abs x ≥ 0.75 | SPY 1m, VIX; 2016+ | "Large" is measured against what the market expected for today. With low gamma 55.8% on 1,921 calls (T01); with overnight agreement 54.1% on 1,746 (T04) |
| D2 | Share of minutes since 09:30 with abs x ≥ 0.75, signed by x. Vote if ≥ 0.5 | same | Same scale. Never tested on SPY (C51) |
| D3 | Vote sign(x) if r(C₋₁→10:00) has the same sign and abs x ≥ 0.75; from 13:30 | same | The T04 read, as tested |
| D4 | u of r(t−5→t), times max(0, q of volume t−5..t) | SPY 1m, 2016+ | What N6 was ("a plain 5-minute push on above-normal volume", +12.3c before cost), as one number on a slow scale. Replaces c_body5m, m_slp5 |
| D5 | (Sum of squared up 5-minute returns − down) ÷ total, over t−60..t | SPY 1m, 2016+ | Bounded by construction. Passed one screen cell (+10.8 points), then missed |
| D6 | u of (SPY − session VWAP), usual taken on the absolute gap at that minute | SPY 1m, 2016+ | Replaces three band positions and two copies. Used only as a fade when gamma is high |

**G. Dealer positioning (3, all NEW).**

| ID | Definition | Data, history | Why it should hold across regimes |
|---|---|---|---|
| G1 | g = GEX₋₁ ÷ 20-day mean dollar volume. Low-gamma switch on if g ≤ its 126-day median (the tested form). Long rank of g for size | SqueezeMetrics daily, 2016+ | It is the regime variable by mechanism: hedging damps moves when dealers are long gamma, feeds them when short. Alone it gives 0.50 for direction; as a switch on D1 it gave the lead |
| G2 | Net gamma per 1% move from yesterday's OI at today's spot (calls +, puts −), ÷ dollar volume; share expiring within one day | SPX OI 2016–2022; forward chains; nothing 2023–Nov 2026 | Same mechanism, plus whether hedging sits in today's expiry. Sign convention unverified once same-day options dominate |
| G3 | Rank of DIX₋₁ in its last 250 values; long vote in the top fifth | SqueezeMetrics daily | Not a function of SPY's bars. Open-to-close long LEAN, then HOLDS; failed alone as an option entry |

**F. Option flow (1, NEW).**

| ID | Definition | Data, history | Why it should hold across regimes |
|---|---|---|---|
| F1 | (Call premium at ask − at bid − put at ask + put at bid) ÷ total, last 30 minutes, mean of SPY and QQQ, minus usual. Vote from 14:00, in its top or bottom fifth | 5-minute aggregates 2015–2023; forward trade prints; nothing 2024–Nov 2026 | A ratio, free of level. +0.015 to +0.02 AUC for direction into the close, not the next hour (T36) |

**X. Other markets (4, all NEW, from Nov 2018).**

| ID | Definition | Data | Why it should hold across regimes |
|---|---|---|---|
| X1 | How many of QQQ, IWM, DIA, XLK, XLF, XLE, SMH have a 30-minute return with SPY's sign | moomoo 1m | Counts agreement, not size. Used only to cancel D4 (the owner's confirm-or-cancel) |
| X2 | Mean of u(QQQ − SPY), u(IWM − SPY), u(SMH − SPY) over 30 minutes; vote beyond ±1/3 | moomoo 1m | Relative moves cancel the market's own scale. Weak record: 1 LEAN in 36; big-tech lead reversed in 2025 |
| X3 | u of (HYG 60-minute return − slope × SPY's); u of TLT 30-minute return | moomoo 1m | Stress can show here first. No direction value in your tests: size only |
| X4 | u of (VXX 30-minute return − slope × SPY's), slope from 20 sessions | moomoo 1m | Every-day stand-in for option fear beyond the move. "Could not tell" in your tests: size only |

**K. Clock (2).**

| ID | Definition | Why |
|---|---|---|
| K1 | Bucket: 10:00–11:00, 11:00–13:30, 13:30–15:00, after 15:00 | Sets "usual" and lets size differ by bucket. Not a direction input |
| K2 NEW | Monthly-expiry week Wed–Fri; same-day-expiry-exists flag | Marks concentrated gamma; lets the 0DTE change be checked inside the history |

**How they are used.**

Direction D is the plain mean of seven fixed votes:
1. Mean of D1, D2, D3, only when the low-gamma switch is on.
2. sign(D4) when it agrees with sign(x) and at least 4 of 7 in X1 agree.
3. sign(D5) beyond ±0.3.
4. −sign(D6) when abs D6 ≥ 2/3 and the switch is off.
5. F1.
6. X2.
7. G3.

Size is a fitted model: ln of the absolute 60-minute return on R1–R8, the long rank of g, G2's short-dated share, X3, X4, K1 and K2.

Expected cents = k × D × predicted size, where k is the one fitted direction number. Trade when expected cents reach twice the all-in cost. If the owner wants no yes/no cut-offs, use each clipped value in place of its vote; the fitted count stays the same.

**N6's 20.**
- **Kept on the new scale (7):** c_body5m and m_slp5 (D4), m_b15_pos (D6), c_range_exp3 (R2), s_vol_tod5m (R3), s_frac_day (K1), s_htf_raw (R8).
- **Dropped (13):** c_body_persist3, c_wick_asym, c_up_prog15, c_dn_prog15, c_mid_min4, c_mid_max4, m_b1_pos, m_b5_pos, m_accel3_10, m_rsi6_5m, s_bw5_r, s_dist_sup15, s_dist_res15.
- **Why:**
  - One-minute shapes are tick noise in calm markets (2017 had 7.6% flat minutes).
  - Wicks failed 9 of 9 and as a learned model.
  - Fake levels (+0.08 R) beat real ones (0.00 R).
  - The rest are copies of one band position.

**Left out though free:**
- Levels, pivots, touch counts and value area.
- Candle patterns, RSI, MACD and EMA pullbacks (cycle 31: no carry-over).
- Turn of month and day of week.
- Skew (no pass twice).
- Walls and flip distance.
- ES overnight (no forward feed in your list).

## 3. Presentation

| Scale | Use it for | Why |
|---|---|---|
| Usual units (same clock time, 20 sessions), clipped | Every move, range and volume | An abnormal day reads as a large number; clock-aware; bounded, so ten days cannot set the weights |
| Absolute level or long rank (750 sessions) | Regime inputs: VIX, gamma | "Calm" must mean the same in 2017 and 2026 |
| Cents | Only the last step, against cost | Cost is in cents |
| Last-20-bar range (N6) | Nothing | Divides the day's scale away |
| Short rolling percentile (60 sessions) | Nothing | The top 2% of a dead quarter is a small move |

- **Windows** are tied to the hold: 30 and 60 minutes, since the open, since the prior close. Nothing under 5 minutes.
- **Interactions** are explicit products of bounded inputs, written before fitting. There are three here: day move × low gamma, push × agreement × breadth, stretch × high gamma. N6's 30 pairs cost 800-odd columns; these cost none.
- **Summaries, not sequences.** Encoders failed twice, and the sample is about 2,000 days.
- **Size and direction apart.** Size is predictable and can be fitted; direction cannot.
- **One signed outcome** over a fixed horizon. Not target-and-stop outcomes, and not the higher of two fitted models.
- **Entry** on expected cents against cost, not a daily quota.

What most likely made N6 regime-dependent, in order:
1. Scaling by the last 20 one-minute ranges. A push on a dead day and on a crash day read the same.
2. Regime inputs were moved to stage 2, then stage 2 was dropped.
3. Outcome in volatility units, cost in cents, entry by 60-session rank. It traded as often in calm markets, when the same score was worth far fewer cents.
4. One-minute candle shapes, which in calm markets are mostly the one-cent tick.
5. Direction from the higher of two separately fitted models.
6. Knots and standardisation fixed on a fit block dominated by 2020.

## 4. Honest testing

| Inputs | Clean judge |
|---|---|
| R1–R5, R7, R8, D1–D6, G1, G3, K | Forward, plus 2021. Jan 2016–Oct 2018 is a check only |
| R6 | 2021 (about 150 expiry days); forward at snapshot times |
| G2 | One pre-registered read on 2016–2022: clean for the input (nobody has looked), not for the years. After 2022: forward only |
| F1 | 2021. The forward version uses different source data with no overlap: forward only |
| X1–X4 | 2021; forward. No other unseen history exists |

- **Pre-Nov-2018 SPY** is clean only for fitted chart models. It is not clean for these votes: your 8 and 9 Dec batches already judged factors on 2017–18 (T01 "FAIL on the 2017 floor"). Read it once, as a check. If you still want the N6 closure read, pre-register both before opening it. The 7.6% flat minutes in 2017 mean the coarse-tick check will probably fail for N6's one-minute inputs.
- **Calendar 2021** is the only untouched year in which all 24 inputs exist.

Steps:
1. **Size model now**, walk-forward on seen years. Bar: out-of-fold rank correlation of predicted with realised size at least 0.40 in every year. This spends no clean data.
2. **Fit k** on Nov 2018–2020 and 2022–2026. Those years are spent as judges, not as fit data.
3. **Freeze** and record forward.
4. **Read 2021 once**, after at least 125 forward sessions and only if the forward correlation is not negative.

The pre-registered statistic pools 2021 with the forward record. It is the correlation of k × D × size with the 60-minute outcome minus its same-clock mean (your 2–3 bp upward lean is not skill). The test is weekly sign flips, one-sided 0.025.

Power, at about 4 independent observations a day:

| True correlation | 2021 + 1 forward year | 2021 + 2 forward years |
|---|---|---|
| 0.05 | 61% | 78% |
| 0.035 | 35% | 48% |
| 0.025 | 20% | 28% |

N6 showed about 0.03 at its best and about zero in the clean year. The new information must roughly double that to be confirmable in two years.

What the honest sample supports:
- **Fitted direction numbers:** 1, at most 3. On the design years S is about 6, so 1 keeps 93% of the ranking, 3 keep 82%, 10 keep 62%.
- **Direction votes:** 7 here, and no more than 10.
- **Fitted size inputs:** 15 is safe.
- **Judged hypotheses:** one. The same score without the new-information votes can be shown beside it, not gated.

Forward only, plainly:
- G2 after 2022.
- F1 from trade prints.
- R6 at times other than the snapshots.
- Walls, flip distance, charm flow and dealer inventory. These are not in the model; record them.

Every vote here has been tested alone in your files, and none beat 56%. I expect the combined correlation to be 0.02 to 0.04. This form cannot memorise, trades only when size is there, and can be judged. It does not change my earlier bottom line on N6.