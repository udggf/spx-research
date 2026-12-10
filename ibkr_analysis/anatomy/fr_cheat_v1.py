"""Planted-edge check (Fable, 6 Dec): add the sign of the next 3-minute move as a scorecard line on 2019-2020. If the pipeline works, the
out-of-fold top third must jump far above 50%. Uses the v2 fit candidates and the same first-touch labels; nothing else changes."""
import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
A = pd.read_parquet(os.path.join(OUT, "score2_fit.parquet")); FZ = json.load(open(os.path.join(OUT, "scorecard2_frozen.json"))); LINES = FZ["lines"]
idx = A["di"].map(ROW).to_numpy(); j = A["m"].to_numpy() - 571
o_in = O0[idx, np.minimum(j + 1, 389)]; c3 = C0[idx, np.minimum(j + 3, 389)]
A["cheat"] = np.sign(A["side"].to_numpy() * (c3 - o_in)); A = A[np.isfinite(A["cheat"])]
R = A[A.ft != 0].reset_index(drop=True); y = (R.ft > 0).astype(int).to_numpy(); grp = R["di"].to_numpy()
out = {}
for name, cols in (("lines_only", LINES), ("lines_plus_cheat", LINES + ["cheat"]), ("cheat_only", ["cheat"])):
    X = R[cols].to_numpy(float); p = np.zeros(len(y))
    for tr, te in GroupKFold(5).split(X, y, grp):
        m_, s_ = X[tr].mean(0), X[tr].std(0); s_[s_ == 0] = 1
        p[te] = LogisticRegression(C=0.01, max_iter=2000).fit((X[tr] - m_) / s_, y[tr]).predict_proba((X[te] - m_) / s_)[:, 1]
    top = p >= np.quantile(p, 2 / 3); bot = p <= np.quantile(p, 1 / 3)
    out[name] = {"oof_top_third": float(y[top].mean()), "oof_bottom_third": float(y[bot].mean()), "n": int(len(y))}
out["cheat_line_alone_share_when_plus"] = float(y[R["cheat"].to_numpy() > 0].mean())
json.dump(out, open(os.path.join(OUT, "cheat_check.json"), "w"), indent=1); print(json.dumps(out, indent=1))
