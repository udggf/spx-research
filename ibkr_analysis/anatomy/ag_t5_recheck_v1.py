"""Antigravity Task 5: Independent Part A verification of Bot Check (b000-b039).
Written & executed BEFORE opening Claude's Part A analysis/builder scripts or any Part B files.
Strictly respects: NO real-trade files opened (permission left blank), NO s045-s079 answers, NO frozen bot edits.
"""
import os, sys, json, glob, math
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
IB = os.path.dirname(AN)
sys.path.insert(0, AN)

# Load frozen v3 feature code & v3.1 wait-gate code (spec files only; never modifies frozen bots)
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split('if __name__ == "__main__":')[0])
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0])
wg_src = open(os.path.join(AN, "bot_v3_1_wait_gate_v1.py"), encoding="utf8").read()
exec(wg_src.split("I = {n: k")[1].split('if __name__ == "__main__":')[0] if False else "")
# Define exact gate() & b5_of() directly from bot_v3_1_wait_gate_v1.py
IDX = {nm: k for k, nm in enumerate(NAMES)}


def v31_gate(f, side, b5):
    sg = 1 if side == 0 else -1
    why = []
    if f[IDX["solid1"]] != sg and f[IDX["solid5"]] != sg:
        why.append("no solid candle")
    if sg > 0 and f[IDX["res_d"]] < 1 and not f[IDX["res_broken"]]:
        why.append("level in the way")
    if sg < 0 and f[IDX["sup_d"]] < 1 and not f[IDX["sup_broken"]]:
        why.append("level in the way")
    if sg * f[IDX["m1_band"]] >= 1 or sg * b5 >= 1:
        why.append("chasing a stretch")
    if f[IDX["short_dir"]] == -2 * sg:
        why.append("against short frames")
    return bool(why), why


def v31_b5(d, t):
    return band_slope(bars(d, t, 5, 3, False))[0]


def fisher_exact_2x2_two_sided(a, b, c, d):
    """Exact two-sided Fisher test without scipy."""
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    n = r1 + r2
    def hyper(x):
        return (math.comb(r1, x) * math.comb(r2, c1 - x)) / math.comb(n, c1)
    p0 = hyper(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    return float(sum(hyper(x) for x in range(lo, hi + 1) if hyper(x) <= p0 + 1e-12))


def spy_60m_ret(d, t):
    """Strictly causal SPY 60m return: entry = last 1m close < t, exit = last 1m close in [t, t+60)."""
    T = BY[d]
    pre = T[T.m < t]
    aft = T[(T.m >= t) & (T.m < t + 60)]
    if len(pre) == 0 or len(aft) == 0:
        return np.nan, np.nan, np.nan
    p0 = float(pre.c.iloc[-1])
    p1 = float(aft.c.iloc[-1])
    return (p1 / p0 - 1.0) * 100.0, p0, p1


def main():
    CL = ["buy", "hold", "sell"]
    FLAGS = ["no solid candle", "level in the way", "chasing a stretch", "against short frames"]

    # 1. Load botcheck key, src chunks, answers, frozen v3
    key = json.load(open(os.path.join(IB, "paper_bots", "botcheck_key_LOCAL_ONLY.json"), encoding="utf8"))
    src_map = {}
    for ch in range(4):
        arr = json.load(open(os.path.join(AN, "botcheck_src", f"c{ch}.json"), encoding="utf8"))
        for obj in arr:
            src_map[obj["id"]] = obj

    ans_rows = []
    for i in range(40):
        mid = f"b{i:03d}"
        j = json.load(open(os.path.join(AN, "botcheck_answers", "data", "users", "me", f"{mid}.json"), encoding="utf8"))
        a = j.get("data", j)
        kinfo = key[mid]
        src = src_map[mid]
        ans_rows.append(dict(
            mid=mid,
            date=kinfo["date"],
            t=int(kinfo["t"]),
            replaced=bool(kinfo.get("replaced_2026_11_29", False)),
            ans_t=int(a["t"]),
            src_t=int(src["t"]),
            agree=bool(a["agree"]),
            owner_dir=a["dir"],
            also_ok=a.get("also_ok"),
            edited_after_reveal=bool(a.get("edited_after_reveal", False)),
            note_after_reveal=bool(a.get("note_added_after_reveal", False)),
            secs=float(a.get("secs", np.nan)),
            reason=a.get("reason"),
            note=a.get("note") or "",
            ans_bot_call=a["bot_call"],
            ans_bot_conf=float(a["bot_conf"]),
            ans_bot_wait=list(a.get("bot_wait") or []),
            src_bot_call=src["bot"]["call"],
            src_bot_conf=float(src["bot"]["conf"]),
            src_bot_wait=list(src["bot"].get("wait") or []),
            tfs=list(a.get("tfs") or []),
        ))

    # 2. A2: Recompute frozen v3 + v3.1 wait flags from scratch
    fz = json.load(open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3.json"), encoding="utf8"))
    Xtr = np.array(fz["train_X"], float)
    ytr = np.array(fz["train_y"], int)

    a2_mismatches = []
    a3_chart_leaks = []
    next_mismatches = []

    for r in ans_rows:
        d, t, mid = r["date"], r["t"], r["mid"]
        fv = np.nan_to_num(np.array(v3(d, t), float))
        p_knn = knnP(Xtr, ytr, fv[None, :], 5)[0]
        p_log = logP(Xtr, ytr, fv[None, :], 1.5, it=500)[0]
        probs = 0.5 * p_knn + 0.5 * p_log
        pred_i = int(np.argmax(probs))
        pred_call = CL[pred_i]
        pred_conf = round(float(probs[pred_i]), 2)
        if pred_i != 1:
            _, pred_wait = v31_gate(fv, pred_i, v31_b5(d, t))
        else:
            pred_wait = []

        r["recomp_call"] = pred_call
        r["recomp_conf"] = pred_conf
        r["recomp_wait"] = pred_wait
        r["recomp_probs"] = [round(float(x), 4) for x in probs]

        # Compare recomp vs src vs ans
        mm_src = (
            pred_call != r["src_bot_call"]
            or abs(pred_conf - r["src_bot_conf"]) > 0.011
            or sorted(pred_wait) != sorted(r["src_bot_wait"])
        )
        mm_ans = (
            r["src_bot_call"] != r["ans_bot_call"]
            or abs(r["src_bot_conf"] - r["ans_bot_conf"]) > 1e-6
            or sorted(r["src_bot_wait"]) != sorted(r["ans_bot_wait"])
        )
        if mm_src or mm_ans:
            a2_mismatches.append(dict(
                mid=mid, date=d, t=t, replaced=r["replaced"],
                recomp=(pred_call, pred_conf, pred_wait),
                src=(r["src_bot_call"], r["src_bot_conf"], r["src_bot_wait"]),
                ans=(r["ans_bot_call"], r["ans_bot_conf"], r["ans_bot_wait"]),
            ))

        # Causal SPY 60m return + check against src['next']
        ret60, p0, p1 = spy_60m_ret(d, t)
        r["spy60_ret"] = round(ret60, 4) if np.isfinite(ret60) else np.nan
        r["p0"] = round(p0, 4) if np.isfinite(p0) else np.nan
        r["p1"] = round(p1, 4) if np.isfinite(p1) else np.nan
        src = src_map[mid]
        # Verify src['m1'] last close matches p0 and src['next'] last close matches p1
        m1 = src["m1"]
        nxt = src["next"]
        if abs(float(m1["c"][-1]) - p0) > 0.02 or (len(nxt["c"]) and abs(float(nxt["c"][-1]) - p1) > 0.02):
            next_mismatches.append(dict(mid=mid, p0=p0, src_m1_c=m1["c"][-1], p1=p1, src_nxt_c=nxt["c"][-1]))

        # A3: Check EVERY bar in m1, m15, m60, h4, dy ends strictly before t (no future bars in chart payload)
        for tf_k, width in [("m1", 1), ("m15", 15), ("m60", 60), ("h4", 240), ("dy", 390)]:
            blk = src[tf_k]
            ds, ms = blk["d"], blk["m"]
            for di_val, m_val in zip(ds, ms):
                if di_val > 0:
                    a3_chart_leaks.append(dict(mid=mid, tf=tf_k, d=di_val, m=m_val, t=t, issue="d>0"))
                elif di_val == 0:
                    if tf_k == "m1" and m_val >= t:
                        a3_chart_leaks.append(dict(mid=mid, tf=tf_k, d=di_val, m=m_val, t=t, issue="m1>=t"))
                    elif tf_k in ("m15", "m60", "h4") and m_val >= t:
                        a3_chart_leaks.append(dict(mid=mid, tf=tf_k, d=di_val, m=m_val, t=t, issue=f"{tf_k}_start>=t"))
                    # Check if forming bar of m15/m60/h4/dy includes any price after t-1!
            # For today's forming bar on m15/m60/h4/dy, verify its OHLC matches strictly m < t!
            if len(ds) and ds[-1] == 0:
                T_day = BY[d]
                pre_day = T_day[T_day.m < t]
                if tf_k == "dy":
                    exp_o = float(pre_day.o.iloc[0])
                    exp_h = float(pre_day.h.max())
                    exp_l = float(pre_day.l.min())
                    exp_c = float(pre_day.c.iloc[-1])
                else:
                    m_start = ms[-1]
                    seg = pre_day[pre_day.m >= m_start]
                    exp_o = float(seg.o.iloc[0])
                    exp_h = float(seg.h.max())
                    exp_l = float(seg.l.min())
                    exp_c = float(seg.c.iloc[-1])
                got = (float(blk["o"][-1]), float(blk["h"][-1]), float(blk["l"][-1]), float(blk["c"][-1]))
                exp = (exp_o, exp_h, exp_l, exp_c)
                if any(abs(g - e) > 0.02 for g, e in zip(got, exp)):
                    a3_chart_leaks.append(dict(mid=mid, tf=tf_k, issue="forming_bar_ohlc_mismatch_vs_pre_t", got=got, exp=exp))

    df = pd.DataFrame(ans_rows)

    # 3. A3: Date overlap against all allowed key files
    key_files = {
        "replay_desk_m000_119": "replay_desk_key_v1.json",
        "spx_desk_s000_079": "spx_desk_key_LOCAL_ONLY.json",
        "teachback_v1": "teachback_key_v1_LOCAL_ONLY.json",
        "teachback_orig": "teachback_key_LOCAL_ONLY.json",
        "teachback_r2": "teachback_r2_key_LOCAL_ONLY.json",
        "live_key": "live_key_LOCAL_ONLY.json",
    }
    bc_dates = {r["mid"]: r["date"] for r in ans_rows}
    bc_date_set = set(bc_dates.values())
    overlaps = {}
    for label, fn in key_files.items():
        fp = os.path.join(IB, "paper_bots", fn)
        if not os.path.exists(fp):
            continue
        kd = json.load(open(fp, encoding="utf8"))
        # handle dict of dicts or list
        if isinstance(kd, dict):
            other_dates = {v["date"] for v in kd.values() if isinstance(v, dict) and "date" in v}
        else:
            other_dates = {v["date"] for v in kd if isinstance(v, dict) and "date" in v}
        ov = sorted(bc_date_set & other_dates)
        overlaps[label] = dict(other_n_dates=len(other_dates), overlap_dates=ov,
                               overlap_mids=[m for m, dt in bc_dates.items() if dt in ov])
    # Also check duplicates within b000-b039 itself
    dup_dates = df[df.duplicated("date", keep=False)][["mid", "date", "t", "replaced"]].to_dict("records")

    # 4. A1 & A4: Agreement, disagreements, timing, and Wait-Gate variants
    n_agree = int(df["agree"].sum())
    n_disagree = int((~df["agree"]).sum())
    fast_agrees = int(((df["agree"]) & (df["secs"] < 20)).sum())
    fast_all = int((df["secs"] < 20).sum())
    conf_mat = pd.crosstab(df["src_bot_call"], df["owner_dir"]).to_dict()
    disagree_rows = df[~df["agree"]][["mid", "date", "t", "src_bot_call", "owner_dir", "also_ok",
                                      "edited_after_reveal", "src_bot_wait", "secs", "spy60_ret", "note"]].to_dict("records")

    def eval_wait_gate(sub_df, hold_override=None, label=""):
        """Evaluate each flag + 'any flag' under exact PLAN rule (>= +15 pts, >= 8 fired)."""
        res = {}
        d2 = sub_df.copy()
        if hold_override:
            for mid_k, val in hold_override.items():
                d2.loc[d2["mid"] == mid_k, "owner_dir"] = val
        is_hold = (d2["owner_dir"] == "hold").to_numpy()
        for fl in FLAGS + ["ANY_FLAG"]:
            if fl == "ANY_FLAG":
                fired = d2["src_bot_wait"].apply(lambda w: len(w) > 0).to_numpy()
            else:
                fired = d2["src_bot_wait"].apply(lambda w: fl in w).to_numpy()
            n_f = int(fired.sum())
            n_nf = int((~fired).sum())
            h_f = int((is_hold & fired).sum())
            h_nf = int((is_hold & ~fired).sum())
            r_f = (h_f / n_f * 100.0) if n_f else np.nan
            r_nf = (h_nf / n_nf * 100.0) if n_nf else np.nan
            diff = (r_f - r_nf) if (n_f and n_nf) else np.nan
            p_fish = fisher_exact_2x2_two_sided(h_f, n_f - h_f, h_nf, n_nf - h_nf) if (n_f and n_nf) else 1.0
            keep = bool((n_f >= 8) and np.isfinite(diff) and (diff >= 15.0))
            res[fl] = dict(
                n_fired=n_f, holds_fired=h_f, rate_fired=round(r_f, 1) if np.isfinite(r_f) else None,
                n_not=n_nf, holds_not=h_nf, rate_not=round(r_nf, 1) if np.isfinite(r_nf) else None,
                diff_pts=round(diff, 1) if np.isfinite(diff) else None,
                fisher_p=round(p_fish, 4),
                passes_plan_rule=keep,
            )
        return res

    bot_trades = df[df["src_bot_call"] != "hold"].copy()
    bt_no_edit = bot_trades[~bot_trades["edited_after_reveal"]].copy()
    wg_variants = {
        "bot_trades_all40 (n=30, b007=hold, b010=hold)": eval_wait_gate(bot_trades),
        "bot_trades_no_edits (n=28, drop b007 & b010)": eval_wait_gate(bt_no_edit),
        "bot_trades_b007_as_buy (n=30, b007=buy, b010=hold)": eval_wait_gate(bot_trades, {"b007": "buy"}),
        "bot_trades_b007_buy_drop_b010 (n=29)": eval_wait_gate(bot_trades[bot_trades["mid"] != "b010"], {"b007": "buy"}),
        "all40_incl_bot_holds (n=40, literal PLAN wording)": eval_wait_gate(df),
    }

    # 5. Descriptive market outcomes (SPY 60m)
    def score_trades(sub, side_col):
        tdf = sub[sub[side_col].isin(["buy", "sell"])].copy()
        if len(tdf) == 0:
            return dict(n=0)
        sg = np.where(tdf[side_col] == "buy", 1.0, -1.0)
        sret = sg * tdf["spy60_ret"].to_numpy(float)
        wins = int((sret > 0).sum())
        return dict(
            n=len(tdf), wins=wins, win_pct=round(wins / len(tdf) * 100.0, 1),
            mean_ret=round(float(np.mean(sret)), 4),
            med_ret=round(float(np.median(sret)), 4),
        )

    bot_traded_owner_held = df[(df["src_bot_call"] != "hold") & (df["owner_dir"] == "hold")]
    bot_traded_owner_held_un = bot_traded_owner_held[~bot_traded_owner_held["edited_after_reveal"]]
    bot_held_owner_traded = df[(df["src_bot_call"] == "hold") & (df["owner_dir"] != "hold")]
    bot_traded_v31_pass = df[(df["src_bot_call"] != "hold") & (df["src_bot_wait"].apply(len) == 0)]
    bot_traded_v31_block = df[(df["src_bot_call"] != "hold") & (df["src_bot_wait"].apply(len) > 0)]

    # Check confidence split on bot trades (cheap lever check for A5)
    bt_hi_conf = bot_trades[bot_trades["src_bot_conf"] >= 0.55]
    bt_lo_conf = bot_trades[bot_trades["src_bot_conf"] < 0.55]

    outcomes = {
        "bot_all_trades": score_trades(df, "src_bot_call"),
        "bot_trades_where_owner_held_all5": score_trades(bot_traded_owner_held, "src_bot_call"),
        "bot_trades_where_owner_held_unedited3": score_trades(bot_traded_owner_held_un, "src_bot_call"),
        "bot_held_where_owner_traded_2": score_trades(bot_held_owner_traded, "owner_dir"),
        "owner_all_trades": score_trades(df, "owner_dir"),
        "owner_unedited_trades": score_trades(df[~df["edited_after_reveal"]], "owner_dir"),
        "bot_trades_v31_no_flags": score_trades(bot_traded_v31_pass, "src_bot_call"),
        "bot_trades_v31_any_flag": score_trades(bot_traded_v31_block, "src_bot_call"),
        "bot_trades_conf_ge_055": score_trades(bt_hi_conf, "src_bot_call"),
        "bot_trades_conf_lt_055": score_trades(bt_lo_conf, "src_bot_call"),
    }

    # Check consistency between agree flag and dir == bot_call
    agree_inconsistencies = df[df["agree"] != (df["owner_dir"] == df["src_bot_call"])][
        ["mid", "agree", "src_bot_call", "owner_dir", "edited_after_reveal"]
    ].to_dict("records")

    summary = dict(
        counts=dict(
            total=len(df),
            agree=n_agree,
            disagree=n_disagree,
            fast_agrees_lt20s=fast_agrees,
            fast_all_lt20s=fast_all,
            med_secs_agree=round(float(df[df["agree"]]["secs"].median()), 1),
            med_secs_disagree=round(float(df[~df["agree"]]["secs"].median()), 1),
            bot_calls=df["src_bot_call"].value_counts().to_dict(),
            owner_calls=df["owner_dir"].value_counts().to_dict(),
            edited_mids=df[df["edited_after_reveal"]]["mid"].tolist(),
            replaced_mids=df[df["replaced"]]["mid"].tolist(),
            confusion_bot_vs_owner=conf_mat,
            agree_inconsistencies=agree_inconsistencies,
        ),
        a2_mismatches=a2_mismatches,
        a3_overlaps=overlaps,
        a3_dup_dates_within_bc=dup_dates,
        a3_chart_leaks=a3_chart_leaks,
        next_mismatches=next_mismatches,
        wait_gate_variants=wg_variants,
        outcomes_spy60=outcomes,
        disagreements=disagree_rows,
    )

    out_json = os.path.join(AN, "ag_t5_results_v1.json")
    json.dump(summary, open(out_json, "w", encoding="utf8"), indent=2)
    df.to_csv(os.path.join(AN, "ag_t5_botcheck_v1.csv"), index=False)

    print("=== A1 COUNTS ===")
    print(json.dumps(summary["counts"], indent=2))
    print("\n=== A2 MISMATCHES (recomp frozen v3 + v3.1 vs src/ans) ===", len(a2_mismatches))
    for m in a2_mismatches:
        print(" ", m)
    print("\n=== A3 OVERLAPS ===")
    for k, v in overlaps.items():
        print(f"  {k:24s}: other={v['other_n_dates']:3d} | overlaps={len(v['overlap_dates'])} {v['overlap_mids']}")
    print("  dup dates inside b000-b039:", dup_dates)
    print("  chart leaks (bars >= t or forming bar mismatch):", len(a3_chart_leaks), a3_chart_leaks[:5])
    print("  next price mismatches vs SPY parquet:", len(next_mismatches), next_mismatches[:5])
    print("\n=== A4 WAIT GATE VARIANTS ===")
    for vname, vres in wg_variants.items():
        print(f"  [{vname}]")
        for fl, st in vres.items():
            mark = "KEEP" if st["passes_plan_rule"] else "drop"
            print(f"    {fl:22s}: fired {st['holds_fired']}/{st['n_fired']} ({st['rate_fired']}%) vs not {st['holds_not']}/{st['n_not']} ({st['rate_not']}%) | diff {st['diff_pts']} pts | p={st['fisher_p']} -> {mark}")
    print("\n=== SPY 60m OUTCOMES ===")
    for k, v in outcomes.items():
        print(f"  {k:40s}: {v}")
    print("\n=== DISAGREEMENTS ===")
    for r in disagree_rows:
        print(f"  {r['mid']} ({r['date']} t={r['t']}): bot={r['src_bot_call']} own={r['owner_dir']} (also={r['also_ok']}, ed={r['edited_after_reveal']}) wait={r['src_bot_wait']} spy60={r['spy60_ret']:+.3f}%")


if __name__ == "__main__":
    main()
