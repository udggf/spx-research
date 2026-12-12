# PREREG 2026-12-12 (~03:00 UTC) - live w15 STOP MONITOR: 10 s markout (Fable's stop number), v1

Source: Fable review `reviews/fable_enh_review_answer_v1.md` (stop number). Owner's go in chat. w15 v1.3 (cell A + dip filter) goes live by the owner's command.

## Metric (program `iw15_markout_v1.py`)
For each FILLED live w15 order (VPS `data/w15_live/intents.csv`, mode live, fill_shares > 0): our token's mid ((bid+ask)/2 from our recordings, parsed quotes)
at t_fill + 10 s minus our token's mid at the decision second n = t0 + floor(decided_at); t_fill = t0 + sent_at. In cents. Reported: n, mean, sd/sqrt(n).
## Stop rule
After >= 40 live fills: **mean markout <= -1.5c -> recommend HALT** to the owner (fills adversely selected beyond the simulator's assumption). The HALT itself is the
owner's command (`touch ~/crypto_lab/data/w15_live/HALT`). Before 40 fills: reported, no stop (noise ~+-1c at 20 fills).
## Data rule
This reads our recorded books ONLY at the seconds of live fills (execution quality); it does not simulate any rule or read outcomes, so the 13-17 Dec judge is not
scored early. Fable's "same number for simulated fills" comparison is run only AFTER the 19 Dec judge (it would score the judge days).
## How it runs
With the 12 Dec job tonight (laptop copies `w15_live/intents.csv` read-only to train2), and on each later sync: `iw15_markout_v1.py <intents copy> <days>`.
