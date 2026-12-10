**Clean:** timing/indexing (`j=m-571`, entry `o[j+1]`, `q=(m-575)//5` / `(m-585)//15`, flat `i*n+q`, `U(m)`/`trend(·,m)` on completed candles only, bands/EMA causal); L1–L9 sign logic incl. the L5 veto (call = upper-band hold + close ≤ mid, put = lower-band hold + close ≥ mid) and L9's `side*(c[j-1]-c[j-6]) <= -0.5U`; weights/top cut read from `FZ`; `share`/`paired` are genuine day-clustered bootstraps and the pass rule implements (1)–(4).

**Real problems**

1. **Gate hole — `exec(_src[...])` of `fr_ft_v1.py` is unhashed.** `SELF` covers only this file, `_h` only the engine. `load_sec`/`first_touch` define the judged outcome and can change between fit and judge without tripping the gate. *Fix:* `_fth = sha256(_src.encode())[:16]`, store `"ft": _fth` in `FZ`, and check it in the judge branch alongside `script`/`engine`.

2. **No once-only lock.** `fit` unconditionally overwrites `FROZEN` (rewriting `script` to the new `SELF`), and `judge` can be re-run — edit → refit → rejudge is wide open, so "one judged run" is unenforced. *Fix:* in `fit`, `raise SystemExit` if `scorecard_judge.json` exists; in `judge`, refuse if it already exists (write-once lock).

3. **Control pairing set mismatch — `g_ = top.groupby("di")[["ctl_w","ctl_n"]].sum()`.** `ctl` pools controls from *all* top candidates, but `paired`'s `ea` uses only `ft!=0` candidates; criterion (4) compares different candidate sets per day. *Fix:* `g_ = top[top.ft != 0].groupby("di")[...]`.

4. **Judged-sample threshold — `lo_cut = float(A["score"].quantile(1/3))`.** The only cut derived from 2022-2025 data (outcome-free, but it makes criterion (3) an in-sample relative split rather than a frozen rule). *Fix:* compute `cut_bottom_third` in the fit branch, store in `FZ`, use `FZ["cut_bottom_third"]` in judge.

5. **Discrete-score ties: `top = A[A.score >= cut]`, `bot = A[A.score <= lo_cut]`.** Nine binary lines give large mass points; `>=cut` can admit far more than a third, and if the middle third sits inside one mass point `cut == lo_cut` and top/bottom **overlap**, invalidating the paired test. *Fix:* `assert not set(top.index) & set(bot.index)` (or use strict `>` / frozen distinct thresholds) and report realised `len(top)/len(A)`, `len(bot)/len(A)`.

6. **Top tenth defined two ways — `dec = qcut(A["score"].rank(method="first"), 10)`; `out["top_tenth"] = share(A[dec==9])`.** Fit uses `score >= quantile(0.9)`; judge splits ties by row order (day, then side, then minute), so the headline "60%+" group is an arbitrary, date/side-skewed slice of a tie block. *Fix:* freeze `cut_top_tenth` in `FZ` and use `A[A.score >= cut_top_tenth]` in judge (report its n).

**FIX FIRST**