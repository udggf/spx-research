# BRIEF for Fable 5.2 (max effort): the live two-stage crypto model and whether an M3 third stage adds profit (written 9 Dec 2026; send on 22 Dec after the TWAP-Rev counted read, ONLY on the owner's word that day)

Owner, 9 Dec 2026: asked whether to have Fable 5.2 at max effort review "our two-stage model for cryptocurrency, and check if there's any
improvement with the M3 third stage at all"; agreed to wait for the forward data and to have this brief ready ("Uh, sure").

## How to send (train2; never print or copy ~/.anthropic_key)
1. Fill the numbers marked [FILL] below from the 14 Dec forward read and the 22 Dec TWAP-Rev read (their RESULT sections), then save the
   prompt part (from "PROMPT" to the end) as ~/fable/attach/crypto_m3_review_prompt.txt.
2. Copy the attachments listed below into ~/fable/attach/ (each <= 400 KB; strip any line holding a key, token, webhook or wallet secret;
   the public funder address may stay).
3. Estimate first: `~/fable/venv/bin/python ~/fable/ask_fable.py crypto_m3_review --effort max --estimate --file ... < prompt.txt`
   Expected about $6 a part, at most 3 parts (<= ~$18); the ledger had $105.85 of the $199 cap left on 9 Dec. Tell the owner the estimate.
4. Send on the owner's go. Save the reply to fable_out/FABLE_2026-12-22_crypto-two-stage-m3-review.md and answer each point in a
   REVIEW_RESPONSE file before any change. No live change from the review alone: the owner decides; Claude never touches the live switches.

## Attachments
- newrule_paper.py (live pilot v1.15: S1-base + M2 order models; M3 v1 = p4 and M3 v2 = p5 recorded only) and newrule_m3v2.py
- PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md (how the two stages were built)
- PREREG_2026-12-07_crypto-newrule-realask-rule_v1.md (the order rule at the real ask)
- PREREG_2026-12-08_crypto-m3-v2_v1.md (M3 v2 bars, verdict, forward test: added trades, about 15 weeks for t >= 2)
- PREREG_2026-12-08_crypto-m3-blend_v1.md
- PREREG_2026-12-09_crypto-m3-twaprev-under-new-rule_v1.md (with the 16 Dec look and the 22 Dec read)
- the 14 Dec forward-read file (RESULT section) and the 22 Dec read output
- fable_tools/carbon_newrule_review_v1.md and carbon_newrule_review_answer_v1.md (the earlier outside review, so it is not repeated)

## PROMPT

You are reviewing a small live trading model on Polymarket's 15-minute crypto Up / Down markets (BTC, ETH, SOL, XRP). A market pays $1 if the
coin's 60-second average price at the end beats its 60-second average at the start (the "TWAP-60" rule). We buy one side with a taker order
before the open when the model's chance of that side is at least ask + fee + 0.03 (fee 0.07 x p x (1 - p)) and the ask is at most
0.60; stake $3; held to settlement.
The money is small; the aim is a strategy that holds long term. Answer in plain words, with numbers, and say plainly what will not work.

The live model has two order stages (attached code and rules): S1-base (gradient-boosted trees on price inputs) and M2 (a margin-over-market
model). Either one voting for a side places the order. Two candidate third stages run beside it, recorded only (they never place an order):
M3 v1 and M3 v2 (chart-structure / reversal inputs, attached), and the TWAP-Rev signal (|z14| >= 1.8 against the last minute's move).

Evidence so far:
- Backtest, 16 Nov - 4 Dec, same rule: S1-base 500 trades, +11.2% a trade, t 2.65; M2 277 trades, +18.2%, t 3.21; M3 v1 986 trades, +3.5%,
  t 1.07 (fails); M3 v2 passed its own two bars on that sample (see its file, including the cautions that its inputs were chosen there).
- TWAP-Rev under the new rule: 58.3% right on 4,772 signals pre-open; but the live model already agrees with it on 93% of signals.
- Live pilot from 7 Dec: [FILL: trades, won %, mean a trade at real fills, total $, by-day t, from the 14 Dec read and the pilot book to 22 Dec].
- Forward records of the recorded-only stages to 22 Dec: [FILL: M3 v2 added trades (those the live stages did not take) - count, won %, mean,
  by-day t, daily correlation with the live book; TWAP-Rev ADDS vs OVERLAPS split from the 22 Dec read].

Questions (the owner judges everything by two numbers: win rate and profit at real fills after the fee. In every answer, say what the
suggested change would do to both, and do not trade one away for the other without saying so):
1. Is there any sign, from the evidence above, that a third stage adds profit beyond what S1-base + M2 already take? Judge the ADDED trades only.
   With this many forward trades, what can and cannot be concluded? How many more trades or weeks would a fair answer need?
2. If a third stage is worth keeping, which form is most likely to add profit without adding losses: (a) a third vote (it can place an order
   alone), (b) a filter (it can only veto the live stages), (c) sizing (it changes the stake when it agrees), or (d) none. Give the one test on
   recorded data that would choose between them, with its pass bar, written so it cannot be tuned after the fact.
3. Look for anything in the attached code or rules that makes the live two-stage model look better than it is: look-ahead in inputs, fills
   assumed better than the recorded asks, the fee, settlement-rule mismatch, overlap between training and tested days, or several tries
   counted as one. Name the line or file.
4. The one change to the live two-stage model you would test next for more profit (not a resting bid or maker order: those were tested and
   rarely fill), and how to test it on recorded data before any live use.
Do not repeat the earlier outside review's points (attached) unless the new data changes them.
