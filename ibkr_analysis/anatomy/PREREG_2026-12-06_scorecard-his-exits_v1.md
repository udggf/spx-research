# PREREG 6 Dec 2026: the entry scorecard's candidates graded by the owner's exits, in money (screen, 2019-2020)

Written before any number below is computed. Owner: "measuring whether it made money isnt fix time after entry". Replay Fifteen re-graded
with his exits (`research/REPLAY_FIFTEEN_2026-12-06_graded-by-his-exits.md`) showed that the grading matters. This screen re-grades the entry
scorecard v2 candidates the same way.

## Trades
The 2019-2020 candidates of scorecard v2 (`fr_out/score2_fit.parquet`), scored with the frozen v2 weights (`scorecard2_frozen.json`):
top third, bottom third and all. Control: for each candidate, 5 random minutes (09:36-15:44) on the same day and side (seeded per candidate).
Caveat stated: the v2 weights were fitted on these years (to first-touch labels, not to money), so the top third is in sample.

## Exit (his confirmed rules; identical for every group; the code of the Replay Fifteen re-grade)
Entry at the open after the decision minute. In profit: out at the outer 1m band in the trade's favour, or two opposing 1m candles in a row,
or a big engulfing against. Not in profit: hold; out on three solid opposing candles (wick toward the trade smaller than the body), a big
engulfing against, or a 5m close past the last confirmed 5m swing low (call) / high (put) known at entry; else at the last bar. Exit fill:
next minute's open. Outcome: SPY % in the trade's direction.

## Reading (screen; decided now)
Shown, per group: mean %, day-clustered 2.5% bound, win share, mean hold, 2019 / 2020. A screen pass: top third mean above 0 with bound above 0
in both years and above the random control (paired per day, bound above 0). A pass leads to a written plan for a judged test on 2021 (owner's
go) or forward days; 2022-2025 is not used again for this scorecard.

## Amendment 1 (before any result was read; Qwen audit)
Adopted: per-year day-clustered bounds (both above 0 for a pass), the paired control on trades where both are known, a clean result for small
groups. A first launch with the unfixed script was stopped and its output deleted unread. Not adopted: Qwen's "wick inverted" point. The
owner's own confirmed rule (6 Dec, with a drawing) is the upper wick of a green candle against a put and the lower wick of a red candle
against a call, which the code does. The 5m swing used is the one confirmed by entry (the engine records swings at their confirmation minute).
