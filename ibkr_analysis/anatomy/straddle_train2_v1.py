#!/usr/bin/env python3
"""PREREG_2026-12-10_flag-day-straddle_v1.md (committed cffda15). Same-day ATM straddle bought at 10:30 (asks), sold at 15:55 (bids), by flag R.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore straddle_train2_v1.py check   (entry books = the flag test's, 5 train days)
        cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore straddle_train2_v1.py run     (the ONE judged run; refuses a second start)
Day rows, R, ATM strike and quote reader come from the flag test (bigday_result_v1.json rows; bigday_train2_v1.quotes / valid / iv0_of), unchanged."""
import datetime as dtm, json, math, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1
import bigday_train2_v1 as B
P = lambda *a: print(*a, flush=True)  # noqa: E731
FLAG = os.path.join(HERE, "bigday_result_v1.json"); CAL = os.path.join(HERE, "official_calendar_2016_2025.json")
CHK = os.path.join(HERE, "straddle_check_v1.json"); RES = os.path.join(HERE, "straddle_result_v1.json"); MARK = os.path.join(HERE, "straddle_run_started_v1.marker")
TRAIN, JUDGED = B.TRAIN, B.JUDGED
COMM = 0.026                                                   # $0.013 a share per leg round trip, two legs
ENTRY_W, EXIT_W = (627, 630), (952, 955)                       # New York minute labels of the book: 10:27-10:30, 15:52-15:55


def flag_rows():
    F = json.load(open(FLAG)); Z = pd.DataFrame(F["rows"]); HO.refuse(Z.date.str.replace("-", "").astype(np.int64).to_numpy(), "straddle rows")
    assert HO.keep(Z.date.str.replace("-", "").astype(np.int64).to_numpy()).all() and set(Z.y) <= set(R1.YEARS)
    cut = F["cut_points_from_train"]["R"]; return Z, float(cut[0]), float(cut[1])


def book(V, right, K, w):
    """Last valid book (bid > 0, ask > 0, ask >= bid; B.valid) of the contract with minute label in window w; None if none."""
    x = V[(V.right == right) & (np.abs(V.strike - K) < 1e-9) & (V.m >= w[0]) & (V.m <= w[1])].sort_values("m", kind="stable")
    return None if not len(x) else dict(bid=float(x.bid.iloc[-1]), ask=float(x.ask.iloc[-1]), m=int(x.m.iloc[-1]))


def entry_matches(row, Q):
    """The entry books' mids and ages equal the flag test's stored ones, and re-running the flag's iv0_of gives the same strike and IVs."""
    V = B.valid(Q); ok = True; det = {}
    for r in ("C", "P"):
        e = book(V, r, row["K"], ENTRY_W); l = r.lower()
        same = e is not None and abs((e["bid"] + e["ask"]) / 2 - row["mid_" + l]) < 1e-9 and 630 - e["m"] == row["age_" + l]
        det[r] = dict(ask=None if e is None else e["ask"], bid=None if e is None else e["bid"], mid=None if e is None else (e["bid"] + e["ask"]) / 2,
                      flag_mid=row["mid_" + l], same=bool(same)); ok &= bool(same)
    x = B.iv0_of(Q, row["spy_1030"])
    same_iv = x["K"] == row["K"] and all(abs(x["iv_" + l] - row["iv_" + l]) < 1e-12 for l in ("c", "p"))
    return bool(ok and same_iv), dict(legs=det, strike_and_iv_same=bool(same_iv))


def trade(row, Q, c1555):
    V = B.valid(Q); K = row["K"]; leg = {}
    for r in ("C", "P"):
        e = book(V, r, K, ENTRY_W); x = book(V, r, K, EXIT_W)
        intr = (max(c1555 - K, 0.0) if r == "C" else max(K - c1555, 0.0)) if np.isfinite(c1555) else np.nan
        bid0 = len(Q[(Q.right == r) & (np.abs(Q.strike - K) < 1e-9) & (Q.m >= EXIT_W[0]) & (Q.m <= EXIT_W[1]) & ~(Q.bid > 0)]) > 0
        leg[r] = dict(ask_in=e["ask"], mid_in=(e["bid"] + e["ask"]) / 2, bid_out=x["bid"] if x else intr, mid_out=(x["bid"] + x["ask"]) / 2 if x else intr,
                      exit_intrinsic=x is None, exit_book_with_zero_bid=bool(x is None and bid0))
    cost = leg["C"]["ask_in"] + leg["P"]["ask_in"]; mid_in = leg["C"]["mid_in"] + leg["P"]["mid_in"]
    pnl = leg["C"]["bid_out"] + leg["P"]["bid_out"] - cost - COMM; pnl_mid = leg["C"]["mid_out"] + leg["P"]["mid_out"] - mid_in - COMM
    mv = abs(c1555 - row["spy_1030"])
    return dict(date=row["date"], y=row["y"], R=row["R"], K=K, spy_1030=row["spy_1030"], spy_1555=float(c1555),
                call_ask=leg["C"]["ask_in"], put_ask=leg["P"]["ask_in"], call_bid_out=leg["C"]["bid_out"], put_bid_out=leg["P"]["bid_out"],
                call_exit_intrinsic=leg["C"]["exit_intrinsic"], put_exit_intrinsic=leg["P"]["exit_intrinsic"],
                intrinsic_with_zero_bid_book=int(leg["C"]["exit_book_with_zero_bid"]) + int(leg["P"]["exit_book_with_zero_bid"]),
                cost=cost, mid_in=mid_in, pnl=pnl, ret=pnl / cost, pnl_mid=pnl_mid, ret_mid=pnl_mid / mid_in, move=mv, move_over_mid=mv / mid_in)


def stat(X, col="ret"):
    v = X[col].to_numpy(float); n = len(v)
    if n == 0: return dict(n=0)
    m = float(v.mean()); se = float(v.std(ddof=1) / math.sqrt(n)) if n > 1 else float("nan")
    return dict(n=n, mean_pct=round(100 * m, 2), se_pct=round(100 * se, 2), lo95_pct=round(100 * (m - 1.96 * se), 2), hi95_pct=round(100 * (m + 1.96 * se), 2),
                median_pct=round(100 * float(np.median(v)), 2), win_pct=round(100 * float((v > 0).mean()), 1))


def block(X):
    return dict(bid_ask=stat(X, "ret"), mid_to_mid=stat(X, "ret_mid"), dollars_a_straddle=round(100 * float(X.pnl.mean()), 1) if len(X) else None,
                mean_cost=round(float(X.cost.mean()), 3) if len(X) else None,
                move_vs_mid=dict(mean_move=round(float(X.move.mean()), 3), mean_mid=round(float(X.mid_in.mean()), 3),
                                 mean_move_over_mid=round(float(X.move_over_mid.mean()), 3), median_move_over_mid=round(float(X.move_over_mid.median()), 3),
                                 share_move_above_mid=round(float((X.move > X.mid_in).mean()), 3)) if len(X) else None,
                legs_at_intrinsic=int(X.call_exit_intrinsic.sum() + X.put_exit_intrinsic.sum()) if len(X) else 0,
                legs_at_intrinsic_with_zero_bid_book=int(X.intrinsic_with_zero_bid_book.sum()) if len(X) else 0)


def diff(a, b):
    if a.get("n", 0) < 2 or b.get("n", 0) < 2: return None
    d = a["mean_pct"] - b["mean_pct"]; se = math.sqrt(a["se_pct"] ** 2 + b["se_pct"] ** 2)
    return dict(diff_pct=round(d, 2), se_pct=round(se, 2), lo95_pct=round(d - 1.96 * se, 2), hi95_pct=round(d + 1.96 * se, 2))


def groups(X, lo, hi, fomc):
    top, bot = X[X.R >= hi], X[X.R <= lo]; mid = X[(X.R > lo) & (X.R < hi)]; fed = top.date.isin(fomc)
    out = dict(top=block(top), middle=block(mid), bottom=block(bot), all=block(X))
    out["top_minus_bottom"] = dict(bid_ask=diff(out["top"]["bid_ask"], out["bottom"]["bid_ask"]), mid_to_mid=diff(out["top"]["mid_to_mid"], out["bottom"]["mid_to_mid"]))
    out["top_fed_days"] = block(top[fed]); out["top_other_days"] = block(top[~fed]); out["top_fed_dates"] = sorted(top[fed].date.tolist())
    out["all_fed_days"] = block(X[X.date.isin(fomc)]); out["all_other_days"] = block(X[~X.date.isin(fomc)])
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    assert mode in ("check", "run"), "mode: check | run"
    Z, LO, HI = flag_rows()
    if mode == "check":
        assert not os.path.exists(CHK), "check already written"
        td = Z[Z.y.isin(TRAIN)].sort_values("date").reset_index(drop=True)
        pick = td.iloc[np.linspace(0, len(td) - 1, 5).round().astype(int)]
        res = {}
        for _, row in pick.iterrows():
            ok, det = entry_matches(row, B.quotes(row["date"])); res[row["date"]] = dict(det, passed=ok)
            P("[check entry] %s K %.1f: call ask %.2f mid %.3f (flag %.3f), put ask %.2f mid %.3f (flag %.3f), strike+IV same %s -> %s"
              % (row["date"], row["K"], det["legs"]["C"]["ask"], det["legs"]["C"]["mid"], row["mid_c"], det["legs"]["P"]["ask"], det["legs"]["P"]["mid"], row["mid_p"],
                 det["strike_and_iv_same"], ok))
        out = dict(days=res, passed=bool(all(v["passed"] for v in res.values())), cut_lo=LO, cut_hi=HI)
        json.dump(out, open(CHK, "w"), indent=1, default=float); os.chmod(CHK, 0o444); P("[check] passed: %s" % out["passed"])
        sys.exit(0 if out["passed"] else 1)
    # ---- the one judged run
    C = json.load(open(CHK)); assert C["passed"], "checks did not pass: no run"
    assert not os.path.exists(RES), "run already"
    fd = os.open(MARK, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o444); os.write(fd, ("started %s UTC\n" % dtm.datetime.utcnow().isoformat()).encode()); os.close(fd)
    FOMC = set(json.load(open(CAL))["fomc"])
    D = {d["date"]: d for d in R1.load()}; rows = []; mismatch = []
    for _, row in Z.iterrows():
        Q = B.quotes(row["date"]); ok, _ = entry_matches(row, Q)
        if not ok: mismatch.append(row["date"]); continue                   # fail closed: a day whose entry book differs from the flag's is not traded
        rows.append(trade(row, Q, R1.close_at(D[row["date"]]["a"], 955)))
    X = pd.DataFrame(rows); HO.refuse(X.date.str.replace("-", "").astype(np.int64).to_numpy(), "straddle trades")
    Xj, Xt = X[X.y.isin(JUDGED)], X[X.y.isin(TRAIN)]
    gj = groups(Xj, LO, HI, FOMC); p = gj["top"]["bid_ask"]
    word = "POSITIVE" if p.get("n", 0) > 1 and p["lo95_pct"] > 0 else "NEGATIVE" if p.get("n", 0) > 1 and p["hi95_pct"] < 0 else "UNCLEAR"
    out = dict(prereg="PREREG_2026-12-10_flag-day-straddle_v1.md", rules_commit="cffda15", script="straddle_train2_v1.py", checks=C,
               cut_points=dict(bottom_at_or_below=LO, top_at_or_above=HI), days_entry_mismatch=mismatch, days_traded=int(len(X)),
               WORD=word, DECISION=("write a plan for a forward paper record of the flag-day straddle (rules frozen before any forward day)" if word == "POSITIVE"
                                    else "the flag stays a forecast of range only, used as a slice"),
               judged=gj, train_shown=groups(Xt, LO, HI, FOMC), by_year={y: groups(X[X.y == y], LO, HI, FOMC) for y in R1.YEARS},
               rows=X.to_dict(orient="records"))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    s = lambda b: "n %3d  bid/ask %+7.2f%% +- %5.2f [%+7.2f, %+7.2f]  mid %+7.2f%%  move/mid %.2f  intrinsic legs %d" % (  # noqa: E731
        b["bid_ask"]["n"], b["bid_ask"]["mean_pct"], b["bid_ask"]["se_pct"], b["bid_ask"]["lo95_pct"], b["bid_ask"]["hi95_pct"], b["mid_to_mid"]["mean_pct"],
        b["move_vs_mid"]["mean_move_over_mid"], b["legs_at_intrinsic"]) if b["bid_ask"].get("n", 0) > 1 else "n %d" % b["bid_ask"].get("n", 0)
    P("[run] days traded %d, entry mismatches %d" % (len(X), len(mismatch)))
    for nm, G in (("JUDGED", gj), ("train", out["train_shown"])) + tuple((y, out["by_year"][y]) for y in R1.YEARS):
        for k in ("top", "middle", "bottom", "all", "top_fed_days", "top_other_days"): P("[run] %-7s %-15s %s" % (nm, k, s(G[k])))
        P("[run] %-7s top-bottom      %s" % (nm, G["top_minus_bottom"]))
    P("[run] WORD %s -> %s" % (word, out["DECISION"]))
