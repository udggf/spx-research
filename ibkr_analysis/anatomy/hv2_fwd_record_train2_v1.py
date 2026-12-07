#!/usr/bin/env python3
"""Forward PAPER record of CARD V2 (PREREG_2026-12-08_card-v2-three-reads-forward-paper_v1.md). Shares only; no order is ever placed.
Reads hc_fwd/hc_decisions.csv (the frozen card's own record, never edited here), the same forward bars, the busy flag of the frozen
busy-hour recorder, and the three votes of cv3_reads_v1.py. One file, one atomic write a run: hv2_fwd/hv2_decisions.csv.
Modes: freeze | dry | record | look (figures; refused before the first-look count).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hv2_fwd_record_train2_v1.py <mode>"""
import hashlib, json, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hb_fwd_record_train2_v1 as HB
import cv3_reads_v1 as C3
HC = HB.HC; FWD = os.path.join(HERE, "hv2_fwd"); FROZEN = os.path.join(HERE, "hv2_frozen_v1.json"); SRC = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"); OUT = os.path.join(FWD, "hv2_decisions.csv")
DEPS = ["hv2_fwd_record_train2_v1.py", "cv3_reads_v1.py", "hb_fwd_record_train2_v1.py", "hb_frozen_v1.json", "hc_fwd_record_train2_v1.py", "hc_frozen_v1.json"]
md5 = lambda f: hashlib.md5(open(os.path.join(HERE, f), "rb").read()).hexdigest()   # noqa: E731


def frozen():
    Z = json.load(open(FROZEN)); bad = [f for f in DEPS if md5(f) != Z["md5"].get(f)]; assert not bad, "a file the frozen rule depends on has changed: %s" % bad; return Z


def score(x, d):
    x = np.asarray(x, float); s = pd.Series(x - x.mean()).groupby(np.asarray(d)).sum(); return round(float(x.mean() / (np.sqrt((s ** 2).sum()) / len(x))), 2)


if __name__ == "__main__":
    if MODE == "freeze":
        assert not os.path.exists(FROZEN), "frozen already"
        json.dump(dict(name="card v2 busy-hour buy", votes=dict(gap_up_holds=1.0, dip_in_rising_hour=1.0, long_upper_tail=-1.0), bar=2.0, bar_beside=1.0, mid_slots=[695, 755, 815], cost_cents=9.0, hold_minutes=60, forward_from="2026-12-08",
                       review_at_trades=15, verdict_at_trades=45, verdict_score=1.5, md5={f: md5(f) for f in DEPS}), open(FROZEN, "w"), indent=1); os.chmod(FROZEN, 0o444); print(open(FROZEN).read())
    elif MODE in ("dry", "record"):
        Z = frozen(); ZB = HB.frozen(); HC.frozen(); lo = int(Z["forward_from"].replace("-", "")); now = time.strftime("%FT%TZ", time.gmtime())
        if not os.path.exists(SRC): print(now, "the card's recorder has stored no session yet"); sys.exit(0)
        S = pd.read_csv(SRC); S = S[S.d >= lo]; assert not S.duplicated(["d", "t"]).any(), "duplicate decision rows in the card's record"
        old = pd.read_csv(OUT) if os.path.exists(OUT) else None; done = set(old.d.astype(int)) if old is not None else set(); new = sorted(int(d) for d in S.d.unique() if int(d) not in done)
        if MODE == "dry": print(json.dumps(dict(card_sessions=int(S.d.nunique()), stored=len(done), new=new))); sys.exit(0)
        if new:
            npz, rth = HC.forward_inputs(); assert not rth.duplicated(["di", "m"]).any(), "duplicate bars"
            N = HB.flag(S[S.d.isin(new)][["d", "t", "net", "entry", "exit", "move_c", "early_close"]], rth, ZB); X = C3.reads(rth[rth.di <= max(new)]); N = N.merge(X, on=["d", "t"], how="left", validate="1:1")
            ok = N.gap_up_holds.notna(); v = Z["votes"]; N["net2"] = np.where(ok, N.net + v["gap_up_holds"] * N.gap_up_holds.fillna(0) + v["dip_in_rising_hour"] * N.dip_in_rising_hour.fillna(0) + v["long_upper_tail"] * N.long_upper_tail.fillna(0), np.nan)
            late = (N.early_close == 1) & (N.t + 1 + Z["hold_minutes"] > 780)
            N["why"] = np.where(~ok, "no_reads", np.where(~np.isfinite(N.rv60), "no_rv60", np.where(late, "after_early_close", np.where(~np.isfinite(N.entry), "no_entry_bar", np.where(~np.isfinite(N.exit), "no_exit_bar", "")))))
            good = (N.why == "") & (N.busy == 1); N["V2"] = (good & (N.net2 >= Z["bar"] - 1e-9)).astype(int); N["V2_1"] = (good & (N.net2 >= Z["bar_beside"] - 1e-9)).astype(int); N["V1"] = (good & (N.net >= Z["bar"] - 1e-9)).astype(int); N["recorded_at"] = now
            Y = N if old is None else pd.concat([old, N], ignore_index=True); os.makedirs(FWD, exist_ok=True); Y.to_csv(OUT + ".tmp", index=False); os.replace(OUT + ".tmp", OUT)
        A = pd.read_csv(OUT) if os.path.exists(OUT) else pd.DataFrame(columns=["d", "V2", "V1", "V2_1"]); n2 = int(A.V2.sum()) if len(A) else 0
        summ = dict(rule=Z["name"], counted_from=Z["forward_from"], sessions=int(A.d.nunique()) if len(A) else 0, v2_trades=n2, v1_trades=int(A.V1.sum()) if len(A) else 0, v2_at_1_point=int(A.V2_1.sum()) if len(A) else 0,
                    first_look_due=bool(n2 >= Z["review_at_trades"]), verdict_due=bool(n2 >= Z["verdict_at_trades"]), updated=now)   # counts only: the figures are read with mode look
        os.makedirs(FWD, exist_ok=True); json.dump(summ, open(os.path.join(FWD, "hv2_summary.json.tmp"), "w"), indent=1); os.replace(os.path.join(FWD, "hv2_summary.json.tmp"), os.path.join(FWD, "hv2_summary.json"))
        print(now, "stored" if new else "no new session", new, "| sessions", summ["sessions"], "| v2 trades", n2, "| v1 trades", summ["v1_trades"])
    elif MODE == "look":
        Z = frozen(); A = pd.read_csv(OUT); n2 = int(A.V2.sum()); assert n2 >= Z["review_at_trades"], "first look is at %d v2 trades; there are %d" % (Z["review_at_trades"], n2)
        def cell(m):
            x = A[m]; y = x.move_c.to_numpy() - Z["cost_cents"]; return dict(n=int(len(x)), after_cost_c=round(float(y.mean()), 1) if len(x) else None, right_pct=round(float((y > -Z["cost_cents"]).mean() * 100)) if len(x) else None, score=score(y, x.d.to_numpy()) if len(x) >= 15 else None)
        out = dict(v2=cell(A.V2 == 1), v1=cell(A.V1 == 1), v2_mid_slots=cell((A.V2 == 1) & A.t.isin(Z["mid_slots"])), added_by_v2=cell((A.V2 == 1) & (A.V1 == 0)), removed_by_v2=cell((A.V1 == 1) & (A.V2 == 0)), v2_at_1_point=cell(A.V2_1 == 1), looked_at=time.strftime("%FT%TZ", time.gmtime()))
        print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(FWD, "hv2_look_%d_trades.json" % n2), "w"), indent=1)
    else: sys.exit("mode: freeze | dry | record | look")
