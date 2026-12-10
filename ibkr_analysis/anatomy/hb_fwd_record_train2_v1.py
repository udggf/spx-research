#!/usr/bin/env python3
"""Forward PAPER record of the BUSY-HOUR BUY (PREREG_2026-12-08_busy-hour-buy-forward-paper_v1.md). Shares only; no order is ever placed.
Reads hc_fwd/hc_decisions.csv (written by the hourly card's frozen recorder, never edited here) and the same forward bars; adds the busy flag.
Modes:
  freeze : write hb_frozen_v1.json once
  parity : Oct-Dec 2023, this script's busy flag + the card's net against the filed rows of hbc_trades_v1.csv (open period)
  dry    : counts only, nothing written
  record : append every session of hc_decisions.csv not yet stored to hb_fwd/ (a stored session is never rescored)
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hb_fwd_record_train2_v1.py <mode>"""
import glob, hashlib, json, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_record_train2_v1 as HC                                             # imported only: bars_frame(), card(), forward_inputs(), frozen(); its MODE is empty here
FWD = os.path.join(HERE, "hb_fwd"); FROZEN = os.path.join(HERE, "hb_frozen_v1.json"); CUTS = os.path.join(HERE, "hbz_cuts_v1.json"); SRC = os.path.join(HC.FWD, "hc_decisions.csv")
DEPS = ["hb_fwd_record_train2_v1.py", "hbz_cuts_v1.json", "hc_frozen_v1.json", "hc_fwd_record_train2_v1.py"]
md5 = lambda f: hashlib.md5(open(os.path.join(HERE, f), "rb").read()).hexdigest()   # noqa: E731
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()                    # noqa: E731


def spec():
    cuts = {k: v[1] for k, v in json.load(open(CUTS)).items()}; assert sorted(cuts) == ["635", "695", "755", "815", "875"]
    return dict(name="busy-hour buy v1", main="U2", bars=dict(U2=2.0, U1=1.0), busy_cut=cuts, hold_minutes=60, cost_cents=9.0, rv_window=60, ffill_limit=5, forward_from="2026-12-08",
                review_at_trades=15, verdict_at_trades=45, verdict_score=1.5, md5={f: md5(f) for f in DEPS})


def frozen():
    Z = json.load(open(FROZEN)); bad = [f for f in DEPS if md5(f) != Z["md5"].get(f)]
    assert not bad, "a file the frozen rule depends on has changed: %s" % bad
    return Z


def rv60(rth, d, t, Z):
    """rv60 of each (day, decision minute): bars are labelled by their end minute 571..960, as in the tests"""
    days = np.sort(np.unique(d)); b = rth[rth.di.isin(days)]
    C = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=Z["ffill_limit"]).to_numpy(float)
    lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; i = np.searchsorted(days, d); k = np.asarray(t) - 571; w = Z["rv_window"]
    return np.array([np.sqrt(np.nansum(lr[a, j - w + 1:j + 1] ** 2)) if np.isfinite(lr[a, j - w + 1:j + 1]).sum() >= w - 5 else np.nan for a, j in zip(i, k)])


def flag(R, rth, Z):
    R = R.copy(); R["rv60"] = rv60(rth, R.d.to_numpy(), R.t.to_numpy(), Z); R["cut"] = R.t.astype(int).astype(str).map(Z["busy_cut"]).astype(float); R["busy"] = (R.rv60 > R.cut).astype(int); return R


def put(path, X):
    old = pd.read_csv(path) if os.path.exists(path) else None; Y = X if old is None else pd.concat([old, X], ignore_index=True)
    Y.to_csv(path + ".tmp", index=False); os.replace(path + ".tmp", path)


def dayscore(A):
    x = A.after_cost_c.to_numpy(float)
    if len(x) < 15: return None
    s = pd.Series(x - x.mean()).groupby(A.d.to_numpy()).sum(); return round(float(x.mean() / (np.sqrt((s ** 2).sum()) / len(x))), 2)


if __name__ == "__main__":
    if MODE == "freeze":
        assert not os.path.exists(FROZEN), "the rule is frozen already"
        json.dump(spec(), open(FROZEN, "w"), indent=1); os.chmod(FROZEN, 0o444); print(open(FROZEN).read()); print("sha256", sha(FROZEN))
    elif MODE == "parity":
        Z = frozen() if os.path.exists(FROZEN) else spec(); ZC = HC.frozen(); lo, hi = 20231002, 20231229
        rth = HC.bars_frame([f for f in sorted(glob.glob(os.path.join(HC.MOO, "*.parquet"))) if "2023-07" <= os.path.basename(f)[:7] <= "2023-12"], 20230703, hi)
        R = HC.card(os.path.join(HERE, "ag_a12_dataset.npz"), rth, lo, hi, ZC); R = flag(R[np.isfinite(R.move_c)], rth, Z)
        F = pd.read_csv(os.path.join(HERE, "hbc_trades_v1.csv")); F = F[(F.d >= lo) & (F.d <= hi)]; qd = set(pd.read_csv(os.path.join(HERE, "svs9_trades_build_v1.csv")).d.astype(int)) | set(F.d.astype(int))
        mine = R[(R.net >= 1 - 1e-9) & (R.busy == 1)]; M = mine.merge(F[["d", "t", "net", "rem", "rv60"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True); both = M[M._merge == "both"]
        only_mine = M[M._merge == "left_only"]; out = dict(filed_rows=int(len(F)), my_busy_rows=int(len(mine)), both=int(len(both)), only_filed=int((M._merge == "right_only").sum()), only_mine=int(len(only_mine)),
                                                         only_mine_days_not_in_filed_quote_days=int((~only_mine.d.isin(set(F.d.astype(int)))).sum()),
                                                         max_net_diff=float((both.net - both.net_filed).abs().max()) if len(both) else None, max_move_diff_c=float((both.move_c - both.rem).abs().max()) if len(both) else None,
                                                         max_rv60_rel_diff=float(((both.rv60 - both.rv60_filed).abs() / both.rv60_filed).max()) if len(both) else None)
        out["PARITY"] = bool(out["only_filed"] == 0 and len(both) > 0 and out["max_net_diff"] < 1e-6 and out["max_move_diff_c"] < 1e-6 and out["max_rv60_rel_diff"] < 1e-9); print(json.dumps(out, indent=1))
    elif MODE in ("dry", "record"):
        Z = frozen(); HC.frozen(); lo = int(Z["forward_from"].replace("-", ""))
        if not os.path.exists(SRC): print(time.strftime("%FT%TZ", time.gmtime()), "the card's recorder has stored no session yet"); sys.exit(0)
        S = pd.read_csv(SRC); S = S[S.d >= lo]; npz, rth = HC.forward_inputs(); os.makedirs(FWD, exist_ok=True)
        dp, tp, cp = (os.path.join(FWD, n) for n in ("hb_days.csv", "hb_trades.csv", "hb_decisions.csv")); done = set(pd.read_csv(dp).d.astype(int)) if os.path.exists(dp) else set()
        new = sorted(int(d) for d in S.d.unique() if int(d) not in done)
        if MODE == "dry": print(json.dumps(dict(card_sessions=int(S.d.nunique()), stored=len(done), new=new, frozen_sha256=sha(FROZEN)))); sys.exit(0)
        for p in (cp, tp): assert not os.path.exists(p) or not (set(pd.read_csv(p).d.astype(int)) - done), "half-written run in %s" % p
        now = time.strftime("%FT%TZ", time.gmtime())
        if new:
            N = flag(S[S.d.isin(new)][["d", "t", "net", "entry", "exit", "move_c", "early_close"]], rth, Z)
            N["U2"] = ((N.busy == 1) & (N.net >= Z["bars"]["U2"] - 1e-9)).astype(int); N["U1"] = ((N.busy == 1) & (N.net >= Z["bars"]["U1"] - 1e-9)).astype(int)
            N["why"] = np.where(N.U1 == 0, "", np.where((N.early_close == 1) & (N.t + 1 + Z["hold_minutes"] > 780), "after_early_close", np.where(~np.isfinite(N.entry), "no_entry_bar", np.where(~np.isfinite(N.exit), "no_exit_bar", ""))))
            N.loc[~np.isfinite(N.rv60), "why"] = "no_rv60"; T = N[(N.U1 == 1) & (N.why == "")].copy(); T["after_cost_c"] = T.move_c - Z["cost_cents"]; T["right"] = (T.move_c > 0).astype(int)
            days = pd.DataFrame([dict(d=d, decisions=int((N.d == d).sum()), busy=int(N.busy[N.d == d].sum()), U2=int((T.U2[T.d == d]).sum()), U1=int((T.d == d).sum()), recorded_at=now) for d in new])
            put(cp, N); put(tp, T[["d", "t", "net", "rv60", "U2", "entry", "exit", "move_c", "after_cost_c", "right"]]); put(dp, days)
        Dd = pd.read_csv(dp) if os.path.exists(dp) else pd.DataFrame(columns=["d"]); A = pd.read_csv(tp) if os.path.exists(tp) else pd.DataFrame(columns=["U2"]); M2 = A[A.U2 == 1] if len(A) else A
        summ = dict(rule=Z["name"], frozen_sha256=sha(FROZEN), counted_from=Z["forward_from"], sessions=int(len(Dd)), U2_trades=int(len(M2)), U1_trades=int(len(A)), review_at_trades=Z["review_at_trades"], verdict_at_trades=Z["verdict_at_trades"],
                    first_look_due=bool(len(M2) >= Z["review_at_trades"]), verdict_due=bool(len(M2) >= Z["verdict_at_trades"]), updated=now)
        for nm, X in (("U2", M2), ("U1", A)):
            if len(X): summ[nm] = dict(after_cost_c=round(float(X.after_cost_c.mean()), 1), right_pct=round(float(X.right.mean() * 100)), day_unit_score=dayscore(X))
        json.dump(summ, open(os.path.join(FWD, "hb_summary.json.tmp"), "w"), indent=1); os.replace(os.path.join(FWD, "hb_summary.json.tmp"), os.path.join(FWD, "hb_summary.json"))
        print(now, "stored" if new else "no new session", new, "| sessions", summ["sessions"], "| U2 trades", summ["U2_trades"], "| U1 trades", summ["U1_trades"])
    else: sys.exit("mode: freeze | parity | dry | record")
