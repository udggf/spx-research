## Verdict
Amendment‑3 fixes 1, 2, 3, 5, 6, 8, 9, 12, 13 are implemented correctly (U uses only completed 5m candles + same‑era previous day; `u_rel` = own U / prev‑20 full‑day U; level+stop at pattern end with zones known then; test count in `feats`; embargo `pos.max()+2`; rate denominator `len(tdays)`; continuation uses each zone's frozen tol, exits use real opposing zones known at `m-1`; random‑minute uses `manage(...,fn,bym)` with redraws; gate refuses). Fixes **4, 7, 10, 11 are incomplete**, and there are new blockers.

## BLOCKING

**B1. `m_calib` / `m_calibB` — trade‑rate calibration is not the judged trade rule.**
`run_pool(book_job, all_day_jobs(..., grid, ...))` calls `run_book` once per cut, so each cut has its **own** one‑position occupancy and its own attempt counter. The judged arms use one book at `cA`/`cut_B`. Concrete: at m=600 a 0.25‑book is in a trade until 615, so it never sees the 0.67 candidate at m=605; the 0.67 grid book is flat and takes it. Rate(0.67) is therefore biased upward and `c_A` is set at the wrong cut (plan §6/Am2.2: "the cut‑off at which arm A averages 3 trades a day"). Same for `cut_B`.
*Fix:* replay the day **once** over the minute stream; at each free minute apply the wait rule, then for every cut enter the best candidate if `score>=cut`, using that cut's own occupancy/attempt state.

**B2. `run_book` wait rule — same‑timeframe contradictions are silently traded (Am3.7 wording ≠ §6).**
`... and cd["tf"] != best["tf"]` means: 1m call clarity 0.72 and 1m put clarity 0.70 at the same minute → no wait, enters the call. §6 says wait when a call and a put are within 0.05; his rule is "contradict, wait". This is not a rare case (recovery on the low and rejection on the high of the same wide bar).
*Fix:* drop the `tf` restriction (wait whenever an opposite‑side candidate is within `tie` of the best), or get an explicit owner amendment before the run.

**B3. `Day.zigzag` tie‑break is still not reflection‑symmetric (Am3.10).**
`if dn and up: dn, up = (c < o), (c >= o)` — for a doji (`c == o`) both the real and the mirrored bar take the **up** branch, so the real day books a swing **L** and the mirrored day also books an **L** (should be H). This fires on the first bar of a session whenever its range ≥ U (common on the open). Mirror check then reports ≥1 mismatch and `m_real` refuses.
*Fix:* `dn, up = (c < o), (c > o)` (doji → no swing, state unchanged), which is exactly reflection‑equivariant.

**B4. `scores_for`, Bollinger loop (Am3.4 incomplete).**
`k_ = (p - last_other) if last_other is not None else 0` — if no close on the other side is found before the start of the day, a pattern candle with 10 consecutive closes above the middle band scores **0**, while one with a single cross scores 0.5. In a sustained trend the sign is systematically zeroed.
*Fix:* `k_ = p - last_other if last_other is not None else p + 1`.

**B5. `m_plant` — ramp eats the plant and the merge hides failures (Am3.11).**
Entry fills at `o[j+1]`, which is already scaled by `1 + side*amt/3`, so the realised move is only `0.3sd*(1 − 1/3) = 0.20 sd` against a required `0.15 sd` — a 33 % margin, and any exit inside the ramp gives less. Worse, `M = first.merge(pl, on=["di","m","side"])` **drops** sessions where the trade was not recovered (or the side flipped); `mean_change_bp` is computed only on survivors, so a plant that flips the side on half the days still "passes" on the survivors.
*Fix:* ramp on bars `j+2..j+4` (entry bar untouched) so the full 0.3 sd is realised; compute `ch = (sum(bp_p over matched) − sum(bp_r over ALL planted sessions))/len(first)` and report the unmatched sessions.

**B6. `Day.prev_u` / era reset creates an artificial hole at the start of the judged period.**
`prev_u` is NaN when the previous row is a different era, so on 10 Jan 2022 (and 2 Jan 2019) `U5[0..2]` is NaN → `candidates_at` returns nothing before 09:45, and `prev_med` needs 5 same‑era sessions so `s_big ≡ 0` for the first week. §1 explicitly wants prior sessions to seed the open ("no warm‑up gap"); 2021 is only *untouched for judging*, not forbidden as seed.
*Fix:* build `World` on the full loader panel and restrict only the candidate/trade day list; keep the era filter only where the plan demands it (volume baseline is fine either way, but state the choice).

## Worth fixing, not result‑changing
- `m_real`: `passes["vs_shuffle"] = lb2_5 > shuf` is not Am2.1's *paired per‑day difference* bound; build the per‑day shuffle expectation and bootstrap `dd − shuf_d`.
- `m_real`: `bg_h4` is computed but never reported (§8 asks for background splits).
- `manage`: `touched` edges are never invalidated when a zone breaks → stale ceiling exits.
- `m_checks`: `snap` omits `t1/t5/t15` per candidate and `verdict`‑level trends; add them so Am3.10's "all fields" is literal.
- `run_pool` relies on fork inheriting the reassigned `WORLD` in `m_plant`; on spawn it is `None`. Pin `multiprocessing.get_context("fork")`.