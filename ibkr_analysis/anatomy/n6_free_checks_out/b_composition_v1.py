"""B. Score composition of the frozen N6 model and of the four gate-fold stage-1 models (refitted exactly). Reads no outcome of an unread
period: reserved-year rows are used for scores only; the fold refits use development outcomes (to 19 Nov 2025) exactly as the gate did."""
import hashlib, json, os, pickle, sys, time
import numpy as np, pandas as pd
W = os.path.expanduser("~/mm/ag_work"); os.chdir(W); sys.path.insert(0, W); T0 = time.time()
OUTD = os.path.join(W, "n6_free_checks"); os.makedirs(OUTD, exist_ok=True); P = lambda *a: print(*a, flush=True)
# ---- the forward scorer's head, patched as the reserved read patched it (half days of Amendment 2), folder moved to OUTD
src = open("n6_fwd_score_train2_v1.py").read(); head = src[:src.index('\nif MODE == "reload":')]
for a, b in [('FWD = os.path.join(HERE, "n6_fwd"); os.makedirs(os.path.join(FWD, "scores"), exist_ok=True)', 'FWD = %r' % OUTD),
             ('    return dt, tm, X1, vol, D["Y_moves"].astype(np.float64), D["Y_exm"].astype(np.int64)', '    return dt, tm, X1, vol, None, None'),
             ('raw = raw[~(raw["date"].isin({"2026-11-27", "2026-12-24", "2027-11-26"}) & (raw["m"] > 780))]',
              'raw = raw[~(raw["date"].isin({"2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2027-11-26"}) & (raw["m"] > 780))]')]:
    assert head.count(a) == 1, a; head = head.replace(a, b)
ns = {"__file__": os.path.join(W, "n6_fwd_score_train2_v1.py"), "__name__": "x"}; sys.argv = ["x", "x"]; exec(compile(head, "fwd_head", "exec"), ns)
PRM = ns["PRM"]; S1 = PRM["stage1"]; PAIRS = [tuple(x) for x in PRM["pairs"]]
C_ = {"C%d" % (i + 1): i for i in range(8)}; M_ = {"M%d" % (i + 1): 8 + i for i in range(6)}

def design(s1, X1):
    X1 = np.asarray(X1, np.float64); ST = s1["standardise"]; KN = s1["knots"]
    def z(a, key):
        mu, sd = ST[key]; ok = sd > 1e-9; return np.where(ok, (a - mu) / np.where(ok, sd, 1.0), 0.0)
    s = np.searchsorted(s1["q6"], X1[:, 19]).astype(np.float64) - 1.0
    Bz = {j: z(np.column_stack([X1[:, j]] + [np.maximum(X1[:, j] - k, 0.0) for k in KN[j]]), ("b", j)) for j in range(14)}
    blocks = [np.column_stack([Bz[j] for j in range(14)] + [z(np.column_stack([(s == -1.0).astype(float), (s == 1.0).astype(float)]), "s6")])]
    zr = z(X1[:, :14], "raw"); md = z(np.column_stack([X1[:, 14], X1[:, 15], X1[:, 16], X1[:, 17], X1[:, 18], s]), "mods")
    for i, (ch, c, m) in enumerate(PAIRS): blocks.append(z(np.column_stack([Bz[C_[c]][:, a] * Bz[M_[m]][:, k] for a in range(4) for k in range(4)]), ("t", i)))
    for i, (ch, c, m) in enumerate(PAIRS):
        pp = z(np.column_stack([zr[:, C_[c]] * zr[:, M_[m]], np.abs(zr[:, C_[c]]) * zr[:, M_[m]]]), ("p", i))
        blocks.append(z(np.column_stack([pp[:, a] * md[:, k] for a in range(2) for k in range(6)]), ("m", i)))
    PHI = np.column_stack(blocks); assert PHI.shape[1] == 898; return PHI

NP = len(PAIRS); IA = slice(0, 58); IT = slice(58, 58 + 16 * NP); IM = slice(58 + 16 * NP, 898); assert 58 + 28 * NP == 898
def parts(s1, X1, chunk=40000):
    b = s1["beta"]; out = {k: np.zeros((len(X1), 8)) for k in ("add", "tens", "mod")}
    for i in range(0, len(X1), chunk):
        F = design(s1, X1[i:i + chunk]); out["add"][i:i + chunk] = F[:, IA] @ b[IA]; out["tens"][i:i + chunk] = F[:, IT] @ b[IT]; out["mod"][i:i + chunk] = F[:, IM] @ b[IM]
    out["int"] = out["tens"] + out["mod"]; out["total"] = out["add"] + out["int"] + s1["intercept"]; return out

def comp(pt, icpt, top=0.02):
    res = {}
    for nm, f in (("call_target", lambda x: x[:, 1]), ("put_target", lambda x: x[:, 5]), ("call_minus_put", lambda x: x[:, 1] - x[:, 5])):
        A = f(pt["add"]); I = f(pt["int"]); Tt = A + I; vT = Tt.var()
        res[nm] = {"var_total": vT, "var_add_share": A.var() / vT, "var_int_share": I.var() / vT, "two_cov_share": 2 * np.cov(A, I, bias=True)[0, 1] / vT,
                   "attrib_add": np.cov(A, Tt, bias=True)[0, 1] / vT, "attrib_int": np.cov(I, Tt, bias=True)[0, 1] / vT,
                   "attrib_tensor": np.cov(f(pt["tens"]), Tt, bias=True)[0, 1] / vT, "attrib_modulation": np.cov(f(pt["mod"]), Tt, bias=True)[0, 1] / vT, "corr_add_int": float(np.corrcoef(A, I)[0, 1])}
    tot = pt["total"][:, [1, 5]]; sc = tot.max(axis=1); side = tot.argmax(axis=1); k = sc >= np.quantile(sc, 1 - top)
    a_ch = np.where(side == 0, pt["add"][:, 1], pt["add"][:, 5]); i_ch = np.where(side == 0, pt["int"][:, 1], pt["int"][:, 5]); c_ch = np.where(side == 0, icpt[1], icpt[5])
    so_add = (a_ch + c_ch); so_int = (i_ch + c_ch)
    res["entry_score"] = {"rows": int(len(sc)), "call_share_pct": 100 * float((side == 0).mean()), "top2_rows": int(k.sum()), "top2_call_share_pct": 100 * float((side[k] == 0).mean()),
        "top2_mean_score": float(sc[k].mean()), "top2_mean_intercept": float(c_ch[k].mean()), "top2_mean_add": float(a_ch[k].mean()), "top2_mean_int": float(i_ch[k].mean()),
        "top2_overlap_with_additive_only_top2_pct": 100 * float((k & (so_add >= np.quantile(so_add, 1 - top))).sum() / k.sum()),
        "top2_overlap_with_interaction_only_top2_pct": 100 * float((k & (so_int >= np.quantile(so_int, 1 - top))).sum() / k.sum()),
        "intercept_call_minus_put": float(icpt[1] - icpt[5]), "mean_add_call_minus_put": float((pt["add"][:, 1] - pt["add"][:, 5]).mean()), "mean_int_call_minus_put": float((pt["int"][:, 1] - pt["int"][:, 5]).mean())}
    return res

R = {"frozen": {}}
# ---- reserved-year rows: inputs through the reserved read's build path; checked against the stored score files
dtr, tmr, X1r, volr, _, _ = ns["inputs_from"](os.path.join(W, "n6_reserved", "stretch_inputs_SPY_n1.npz"), forward=True)
o = np.lexsort((tmr, dtr)); dtr, tmr, X1r = dtr[o], tmr[o], X1r[o]; bad_sha = 0; dmax = 0.0; ptr = parts(S1, X1r)
assert np.abs(ptr["total"] - ns["predict_units"](X1r)).max() < 1e-9
for x in np.unique(dtr):
    m = dtr == x; z = np.load(os.path.join(W, "n6_reserved", "scores", "%d.npz" % x)); bad_sha += hashlib.sha256(X1r[m].tobytes()).hexdigest() != str(z["inputs_sha"])
    assert (z["tm"] == tmr[m]).all(); dmax = max(dmax, float(np.abs(z["units"] - ptr["total"][m][:, [1, 5]]).max()))
R["reserved_check"] = {"rows": int(len(dtr)), "sessions": int(len(np.unique(dtr))), "sessions_inputs_hash_differs": int(bad_sha), "largest_unit_difference_to_stored_scores": dmax}
P("reserved rows", R["reserved_check"], "[%.0fs]" % (time.time() - T0))
R["frozen"]["penalties_over_N"] = [S1["penalties"][0] / PRM["train_rows"], S1["penalties"][1] / PRM["train_rows"]]; R["frozen"]["penalties_abs"] = S1["penalties"]; R["frozen"]["train_rows"] = PRM["train_rows"]
R["frozen"]["intercept"] = {"call_target": float(S1["intercept"][1]), "put_target": float(S1["intercept"][5])}
R["frozen"]["beta_norm"] = {"additive": float(np.linalg.norm(S1["beta"][IA][:, [1, 5]])), "tensor": float(np.linalg.norm(S1["beta"][IT][:, [1, 5]])), "modulation": float(np.linalg.norm(S1["beta"][IM][:, [1, 5]]))}
R["frozen"]["reserved"] = comp(ptr, S1["intercept"])
# ---- development rows: the frozen fit's own training rows (all four symbols) and SPY alone
Z = np.load("ag_n6_inputs.npz"); dtd = Z["dec_dt"].astype(np.int64); symd = Z["dec_sym"].astype(int); tmd = Z["dec_tm"].astype(np.int64)
SESS = np.unique(dtd); s_tr = SESS[SESS <= 20251119][:-5]; mtr = np.isin(dtd, s_tr); assert int(mtr.sum()) == PRM["train_rows"]
X1d = Z["X1"].astype(np.float64); ptd = parts(S1, X1d[mtr]); R["frozen"]["development_fit_rows_all_symbols"] = comp(ptd, S1["intercept"])
spy = (symd[mtr] == 0); R["frozen"]["development_fit_rows_SPY"] = comp({k: v[spy] for k, v in ptd.items()}, S1["intercept"])
P("frozen done [%.0fs]" % (time.time() - T0)); json.dump(R, open(os.path.join(OUTD, "b_composition_frozen.json"), "w"), indent=1, default=float)

# ---- fold refits: the gate script's own head and stage1_fit, run for the four folds and the final fit (stage 1 only)
gsrc = open("n6_gate_train2_v1.py").read(); ghead = gsrc[:gsrc.index('\nif STAGE == "null":')]
gns = {"__file__": os.path.join(W, "n6_gate_train2_v1.py"), "__name__": "g"}; sys.argv = ["g", "inspect"]; exec(compile(ghead, "gate_head", "exec"), gns)
assert gns["ARM"] == "A" and not gns["SMOKE"]
G = gns; models = {}
for f in G["FOLDS"] + [dict(name="final", tr_end=20251119)]:
    s_tr = G["SESS"][G["SESS"] <= f["tr_end"]][:-5]; m_tr = np.isin(G["dt"], s_tr) & G["ROWOK"]
    med = float(np.median(G["vol"][m_tr])); u = G["vol"] / med; Zs = G["Y"] / u[:, None]; cap = float(np.quantile(np.abs(Zs[m_tr]), 0.998)); Zc = np.clip(Zs, -cap, cap)
    pred, info = G["stage1_fit"](m_tr, Zc, "refit " + f["name"]); prm = pred.params; prm["med"] = med; prm["N"] = int(m_tr.sum()); models[f["name"]] = (pred, prm, u)
    P("refit", f["name"], "rows", prm["N"], "penalties/N", [x / prm["N"] for x in prm["penalties"]], "[%.0fs]" % (time.time() - T0))
fz = models["final"][1]
R["final_refit_vs_frozen"] = {"beta_largest_difference": float(np.abs(fz["beta"] - S1["beta"]).max()), "intercept_largest_difference": float(np.abs(fz["intercept"] - S1["intercept"]).max()),
                              "penalties_equal": bool(np.allclose(fz["penalties"], S1["penalties"]))}
# gate trades of folds 2022 and 2023 (no stage 2 there): the refitted stage 1 must give the stored entry score
GT = pd.read_csv("n6_out/n6_gate_trades_v1.csv"); key = pd.Series(np.arange(len(G["dt"])), index=pd.MultiIndex.from_arrays([G["sym"], G["dt"], G["tm"]]))
chk = {}
for fn in ("2022", "2023", "2024", "2025"):
    t = GT[GT["fold"].astype(str) == fn]; rows = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(t), int), t["date"].to_numpy(), t["tm"].to_numpy()])).to_numpy().astype(np.int64)
    pred, prm, u = models[fn]; sc = (pred(rows)[:, [1, 5]] * u[rows][:, None]).max(axis=1); chk[fn] = float(np.abs(sc - t["score_c"].to_numpy()).max())
R["refit_vs_gate_trade_scores_largest_difference_c"] = chk; P("checks", R["final_refit_vs_frozen"], chk)
# ---- per model: penalties, composition, and top-2% overlap on two common row sets
sets = {"reserved_rows": X1r, "gate_test_rows_SPY_2022_2025": X1d[(symd == 0) & (dtd >= 20220110) & (dtd <= 20251119)]}
R["models"] = {}; top = {}
for nm, (pred, prm, u) in models.items():
    s1 = prm if nm != "final" else S1; R["models"][nm] = {"train_rows": prm["N"], "penalties_over_N": [x / prm["N"] for x in prm["penalties"]]}
    for sn, X in sets.items():
        pt = parts(s1, X); R["models"][nm][sn] = comp(pt, s1["intercept"]); tot = pt["total"][:, [1, 5]]; top[(nm, sn)] = (tot.max(axis=1), tot.argmax(axis=1))
ov = {}
for sn in sets:
    names = list(models); ov[sn] = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            sa, da = top[(a, sn)]; sb, db = top[(b, sn)]; ka = sa >= np.quantile(sa, 0.98); kb = sb >= np.quantile(sb, 0.98)
            ov[sn]["%s|%s" % (a, b)] = {"top2_overlap_pct": round(100 * float((ka & kb).sum() / ka.sum()), 1), "spearman_score": round(float(pd.Series(sa).rank().corr(pd.Series(sb).rank())), 3),
                                         "same_side_pct_all_rows": round(100 * float((da == db).mean()), 1)}
R["top2_overlap"] = ov
json.dump(R, open(os.path.join(OUTD, "b_composition.json"), "w"), indent=1, default=float); P(json.dumps(R["top2_overlap"], indent=1)); P("done [%.0fs]" % (time.time() - T0))
