# Review of Antigravity audit `audit_antigravity/AUDIT_oneweek_method.md` (1-5 DTE long-option pipeline), 18 Nov 2026

Spot-checked against the code in `D:\0dte\two_tier\ml\` (sweepw.py, score_w.py, exit_sim.py).

| Audit claim | Status | Direction of bias |
|---|---|---|
| Train rows for on/d1/d2 holds can settle inside the test fold (`d.night < lo` only) | CONFIRMED in sweepw.py L59 | Optimistic (small: last 1-2 nights per fold) |
| 80/20 calibration split not purged by settle date | CONFIRMED (L61) | Optimistic, small |
| "One position at a time" tracked per side (C and P each own `busy`) | CONFIRMED (score_w.py: store keyed by side) | Not a bug if read per side (results are reported per side); wrong only for a combined C+P account |
| Day-level t-stats ignore overlapping multi-day holds | CONFIRMED (exit_sim.py groups by night) | Optimistic: t too large |
| Fill = trade close +/- $0.02 on thin 1-5 DTE bars; stale last trades forward-filled | CONFIRMED in code (SLIP 0.02, ffill, floor at intrinsic) | Optimistic |
| Early-close days forward-filled to 16:00 -> phantom exits | PLAUSIBLE from code (SP/EM ffill over full grid); counts not re-checked | Mixed |
| Returns clipped to [-100%, +300%] for training | CONFIRMED (sweepw.py) | Could HIDE a right-tail edge (long options are lottery-like) |
| Vol-feature file mismatch local vs server (clean file used on server) | Not re-checked; server logs' 146 = 53 + 93 plausible | Server runs used the clean file (good) |

**Conclusion:** almost every confirmed flaw makes the old results look BETTER than reality, so "0 rules passed" stands and gets stronger. The one exception is the +300% clip, which could hide a real right-tail edge: if the long-option line is reopened, retest once without the clip (rank or log-return target), purged folds, week-clustered SE, combined-account sizing on $1,000. Otherwise priority stays on the agreed GEX and volatility-risk-premium tests.
