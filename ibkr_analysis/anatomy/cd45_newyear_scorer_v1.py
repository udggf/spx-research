"""Lockbox scorer for candidate CD ("close drift"), PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md.
PREPARED 24 Nov 2026. Run on the lockbox ONLY after the owner opens it (once); it refuses without the token.

It builds the frozen model's inputs at the decision rows of the holdout period, scores the frozen bundle (sha256 checked, nothing is
refitted or re-scaled), and prints section 3 of the candidate document: the SPY move to 15:55 on signal days minus the other days.

--selftest: pretend holdout = 2023 (reads nothing after 2023-12-31). Every 2023 research row must be found and its score must equal
the reference written by make_CD_reference (the frozen bundle scored inside the research pipeline) to 1e-6.

python -I lockbox_CD_scorer_v1.py --selftest <bundle.joblib> <panel 2016-23> <spy_daily.csv> <VIX csv> <dividends csv> <matrix v1 dir> <matrix v1 dir>
    <flow extract or universe> <out dir> <CD_reference_2023_v1.parquet>
OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I lockbox_CD_scorer_v1.py --owner-opened lockbox_2024_25 <bundle.joblib> <panel_lockbox_2024_25.parquet>
    <spy_daily.csv> <VIX csv> <dividends.csv> <matrix_lockbox_2024_25 dir> <matrix v1 dir> <flow universe parquet> <out dir>
(the panel, the dividends file and the lockbox matrix come from minute_matrix_holdout_v1.py's work directory.)
"""
import hashlib
import json
import os
import sys

import joblib
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import antigravity_replay.market_data as md  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

TOKEN = "massive_2025_26"
LOCKBOX = ("2024-01-01", "2026-10-30")      # cycle 23: 2024 - Oct 2025 is re-scored only to prove the scorer reproduces the 24 Nov scores; the new year is 2025-11-03 on
SHA = {"CD57": "fb884c60de48797dbe045f9baec4d7162985304c76fe5050107f009edff58831",
       "CD45": "7a843e0e0c5018af2eb6d20d01e2bdd4ccc2481a2609dce1e443a704dbeadc3c"}
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
REGIME = ["R_volratio", "R_er_30", "R_er_60", "R_range_pos"]
XCLOSE = 15 * 60 + 55 - 570
BIG_BP = 95.0                      # a "big" day in 2016-2023: open-to-close move in the largest fifth
P = lambda *a: print(*a, flush=True)  # noqa: E731


def refuse(msg):
    print("REFUSED:", msg); sys.exit(2)


def load_world(cut, allowed_end, panel, daily, vix, div):
    """market_data.load_market_world refuses every cut after 2023 and every path that looks sealed, by design. This scorer is the
    guarded door: the refusal is lifted only for this one call and only up to `allowed_end` (2023-12-31 in the self-test; the
    lockbox end in a real run, which is reached only after the owner's token was checked)."""
    if cut > allowed_end:
        refuse(f"cut {cut} is past the allowed end {allowed_end}")
    orig = md._assert_not_sealed
    md._assert_not_sealed = lambda p, c: None
    try:
        return md.load_market_world(cut=cut, panel_path=panel, daily_path=daily, vix_path=vix, div_path=div)
    finally:
        md._assert_not_sealed = orig


def report(R, b, panel, hold, out, name, sha, final):
    """Section 3 of the candidate document. `final` is False in the self-test (2023 is in-sample there: a code-path check only)."""
    rs = np.random.default_rng(20261124)
    pan = pd.read_parquet(panel, columns=["d", "m", "open", "close"]); pan["d"] = pan.d.astype(str); pan = pan[(pan.d >= hold[0]) & (pan.d <= hold[1])]
    oc = (pan.groupby("d").close.last() / pan[pan.m == 570].set_index("d").open - 1.0) * 1e4       # open-to-close move of each day, bp
    res = {}
    for nm, thr in (("primary (80th percentile threshold)", b["thr80"]), ("secondary (90th percentile threshold)", b["thr90"])):
        D = R[np.isfinite(R.spy_to_close_bp)].sort_values(["date", "minute"])
        first = D.groupby("date").head(1).set_index("date")
        sig = D[D.score >= thr].groupby("date").head(1).set_index("date")
        days = np.array(sorted(first.index)); is_sig = np.isin(days, sig.index.values)
        val = np.where(is_sig, sig.spy_to_close_bp.reindex(days).values, first.spy_to_close_bp.reindex(days).values)
        ms, mo = float(val[is_sig].mean()), float(val[~is_sig].mean()); diff = ms - mo
        boot = np.empty(10000)
        for j in range(10000):
            ix = rs.integers(0, len(days), len(days)); s_, v_ = is_sig[ix], val[ix]
            boot[j] = v_[s_].mean() - v_[~s_].mean() if s_.any() and (~s_).any() else np.nan
        lo = float(np.nanpercentile(boot, 5))
        passed = bool(lo > 0 and ms > 0)
        bu = oc.reindex(days).values >= BIG_BP
        verdict = ("PASS" if passed else "FAIL") if final else "not a result (code-path check on in-sample 2023)"
        P(f"{nm}: signal days {int(is_sig.sum())} of {len(days)} | signal days {ms:+.1f} bp (SPY rises on {float((val[is_sig] > 0).mean()):.3f}) | other days {mo:+.1f} bp | "
          f"difference {diff:+.1f} bp, one-sided 95% bound {lo:+.1f} bp | {verdict}" + ("" if nm.startswith("primary") else " (reported only)")
          + f" | big up days (open to close +{BIG_BP:.0f} bp or more): {float(bu[is_sig].mean()):.3f} of signal days, {float(bu[~is_sig].mean()):.3f} of other days")
        res[nm] = dict(signal_days=int(is_sig.sum()), days=int(len(days)), signal_mean_bp=ms, other_mean_bp=mo, difference_bp=diff, lower_bound_bp=lo, passed=passed if final else None,
                       big_up_share_signal=float(bu[is_sig].mean()), big_up_share_other=float(bu[~is_sig].mean()))
    json.dump(dict(bundle=b["name"], sha256=sha, period=hold, final=final, results=res), open(os.path.join(out, f"CD_result_{b['name']}_{name}.json"), "w"), indent=1)


def read_flow_any(path, first_date, last_date):
    """The order-flow rows of SPY / QQQ / IWM with New York dates in [first_date, last_date]; nothing later is loaded."""
    import pyarrow.parquet as pq
    names = pq.ParquetFile(path).schema_arrow.names
    if "ts" in names:                                   # the raw universe file: the date filter is applied inside pyarrow
        from lockbox_C2f_inputs_v1 import read_flow
        return read_flow(path, first_date, last_date)
    import pyarrow.dataset as ds                        # an extract with date / mod columns
    t = ds.dataset(path).to_table(filter=(ds.field("date") >= first_date) & (ds.field("date") <= last_date)).to_pandas()
    assert t.date.max() <= last_date, "read past the allowed date"
    return t


def main():
    self_test = "--selftest" in sys.argv
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--owner-opened" in sys.argv:
        pos.remove(sys.argv[sys.argv.index("--owner-opened") + 1])
    bundle_path, panel, daily, vix, div, matrix_dir, hist_dir, flow_path, out = pos[:9]
    if self_test:
        hold = ("2023-01-01", "2023-12-31"); ref_path = pos[9]; name = "selftest_2023"
    else:
        tok = sys.argv[sys.argv.index("--owner-opened") + 1] if "--owner-opened" in sys.argv else None
        if tok != TOKEN or os.environ.get("OWNER_OPENED_HOLDOUT") != tok:
            refuse(f"needs --owner-opened {TOKEN} AND OWNER_OPENED_HOLDOUT={TOKEN}; only the owner opens the lockbox, once")
        hold = LOCKBOX; name = TOKEN
    os.makedirs(out, exist_ok=True)
    b = joblib.load(bundle_path); sha = hashlib.sha256(open(bundle_path, "rb").read()).hexdigest()
    if SHA.get(b["name"]) != sha:
        refuse(f"bundle {b['name']} sha256 {sha} is not the frozen one")
    P(f"{name}: bundle {b['name']} ({len(b['inputs'])} inputs) sha256 verified; thresholds {b['thr80']:.6f} / {b['thr90']:.6f}")

    W = load_world(hold[1], hold[1], panel, daily, vix, div)
    years = [str(y) for y in range(int(hold[0][:4]), int(hold[1][:4]) + 1)]
    prev = str(int(years[0]) - 1)
    need = {"base": ["t", "B_minutes_to_close", "B_gap_bp", "B_ffill", "B_close", "B_hi_sofar", "B_lo_sofar"]}
    for blk in ("L1", "L2", "L3a", "L4"):
        need[blk] = [c for c in FIXED if c.startswith(blk + "_")]

    def load(blk):
        parts = [pd.read_parquet(os.path.join(hist_dir, blk, f"{prev}.parquet"), columns=["date", "minute"] + need[blk])]
        for y in years:
            f = os.path.join(matrix_dir, blk, f"{y}.parquet")
            if os.path.exists(f):
                parts.append(pd.read_parquet(f, columns=["date", "minute"] + need[blk]))
        d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str).str[:10]
        return d

    F = load("base")
    for blk in ("L1", "L2", "L3a", "L4"):
        d = load(blk)
        assert (d["date"].values == F["date"].values).all() and (d["minute"].values == F["minute"].values).all(), f"row order differs in {blk}"
        F = pd.concat([F, d[need[blk]]], axis=1)
    assert F.date.max() <= hold[1], "matrix rows past the allowed date"
    P(f"matrix rows loaded: {len(F):,} ({F.date.min()} .. {F.date.max()}; history year {prev} from the delivered matrix)")

    # ---- decision rows: exactly the research rule (rotating 5-minute grid 10:00-15:00), on every full day of the holdout period
    keys = list(zip(F.date.values, F.minute.values.astype(int))); pos_of = dict(zip(keys, range(len(F))))
    ff = set(zip(F.loc[F.B_ffill == 1, "date"], F.loc[F.B_ffill == 1, "minute"].astype(int)))
    recs = []
    for t in range(W.start_idx, W.n):
        d = str(W.dates[t])
        if d < hold[0] or d > hold[1] or not W.is_full_day[t] or t == 0 or W.panel_idx[t] < 0 or not np.isfinite(W.atr14_adj[t - 1]):
            continue
        for m in range(599, 900):
            if (d, m) in pos_of and (d, m) not in ff and (d, m + 1) not in ff and ((m - 599 - (t % 5)) % 5 == 0):
                recs.append((t, d, m))
    R = pd.DataFrame(recs, columns=["day_idx", "date", "minute"])
    G = F.iloc[[pos_of[(d, m)] for d, m in zip(R.date, R.minute)]].reset_index(drop=True)
    P(f"decision rows: {len(R):,} on {R.date.nunique()} days ({R.date.min()} .. {R.date.max()})")

    # ---- the 4 intraday-regime inputs (same code as the research script)
    pv = F[(F.minute >= 599) & (F.minute <= 899)].pivot_table(index="date", columns="minute", values="L1_rv60_bp")
    med = pv.copy() * np.nan
    for col in pv.columns:
        s = pv[col].dropna(); med.loc[s.index, col] = s.shift(1).rolling(20, min_periods=20).median().values
    R["R_volratio"] = G.L1_rv60_bp.values / np.array([med.at[d, m] if (d in med.index and m in med.columns) else np.nan for d, m in zip(R.date, R.minute)])

    def eff(t, m, w):
        c = np.asarray(W.m_close[int(W.panel_idx[t])], float); k = m - 570; k0 = max(k - w, 0)
        seg = c[k0:k + 1]; den = np.nansum(np.abs(np.diff(seg)))
        return abs(seg[-1] - seg[0]) / den if den > 0 else 0.0

    R["R_er_30"] = [eff(t, m, 30) for t, m in zip(R.day_idx, R.minute)]
    R["R_er_60"] = [eff(t, m, 60) for t, m in zip(R.day_idx, R.minute)]
    rng_ = (G.B_hi_sofar - G.B_lo_sofar).values
    R["R_range_pos"] = np.where(rng_ > 0, (G.B_close.values - G.B_lo_sofar.values) / np.where(rng_ > 0, rng_, 1.0), 0.5)

    # ---- the 12 order-flow inputs (only if the bundle uses them)
    X = {c: G[c].values for c in FIXED}
    X.update({c: R[c].values for c in REGIME})
    if any(c in b["inputs"] for c in FLOW_COLS):
        hist_start = (pd.Timestamp(hold[0]) - pd.Timedelta(days=60)).strftime("%Y-%m-%d")
        FL = read_flow_any(flow_path, hist_start, hold[1])
        fs = FlowState(FL, max_date=hold[1])
        XF = fs.feats(R.date.values, R.minute.values - 570)
        X.update({c: XF[:, j] for j, c in enumerate(FLOW_COLS)})
        P(f"order-flow rows loaded {FL.date.min()} .. {FL.date.max()}; missing share at the decision rows {float(np.isnan(XF).mean()):.4f}")
    M = np.column_stack([np.asarray(X[c], np.float32) for c in b["inputs"]]).astype(np.float64)      # float32 first, as in the research matrix
    Z = np.nan_to_num(np.clip((M - b["median"]) / b["iqr"], -b["clip"], b["clip"]), nan=0.0)
    R["score"] = 0.5 * (b["lr"].predict_proba(Z)[:, 1] + b["gb"].predict_proba(Z)[:, 1])

    # ---- the outcome: SPY from the close of the minute after the decision to the close of the 15:54 bar
    mv = np.full(len(R), np.nan)
    for i, (t, m) in enumerate(zip(R.day_idx.values, R.minute.values)):
        c = np.asarray(W.m_close[int(W.panel_idx[int(t)])], float); k = int(m) - 570 + 1
        if k < XCLOSE - 1 < len(c) and np.isfinite(c[k]) and np.isfinite(c[XCLOSE - 1]) and c[k] > 0:
            mv[i] = (c[XCLOSE - 1] / c[k] - 1.0) * 1e4
    R["spy_to_close_bp"] = mv
    R.to_parquet(os.path.join(out, f"CD_scores_{b['name']}_{name}.parquet"), index=False)

    if self_test:
        ref = pd.read_parquet(ref_path); col = f"score_{b['name']}"
        J = ref.merge(R, on=["date", "minute"], how="left", suffixes=("_ref", ""))
        missing = int(J.score.isna().sum()); diff = float(np.nanmax(np.abs(J.score.values - J[col].values)))
        worst = {}
        Xdf = pd.DataFrame({c: np.asarray(X[c], np.float32).astype(np.float64) for c in b["inputs"]}); Xdf["date"] = R.date.values; Xdf["minute"] = R.minute.values
        JJ = ref.merge(Xdf, on=["date", "minute"], how="left", suffixes=("_ref", ""))
        for c in b["inputs"]:
            if c + "_ref" in JJ.columns:
                a, v = JJ[c + "_ref"].to_numpy(float), JJ[c].to_numpy(float)
                bad = ~((np.abs(a - v) <= 1e-6 * np.maximum(1.0, np.abs(a))) | (np.isnan(a) & np.isnan(v)))
                if bad.any():
                    worst[c] = int(bad.sum())
        extra_days = sorted(set(R.date) - set(ref.date))
        d_out = float(np.nanmax(np.abs(J.spy_to_close_bp.values - J.spy_to_close.values * 1e4))) if "spy_to_close" in J else float("nan")
        ok = missing == 0 and diff <= 1e-6 and not worst
        P(f"reference rows {len(ref):,}; not found by the scorer {missing}; largest score difference {diff:.3e}; inputs with mismatched cells {worst if worst else 'none'}; "
          f"largest outcome difference {d_out:.3e} bp; days the scorer adds (no option quotes in the research set) {extra_days}")
        P(f"SELFTEST {'PASS' if ok else 'FAIL'}: the scorer reproduces the frozen {b['name']} scores on 2023")
        report(R, b, panel, hold, out, name, sha, final=False)          # exercises the report code; 2023 is in-sample, so this is not a result
        sys.exit(0 if ok else 1)

    # ---- section 3 of the candidate document (the one real score)
    newyear_report(R, b, out, pos[9])

def newyear_report(R, b, out, ref_path):
    """Cycle 23. First the reproduction check on 2024 - Oct 2025 against the 24 Nov scores; only if it holds, the new year's figures."""
    ref = pd.read_parquet(ref_path); J = ref.merge(R, on=["date", "minute"], how="left", suffixes=("_ref", ""))
    missing = int(J.score.isna().sum()); diff = float(np.nanmax(np.abs(J.score.values - J.score_ref.values))); dout = float(np.nanmax(np.abs(J.spy_to_close_bp.values - J.spy_to_close_bp_ref.values)))
    old = R[R.date <= "2025-10-31"]; extra = len(old) - len(ref)
    P(f"REPRODUCTION 2024-01-02 .. 2025-10-31: 24 Nov rows {len(ref):,}; not found now {missing}; rows now not in the 24 Nov file {extra}; largest score difference {diff:.3e}; largest outcome difference {dout:.3e} bp")
    if missing or extra or not (diff <= 1e-6) or not (dout <= 1e-6):
        refuse("the scorer does not reproduce the 24 Nov CD scores; no new-year figure is computed")
    thr = b["thr80"]; D = R[np.isfinite(R.spy_to_close_bp)].sort_values(["date", "minute"]); first = D.groupby("date").head(1).set_index("date"); sig = D[D.score >= thr].groupby("date").head(1).set_index("date")
    days = pd.DataFrame(dict(is_sig=first.index.isin(sig.index)), index=first.index); days["minute"] = np.where(days.is_sig, sig.minute.reindex(days.index), first.minute); days["score"] = np.where(days.is_sig, sig.score.reindex(days.index), np.nan)
    days["bp"] = np.where(days.is_sig, sig.spy_to_close_bp.reindex(days.index), first.spy_to_close_bp); days["cents"] = days.bp * 6.8      # 1 bp of $680 = 6.8 cents
    days.reset_index().to_csv(os.path.join(out, f"cd_days_{b['name']}_2024_2026.csv"), index=False)
    def line(nm, X):
        S, O = X[X.is_sig].cents.values, X[~X.is_sig].cents.values
        t = S.mean() / (S.std(ddof=1) / len(S) ** 0.5) if len(S) > 2 else float("nan")
        P(f"  {nm:34s} signal days {len(S):3d} of {len(X):3d} | lean {S.mean():+6.1f}c (t {t:+.2f}; rises on {float((S > 0).mean()) * 100:.0f}%; median {np.median(S):+.1f}c; swing {S.std(ddof=1):.0f}c) | other days from 10:00 {O.mean():+6.1f}c")
        return S.mean(), t
    P(f"{b['name']}, threshold {thr:.6f}; signed SPY move from one minute after the signal to 15:55, cents at $680. Cost of the next-day option to 15:55: 13.7c all-in.")
    line("2024-01-02 .. 2025-10-31 (seen)", days[days.index <= "2025-10-31"]); new, tn = line("NEW YEAR 2025-11-03 .. 2026-10-30", days[days.index >= "2025-11-03"]); pooled, tp = line("pooled", days)
    for h1, h2, nm in (("2025-11-03", "2026-04-30", "new year, first half"), ("2026-05-01", "2026-10-30", "new year, second half")): line(nm, days[(days.index >= h1) & (days.index <= h2)])
    verdict = "FORWARD PAPER (pooled >= 27c with t >= 2 and the new year above 13.7c)" if (pooled >= 27 and tp >= 2 and new > 13.7) else "CLOSED (pooled under 13.7c or the new year negative)" if (pooled < 13.7 or new < 0) else "UNPROVEN (between the bars)"
    P(f"  reading rule fixed beforehand -> {verdict}")


if __name__ == "__main__":
    main()
