#!/usr/bin/env python3
"""PREREG_2026-12-09_put-candidate-kept-back-slice1_v1.md: the part 5 CANDIDATE (busy hour + 'N2 RSI 1-hour turns low' down = one SPY same-day put,
2 strikes in the money, 60 minutes) on the FIRST THREE MONTHS of the kept-back year, 20 Nov 2025 - 19 Feb 2026. Owner, 9 Dec 2026: "Use one of the
reserve years 3 month first"; rule = the put, slice = Nov 2025 - Feb 2026 (both his choices). ONE read. Paper only; no order is ever placed.

Nothing new is fitted. Every piece is filed code, imported and not edited:
  hours   = hc_fwd_record_train2_v1.card (frozen hourly card, hc_frozen_v1.json) + hb_fwd_record_train2_v1.flag (frozen busy cut, hb_frozen_v1.json),
            selected exactly as pb_fwd_options_train2_v1.hours() selects them (busy, vote N2 down, finite entry and move, early-close hours out);
  pricing = hbp_train2_v1.day (the filed put pricing behind the 335 past puts), with its quote loader swapped IN MEMORY for one that reads the owner's
            own SPY chain (~/mm/in/owner_spy_chain_20251103_20261030, OPRA cbbo-1m, the same schema as the filed quote files). No quote is bought.
Modes:
  rehearse : seen days only (no reserved row can be read: HOLDOUT_READ is not set and every date is asserted open). Four checks, all must pass:
             R1 hours 1 Apr - 19 Nov 2025 against the filed rows of rdp_trades_v1.csv; R2 Oct-Dec 2023 hours priced through the filed quote path
             against the filed returns; R3 the owner-chain loader on 3 - 19 Nov 2025 prices every hour the filed run priced (SPY beside the filed
             SPX figure, description); R4 the owner-chain stamps against an independent pull of 4 Nov 2025 (must match; shifted by a minute must not).
  read     : the slice, once. Needs HOLDOUT_READ=1, a passed rehearsal of THIS file (checksum), and no result file.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore p5s_train2_v1.py <mode>"""
import glob, hashlib, json, os, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""    # read before sft (imported below) resets sys.argv
SWITCH = os.environ.pop("HOLDOUT_READ", None)                                  # taken out of the environment: sft (frozen, imported below) refuses to load with it set; not put back
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hb_fwd_record_train2_v1 as HB                                            # imported only: flag(), frozen(); it imports the card's recorder
import hbp_train2_v1 as PP                                                      # imported only: day() = the filed put pricing
import sfo_train2_v1 as O                                                       # reviewed: valid(), level(), osi()
import svs5_train2_v1 as S5                                                     # filed quote-day span and half days of the 2017-23 runs
HC = HB.HC; HOME = os.path.expanduser("~"); OWN = os.path.join(HOME, "mm", "in", "owner_spy_chain_20251103_20261030"); A12 = os.path.join(HERE, "ag_a12_dataset.npz")
RES = os.path.join(HERE, "p5s_result_v1.json"); TRD = os.path.join(HERE, "p5s_trades_v1.csv"); REH = os.path.join(HERE, "p5s_rehearsal_v1.json"); FILED = os.path.join(HERE, "rdp_trades_v1.csv")
NY = "America/New_York"; N2 = "N2 RSI 1-hour turns low"; LO, HI = 20251120, 20260219                     # the slice: the first three months of the kept-back stretch, both ends included
PAST_MEAN, PAST_SD, PAST_N = 5.87, 50.4, 335                                    # the filed past puts (rdp_trades_v1.csv, seen days): mean and spread of the % return
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()               # noqa: E731
iso = lambda d: "%s-%s-%s" % (str(int(d))[:4], str(int(d))[4:6], str(int(d))[6:8])   # noqa: E731
PINS = ["hbp_train2_v1.py", "sfi_train2_v1.py", "sfo_train2_v1.py", "sfc_train2_v1.py", "holdout_2021.py", "hb_fwd_record_train2_v1.py", "hc_fwd_record_train2_v1.py", "ag_a12_dataset.npz", "hc_frozen_v1.json", "hb_frozen_v1.json"]
pins = lambda: {f: sha(os.path.join(HERE, f)) for f in PINS}   # noqa: E731
FILED_LOAD = PP.I.load                                                          # the filed loader, kept so the rehearsal can price 2023 the filed way


def hours(lo, hi, hist):
    """every hour of days lo..hi that the rule trades: the frozen card and busy flag, selected as the forward put book selects them"""
    Z = HC.frozen(); ZB = HB.frozen()
    files = [f for f in sorted(glob.glob(os.path.join(HC.MOO, "*.parquet"))) if hist <= os.path.basename(f)[:7] <= iso(hi)[:7]]
    rth = HC.bars_frame(files, int(hist.replace("-", "")) * 100 + 1, hi); assert int(rth.di.max()) <= hi, "a bar after the last day was loaded"
    R = HC.card(A12, rth, lo, hi, Z); assert len(R) and int(R.d.min()) >= lo and int(R.d.max()) <= hi
    R = HB.flag(R, rth, ZB); days = int(R.d.nunique())
    A = R[(R.busy == 1) & np.isfinite(R.move_c) & (R[N2] == -1) & np.isfinite(R.entry)]; A = A[~((A.early_close == 1) & (A.t + 61 > 780))].copy()
    A["ds"] = [iso(d) for d in A.d]; return A.reset_index(drop=True), days, sorted(int(d) for d in R.d[R.early_close == 1].unique())


def owner_load(period, d, stamps):
    """the filed loader (sfi_train2_v1.load, SPY branch) line for line, reading the owner's chain file of the day; ts_recv is a column there, not the index"""
    assert period == "SPY"; f = os.path.join(OWN, "options", d + ".parquet"); assert os.path.exists(f), "no owner chain file for %s" % d
    Q = pd.read_parquet(f, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); root = "SPY"
    Q = Q.rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"}); s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(stamps) & (s.str[:6].str.strip() == root) & (s.str[6:12] == O.osi(d)); Q = Q[keep].copy(); s = s[keep]
    Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0)
    return Q.drop_duplicates(["cp", "K", "qm"])


COLS = ["ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_spread", "ITM_miss", "ATM", "why"]


def price(A, loader):
    """the filed put pricing on each hour of A; one day's quotes are read once"""
    PP.I.load = loader; res = []
    try:
        for ds, g in A.groupby("ds", sort=True): res += PP.day((ds, sorted(int(t) for t in g.t)))
    finally: PP.I.load = FILED_LOAD
    P = A.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1")
    for c in COLS:
        if c not in ("ITM_miss", "why"): P[c] = P[c].astype(float)
    return P


def manifest_ok(days):
    """the owner chain files used must be the files that were checked when they were copied (sha256 in manifest.csv)"""
    M = pd.read_csv(os.path.join(OWN, "manifest.csv")).set_index("date"); bad = [d for d in days if d not in M.index or sha(os.path.join(OWN, "options", d + ".parquet")) != M.sha256[d]]
    return bad


def summary(P):
    x = P[np.isfinite(P.ITM_at0)]; n = int(len(x)); out = dict(hours=int(len(P)), days=int(P.d.nunique()), with_entry=n, exit_missing=int((P.ITM_miss == "exit").sum()), entry_missing=int((P.ITM_miss == "entry").sum()),
                                                                no_quote=int(P.why.notna().sum()))
    if not n: return out
    v = x.ITM_at0.to_numpy(float); sold = -x.move_c.to_numpy(float) - 9.0
    out.update(main_raw=float(v.mean()), main_pct=round(float(v.mean()), 2), winners_pct=round(float((v > 0).mean() * 100)), median_pct=round(float(np.median(v)), 1), best_pct=round(float(v.max())), worst_pct=round(float(v.min())),
               usd_a_contract_mean=round(float(np.nanmean(np.where(np.isfinite(x.ITM_usd), x.ITM_usd, -(x.ITM_ask + PP.COMM) * 100))), 1), ask_mean=round(float(x.ITM_ask.mean()), 2), spread_pct_mean=round(float(x.ITM_spread.mean()), 2),
               atm_pct=round(float(x.ATM.mean()), 2) if x.ATM.notna().any() else None, shares_sold_after_cost_c=round(float(sold.mean()), 1), shares_sold_right_pct=round(float((x.move_c < 0).mean() * 100)),
               put_when_spy_fell=round(float(v[x.move_c.to_numpy() < 0].mean()), 1) if (x.move_c < 0).any() else None, put_when_spy_rose=round(float(v[x.move_c.to_numpy() >= 0].mean()), 1) if (x.move_c >= 0).any() else None,
               noise_width_pct=round(PAST_SD / np.sqrt(n), 1))
    return out


def word(s):
    """the reading, fixed before the read: this slice can speak against the past figure; it cannot confirm it"""
    n = s.get("with_entry", 0)
    if n < 6: return "TOO FEW"
    m = s["main_raw"]; floor = PAST_MEAN - 2.0 * PAST_SD / np.sqrt(n)
    return "IN LINE" if m > 0 else "CONTRADICTS" if m <= floor else "AGAINST, INSIDE THE NOISE"


def open_only(d, what):
    d = np.asarray(d).astype(np.int64); HO.refuse(d, what); assert HO.keep(d).all(), "a day outside the open data reached the rehearsal: %s" % what


if __name__ == "__main__":
    me = sha(os.path.abspath(__file__))
    if MODE == "rehearse":
        assert SWITCH != "1", "the rehearsal never runs with the read switch on"; out = dict(script_sha256=me, checks={})
        F = pd.read_csv(FILED)
        # R1: the hours, against the filed rows (1 Apr - 19 Nov 2025; the filed run priced SPX there and kept only its quote days, half days out)
        lo, hi = 20250401, 20251119; A, nd, early = hours(lo, hi, "2024-12"); open_only(A.d, "R1 hours"); qd = {O.di(d) for d in set(O.FILES) - O.HALF}; f = F[(F.d >= lo) & (F.d <= hi)]
        M = A[A.d.isin(qd)].merge(f[["d", "t", "rem", "rv60"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True); both = M[M._merge == "both"]
        r1 = dict(sessions=nd, my_hours=int(len(A)), my_hours_on_filed_quote_days=int(A.d.isin(qd).sum()), filed_rows=int(len(f)), both=int(len(both)), only_mine=int((M._merge == "left_only").sum()), only_filed=int((M._merge == "right_only").sum()),
                  max_move_diff_c=float((both.move_c - both.rem).abs().max()) if len(both) else None, max_rv60_rel_diff=float(((both.rv60 - both.rv60_filed).abs() / both.rv60_filed).max()) if len(both) else None, early_close_days=early)
        r1["PASS"] = bool(len(both) >= 10 and r1["only_mine"] == 0 and r1["only_filed"] == 0 and r1["max_move_diff_c"] < 1e-6 and r1["max_rv60_rel_diff"] < 1e-9); out["checks"]["R1 hours match the filed rows"] = r1
        # R2: Oct-Dec 2023 hours through the filed quote path, against the filed returns
        lo2, hi2 = 20231002, 20231229; A2, _, _ = hours(lo2, hi2, "2023-07"); open_only(A2.d, "R2 hours"); slo, shi = S5.SPAN["build"]
        files = {os.path.basename(x)[:10]: x for x in glob.glob(os.path.join(HOME, "mm", "in", "opra_0dte", "*.parquet")) if slo <= os.path.basename(x)[:10] <= shi}; PP.C.FILES = files
        A2 = A2[A2.ds.isin(sorted(set(files) - S5.HALF))].reset_index(drop=True); P2 = price(A2, FILED_LOAD); f2 = F[(F.d >= lo2) & (F.d <= hi2)]
        M2 = P2.merge(f2[["d", "t", "ITM", "ITM_at0", "ATM"]], on=["d", "t"], how="outer", suffixes=("", "_filed"), indicator=True); b2 = M2[M2._merge == "both"]
        same = lambda a, b: bool(((a - b).abs().fillna(0) < 1e-9).all() and (a.isna() == b.isna()).all())   # noqa: E731
        r2 = dict(my_hours=int(len(P2)), filed_rows=int(len(f2)), both=int(len(b2)), only_mine=int((M2._merge == "left_only").sum()), only_filed=int((M2._merge == "right_only").sum()),
                  ITM_same=same(b2.ITM, b2.ITM_filed), ITM_at0_same=same(b2.ITM_at0, b2.ITM_at0_filed), ATM_same=same(b2.ATM, b2.ATM_filed))
        r2["PASS"] = bool(len(b2) >= 8 and r2["only_mine"] == 0 and r2["only_filed"] == 0 and r2["ITM_same"] and r2["ITM_at0_same"] and r2["ATM_same"]); out["checks"]["R2 pricing path matches the filed returns"] = r2
        # R3: the owner-chain loader on the open days it covers (3 - 19 Nov 2025): every hour the filed run priced gets a price; SPY beside the filed SPX figure
        A3 = A[(A.d >= 20251103) & A.d.isin(qd)].reset_index(drop=True); open_only(A3.d, "R3 hours"); bad = manifest_ok(sorted(set(A3.ds))); P3 = price(A3, owner_load)
        M3 = P3.merge(f[["d", "t", "ITM", "ITM_at0"]], on=["d", "t"], how="inner", suffixes=("", "_spx"))
        r3 = dict(hours=int(len(A3)), manifest_mismatch=bad, spy_with_entry=int(np.isfinite(P3.ITM_at0).sum()), spx_filed_priced=int(np.isfinite(M3.ITM_at0_spx).sum()), spy_mean_pct=round(float(P3.ITM_at0.mean()), 2) if len(P3) else None,
                  spx_mean_pct=round(float(M3.ITM_at0_spx.mean()), 2) if len(M3) else None, same_sign=int((np.sign(M3.ITM_at0) == np.sign(M3.ITM_at0_spx)).sum()), why=P3.why.dropna().tolist())
        r3["PASS"] = bool(len(A3) >= 3 and not bad and r3["spy_with_entry"] >= r3["spx_filed_priced"] and r3["same_sign"] >= len(M3) - 1); out["checks"]["R3 owner chain prices the open hours"] = r3
        # R4: stamps. An independent pull (gcq_spy, the second friend's account) against the owner chain at the same minute, and one minute off (must fail).
        # The pull is filed under its signal day, 4 Nov 2025: its entry part holds quotes of 4 Nov, its close and morning parts quotes of 5 Nov.
        def match(part, day, shift):
            g = pd.read_parquet(os.path.join(HOME, "mm", "in", "gcq_spy", "2025-11-04_%s.parquet" % part)).drop_duplicates(["symbol", "hm"]); g["qm"] = g.hm.str[:2].astype(int) * 60 + g.hm.str[3:5].astype(int)
            Qo = pd.read_parquet(os.path.join(OWN, "options", day + ".parquet"), columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); Qo = Qo[Qo.symbol.isin(set(g.symbol))].copy()
            t = Qo.ts_recv.dt.tz_convert(NY); Qo["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int) + shift; Qo = Qo.drop_duplicates(["symbol", "qm"])
            J = g.merge(Qo[["symbol", "qm", "bid_px_00", "ask_px_00"]], on=["symbol", "qm"], how="left"); ok = ((J.bid.fillna(0) - J.bid_px_00.fillna(0)).abs() < 1e-9) & ((J.ask - J.ask_px_00).abs() < 1e-9)
            return int(len(J)), float(ok.mean())
        r4 = {}; open_only([20251104, 20251105], "R4 days")
        for part, day in (("entry", "2025-11-04"), ("close", "2025-11-05"), ("morning", "2025-11-05")):
            n, m0 = match(part, day, 0); _, m1 = match(part, day, 1); r4[part] = dict(day=day, rows=n, same_quote_share=round(m0, 4), same_quote_share_one_minute_off=round(m1, 4))
        r4["PASS"] = bool(all(v["rows"] >= 40 and v["same_quote_share"] >= 0.99 and v["same_quote_share_one_minute_off"] <= 0.80 for v in r4.values())); out["checks"]["R4 owner chain stamps"] = r4
        # R5: every session of the slice has an owner chain file listed once in the manifest (dates only: no bar, input or quote of the slice is read)
        sd = sorted({int(x) for x in np.load(A12)["dec_dt"] if LO <= int(x) <= HI}); Mf = pd.read_csv(os.path.join(OWN, "manifest.csv")); miss = [d for d in sd if (Mf.date == iso(d)).sum() != 1 or not os.path.exists(os.path.join(OWN, "options", iso(d) + ".parquet"))]
        out["checks"]["R5 slice sessions have a chain file"] = dict(sessions=len(sd), missing=miss, PASS=bool(len(sd) >= 55 and not miss)); out["pins"] = pins()
        out["PASS"] = bool(all(c["PASS"] for c in out["checks"].values())); print(json.dumps(out, indent=1, default=float)); json.dump(out, open(REH, "w"), indent=1, default=float)
    elif MODE == "read":
        START = RES + ".started"
        assert not os.path.exists(RES) and not os.path.exists(TRD) and not os.path.exists(START), "ONE read: a result, trade list or start marker exists"; assert SWITCH == "1", "the read needs HOLDOUT_READ=1 (owner's word of 9 Dec 2026)"
        assert os.path.exists(REH), "no rehearsal on file"; rh = json.load(open(REH)); assert rh["PASS"] and rh["script_sha256"] == me and rh["pins"] == pins(), "the rehearsal on file did not pass, or a file changed since it ran"
        A, nd, early = hours(LO, HI, "2025-07"); assert len(A) and ((A.d >= LO) & (A.d <= HI)).all(); bad = manifest_ok(sorted(set(A.ds))); assert not bad, "owner chain file differs from its manifest: %s" % bad
        with open(START, "x") as fh: fh.write(me)                           # from here on the read counts as made, whatever happens
        P = price(A, owner_load); P["month"] = P.d // 100; s = summary(P)
        out = dict(WORD=word(s), slice=[LO, HI], sessions=nd, early_close_days=early, script_sha256=me, hc_frozen_sha256=sha(HC.FROZEN), hb_frozen_sha256=sha(HB.FROZEN), past=dict(mean_pct=PAST_MEAN, sd_pct=PAST_SD, n=PAST_N),
                   contradiction_floor_pct=round(PAST_MEAN - 2.0 * PAST_SD / np.sqrt(max(s.get("with_entry", 0), 1)), 1), pooled=s, month={int(m): summary(g) for m, g in P.groupby("month")}, slot={int(t): summary(g) for t, g in P.groupby("t")},
                   trades=P[["d", "t", "move_c", "ITM_ask", "ITM_at0", "ITM_usd", "ITM_miss", "ATM", "why"]].to_dict("records"))
        P.to_csv(TRD, index=False); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); os.chmod(TRD, 0o444); print(json.dumps({k: v for k, v in out.items() if k != "trades"}, indent=1, default=float))
    else: sys.exit("mode: rehearse | read")
