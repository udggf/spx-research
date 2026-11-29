"""Stage 2 decision explorer: data builder (read-only; owner 23 Nov 2026: "I want to see what decisions it made from layer 1 to 9
on a certain point in time").

Nothing is refitted, re-chosen or re-scored. Sources:
- stage2_minute_out_v1: all-7-paths blotter + decision log (p_long, p_short, threshold, action at every 5-minute decision row),
  FROZEN_selected_inputs_v1.json (the 48 inputs each head of the final model kept);
- the audited minute matrix (path-independent inputs, the same values every path's model saw), local copy.
Days: every session on which at least one path traded (725). Output: stage2_explorer_v1/data/meta.json + y<year>.json.

python stage2_explorer_build_v1.py
"""
import json
import math
import os

import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
MM = os.path.join(AN, "..", "minute_matrix", "v1")
W1B = os.path.join(AN, "antigravity_replay", "wave1b_v1")
W1BX = os.path.join(AN, "antigravity_replay", "wave1b_extra_v1")
S2 = os.path.join(AN, "stage2_minute_out_v1")
OUT = os.path.join(AN, "stage2_explorer_v1", "data")
os.makedirs(OUT, exist_ok=True)
YEARS = list(range(2016, 2024))
K_TP = 1.5  # frozen Stage 2 design: SL = 1.0 x H_atr, TP = 1.5 x H_atr, both anchored at the fill
DIR_MARGIN = 0.04
TFS = ("1m", "15m", "1h", "4h", "daily")

# ---------------------------------------------------------------- readable inputs per decision row
# (key, label, layer, unit, decimals)
SCALARS = [
    ("B_minutes_to_close", "Minutes to the close", "base", "min", 0),
    ("vwap_bp", "Price vs session VWAP", "base", "bp", 1),
    ("B_gap_bp", "Opening gap", "base", "bp", 1),
    ("L1_state_1m", "1m", "L1s", "state", 0),
    ("L1_state_15m", "15m", "L1s", "state", 0),
    ("L1_state_1h", "1h", "L1s", "state", 0),
    ("L1_state_4h", "4h", "L1s", "state", 0),
    ("L1_state_daily", "daily", "L1s", "state", 0),
    ("L1_ruleA_15m", "15m", "L1a", "rule", 0),
    ("L1_ruleA_1h", "1h", "L1a", "rule", 0),
    ("L1_ruleA_4h", "4h", "L1a", "rule", 0),
    ("L1_ruleA_daily", "daily", "L1a", "rule", 0),
    ("L1_dH_bp_15m", "From last 15m swing high", "L1", "bp", 1),
    ("L1_dL_bp_15m", "From last 15m swing low", "L1", "bp", 1),
    ("L1_dH_bp_1h", "From last 1h swing high", "L1", "bp", 1),
    ("L1_dL_bp_1h", "From last 1h swing low", "L1", "bp", 1),
    ("L1_rv60_bp", "Realised vol, last 60 min", "L1", "bp", 1),
    ("L1_atr_bp_daily", "Daily ATR(14)", "L1", "bp", 1),
    ("L2_PDH_d_bp", "Previous day high", "L2", "bp", 1),
    ("L2_PDL_d_bp", "Previous day low", "L2", "bp", 1),
    ("L2_PDC_d_bp", "Previous day close", "L2", "bp", 1),
    ("L2_ORH_d_bp", "Opening-range high", "L2", "bp", 1),
    ("L2_ORL_d_bp", "Opening-range low", "L2", "bp", 1),
    ("L2_POC_d_bp", "Previous day POC", "L2", "bp", 1),
    ("L2_VAH_d_bp", "Previous day value-area high", "L2", "bp", 1),
    ("L2_VAL_d_bp", "Previous day value-area low", "L2", "bp", 1),
    ("L2_PWH_d_bp", "Previous week high", "L2", "bp", 1),
    ("L2_PWL_d_bp", "Previous week low", "L2", "bp", 1),
    ("L2_sw15m_up1_d_bp", "Nearest 15m swing level above", "L2", "bp", 1),
    ("L2_sw15m_dn1_d_bp", "Nearest 15m swing level below", "L2", "bp", 1),
    ("L2_sw1h_up1_d_bp", "Nearest 1h swing level above", "L2", "bp", 1),
    ("L2_sw1h_dn1_d_bp", "Nearest 1h swing level below", "L2", "bp", 1),
    ("L2_swdaily_up1_d_bp", "Nearest daily swing level above", "L2", "bp", 1),
    ("L2_swdaily_dn1_d_bp", "Nearest daily swing level below", "L2", "bp", 1),
    ("L3a_rvol_1m", "Relative volume, last 1m bar", "L3", "x", 2),
    ("L3a_rvol_15m", "Relative volume, last 15m bar", "L3", "x", 2),
    ("L3a_rvol_1h", "Relative volume, last 1h bar", "L3", "x", 2),
    ("L3a_xform_ratio_15m", "Forming 15m bar volume so far", "L3", "x", 2),
    ("L3d_rsi14_1m", "RSI(14), 1m", "L3", "", 1),
    ("L3d_vwap_z_1m", "VWAP z-score, 1m", "L3", "z", 2),
    ("L4_vix_prev", "VIX (previous close)", "L4", "", 2),
    ("L4_vix_pct252_prev", "VIX percentile, 1 year", "L4", "pct", 2),
    ("L4_B_cumrsi2_prev", "Cumulative RSI(2), daily", "L4", "", 1),
    ("L4_B_above200_prev", "Above the 200-day average", "L4", "yesno", 0),
    ("L4_opex_day", "Monthly options expiry day", "L4", "yesno", 0),
    ("L4_dow", "Weekday", "L4", "dow", 0),
]

NISON = {
    "HAM": ("hammer", 1), "HM": ("hanging man", -1), "HMp": ("hanging man, confirmed", -1), "BE": ("bullish engulfing", 1),
    "SE": ("bearish engulfing", -1), "DCC": ("dark-cloud cover", -1), "PRC": ("piercing pattern", 1), "MS": ("morning star", 1),
    "ES": ("evening star", -1), "DJS_T": ("doji star after a rise", -1), "DJS_B": ("doji star after a fall", 1),
    "SS": ("shooting star", -1), "IH": ("inverted hammer", 1), "IHp": ("inverted hammer, confirmed", 1),
    "HAR_B": ("bullish harami", 1), "HAR_S": ("bearish harami", -1), "HX_B": ("bullish harami cross", 1),
    "HX_S": ("bearish harami cross", -1), "TWT": ("tweezers top", -1), "TWB": ("tweezers bottom", 1),
    "BH_B": ("bullish belt-hold", 1), "BH_S": ("bearish belt-hold", -1), "UG2C": ("upside-gap two crows", -1),
    "3BC": ("three black crows", -1), "3WS": ("three white soldiers", 1), "CA_B": ("bullish counterattack", 1),
    "CA_S": ("bearish counterattack", -1), "RW": ("rising window", 1), "FW": ("falling window", -1),
    "R3M": ("rising three methods", 1), "F3M": ("falling three methods", -1), "SL_B": ("bullish separating line", 1),
    "SL_S": ("bearish separating line", -1), "DJ_N": ("northern doji", -1), "DJ_S": ("southern doji", 1),
    "LLD": ("long-legged doji", 0), "GD": ("gravestone doji", -1), "DD": ("dragonfly doji", 1), "TS_T": ("tri-star top", -1),
    "TS_B": ("tri-star bottom", 1), "x_3WSsym": ("three white soldiers (mirrored rule)", 1),
}
SEQ = {
    "SV": ("stopping volume", 1), "TV": ("topping-out volume", -1), "ST": ("successful test of supply", 1),
    "STx": ("failed test of supply", -1), "DT": ("successful test of demand", -1), "DTx": ("failed test of demand", 1),
    "WVm": ("higher high on lower wave volume", -1), "WVp": ("lower low on lower wave volume", 1),
    "SOTmh": ("up-thrust shortening, heavier volume", -1), "SOTml": ("up-thrust shortening, lighter volume", -1),
    "SOTph": ("down-thrust shortening, heavier volume", 1), "SOTpl": ("down-thrust shortening, lighter volume", 1),
    "NR4": ("narrowest range of 4", 0), "NR7": ("narrowest range of 7", 0), "ID": ("inside bar", 0),
    "IDNR4": ("inside bar + narrowest of 4", 0), "2NR": ("2 narrowing bars", 0), "3NR": ("3 narrowing bars", 0),
    "4NR": ("4 narrowing bars", 0), "8NR": ("8 narrowing bars", 0), "WS4": ("widest range of 4", 0),
    "WS7": ("widest range of 7", 0),
}
DAY_LEVELS = ["PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML", "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL"]
LEVEL_NAME = {"PDH": "previous day high", "PDL": "previous day low", "PDC": "previous day close", "ORH": "opening-range high",
              "ORL": "opening-range low", "PWH": "previous week high", "PWL": "previous week low",
              "PMH": "previous month high", "PML": "previous month low", "POC": "previous day POC",
              "VAH": "previous day value-area high", "VAL": "previous day value-area low", "wPOC": "previous week POC",
              "wVAH": "previous week value-area high", "wVAL": "previous week value-area low"}


def setup_label(s):
    """L4s setup code -> (family, readable, direction); direction from L4S_SETUP_DIRECTIONS_v1.csv when listed."""
    return s.replace("_", " ")


def tf_of(col):
    for tf in TFS:
        if f"_{tf}_" in col or col.endswith(f"_{tf}"):
            return tf
    return ""


def build_codes(cols_l3b, cols_l3c, cols_l4s, l4s_dir):
    """Every 'fired' code the page can list: (column, kind, label, tf, direction, layer)."""
    codes = []
    for c in cols_l3b:
        body = c[len("L3b_"):-len("_age")]
        code, tf = body.rsplit("_", 1)
        nm, d = NISON.get(code, (code, 0))
        codes.append(dict(col=c, kind="age", label=f"{nm}", tf=tf, dir=d, layer="L3", fam="candle"))
    for c in cols_l3c:
        if not (c.endswith("_age")):
            continue
        body = c[len("L3c_"):]
        if body.endswith("_c_age"):
            code_tf, what = body[:-len("_c_age")], "confirmed"
        elif body.endswith("_x_age"):
            code_tf, what = body[:-len("_x_age")], "climax failure"
        else:
            code_tf, what = body[:-len("_age")], ""
        if "_" not in code_tf:
            continue
        code, tf = code_tf.rsplit("_", 1)
        if tf not in TFS:
            continue
        nm, d = SEQ.get(code, (code, 0))
        if what == "climax failure":
            d = -d
        lab = nm + (f" ({what})" if what else "")
        codes.append(dict(col=c, kind="age", label=lab, tf=tf, dir=d, layer="L3", fam="volume"))
    for c in cols_l4s:
        body = c[len("L4s_"):-len("_age")]
        setup, tf = body.rsplit("_", 1)
        d = int(l4s_dir.get(c, 0))
        codes.append(dict(col=c, kind="age", label=setup_label(setup), tf=tf, dir=d, layer="L4", fam="setup"))
    for lv in DAY_LEVELS:
        for side, d, nm in ((1, 1, "tested from above"), (-1, -1, "tested from below")):
            codes.append(dict(col=f"L2_{lv}_touch", kind="touch", side=side, label=f"{LEVEL_NAME[lv]} {nm}", tf="5m",
                              dir=d, layer="L2", fam="touch"))
    for tf in ("15m", "1h", "4h", "daily"):
        for side, d, nm in ((1, 1, "tested from above"), (-1, -1, "tested from below")):
            codes.append(dict(col=f"L2_sw{tf}_touch", kind="touch", side=side, label=f"{tf} swing level {nm}", tf="5m",
                              dir=d, layer="L2", fam="touch"))
    return codes


def read_part(path, cols, dates):
    df = pd.read_parquet(path, columns=["date", "minute"] + cols, filters=[("date", "in", dates)])
    df["date"] = df["date"].astype(str)
    df["minute"] = df["minute"].astype(np.int16)
    return df


def rnd(v, k):
    if v is None or not np.isfinite(v):
        return None
    if k == 0:
        return int(round(float(v)))
    return round(float(v), k)


def main():
    # ---------------------------------------------------------------- trades and decisions
    B = pd.read_csv(os.path.join(S2, "stage2_all7paths_blotter_v1.csv"))
    D = pd.read_parquet(os.path.join(S2, "stage2_all7paths_decisions_v1.parquet"))
    D["date"] = D["date"].astype(str)
    frozen = json.load(open(os.path.join(S2, "FROZEN_selected_inputs_v1.json")))
    dirs = pd.read_csv(os.path.join(AN, "L4S_SETUP_DIRECTIONS_v1.csv"))
    l4s_dir = {r.column: (1 if str(r.dir).lower() in ("1", "long", "+1") else -1) for r in dirs.itertuples()}

    def hm(ts):
        h, m = ts[-5:].split(":")
        return int(h) * 60 + int(m)

    B["emin"] = B.entry_ts.map(hm)
    B["xmin"] = B.exit_ts.map(hm)
    B["dmin"] = B["decision_minute"].astype(int)
    dist = (B.entry_px - B.stop_px).abs()
    B["target_px"] = B.entry_px + B.side_num * K_TP * dist
    B["eq_before"] = B.equity_after - B.pnl_usd
    B["risk_pct"] = 100 * B.shares * dist / B.eq_before
    B["gross_usd"] = B.side_num * (B.exit_px - B.entry_px) * B.shares
    B["gross_bp"] = 1e4 * B.side_num * (B.exit_px - B.entry_px) / B.entry_px
    B["cost_bp"] = 1e4 * B.fees / B.shares / B.entry_px
    B["r_mult"] = B.pnl_usd / (B.shares * dist)
    B = B.sort_values(["path_id", "entry_date", "emin"]).reset_index(drop=True)
    days = sorted(B.entry_date.astype(str).unique())
    print(f"trades {len(B):,}; trade days {len(days)}")

    # threshold per (path, year)
    D["yr"] = D.date.str[:4]
    thr = D.groupby(["path_id", "yr"]).thr.first().unstack()
    # entry probability vs threshold (the margin the model cleared)
    ent = D[D.action.str.startswith("ENTER")].copy()
    ent["p_best"] = np.maximum(ent.p_long, ent.p_short)
    ent["over"] = ent.p_best - ent.thr

    act_code = {("CASH", "BELOW_THR"): 0, ("CASH", "BELOW_DIR_MARGIN"): 1, ("ENTER_LONG", "STAGE2_LONG"): 2,
                ("ENTER_SHORT", "STAGE2_SHORT"): 3, ("HOLD", "IN_POSITION_HOLD"): 4, ("EXIT", "target"): 5,
                ("STOP_EXIT_BAR", "STOP_HIT_ON_DECISION_BAR"): 6}
    D["a"] = [act_code.get((a, r), 7) for a, r in zip(D.action.values, D.reason.values)]
    assert (D["a"] < 7).all(), "unknown action/reason pair in the decision log"
    Dd = D[D.date.isin(set(days))]

    # ---------------------------------------------------------------- per-year matrix extraction
    codes = None
    scal_keys = [k for k, *_ in SCALARS]
    for y in YEARS:
        ydays = [d for d in days if d.startswith(str(y))]
        if not ydays:
            continue
        base = read_part(f"{MM}/base/{y}.parquet", ["B_open", "B_high", "B_low", "B_close", "B_half_day", "B_minutes_to_close",
                                                   "B_gap_bp", "B_vwap_hlc3"], ydays)
        parts = {"L1": [c for c in scal_keys if c.startswith("L1_")],
                 "L2": [c for c in scal_keys if c.startswith("L2_")] + [f"L2_{lv}_touch" for lv in DAY_LEVELS]
                       + [f"L2_sw{tf}_touch" for tf in ("15m", "1h", "4h", "daily")],
                 "L3a": [c for c in scal_keys if c.startswith("L3a_")],
                 "L4": [c for c in scal_keys if c.startswith("L4_")]}
        import pyarrow.parquet as pq
        cols_l3b = [c for c in pq.read_schema(f"{MM}/L3b/{y}.parquet").names if c.startswith("L3b_") and c.endswith("_age")]
        cols_l3c = [c for c in pq.read_schema(f"{MM}/L3c/{y}.parquet").names if c.startswith("L3c_") and c.endswith("_age")]
        cols_l4s = [c for c in pq.read_schema(f"{MM}/L4s/{y}.parquet").names if c.startswith("L4s_") and c.endswith("_age")]
        if codes is None:
            codes = build_codes(cols_l3b, cols_l3c, cols_l4s, l4s_dir)
        M = base
        for p, cols in parts.items():
            M = M.merge(read_part(f"{MM}/{p}/{y}.parquet", cols, ydays), on=["date", "minute"], how="left", validate="one_to_one")
        M = M.merge(read_part(f"{W1B}/{y}.parquet", ["L3d_rsi14_1m", "L3d_vwap_z_1m"], ydays), on=["date", "minute"],
                    how="left", validate="one_to_one")
        for p, cols in (("L3b", cols_l3b), ("L3c", cols_l3c), ("L4s", cols_l4s)):
            M = M.merge(read_part(f"{MM}/{p}/{y}.parquet", cols, ydays), on=["date", "minute"], how="left", validate="one_to_one")
        M["vwap_bp"] = 1e4 * (M.B_close - M.B_vwap_hlc3) / M.B_close
        M = M.sort_values(["date", "minute"]).reset_index(drop=True)

        out = {}
        for d, g in M.groupby("date", sort=True):
            g = g.set_index("minute")
            half = bool(g.B_half_day.max() > 0)
            last = 779 if half else 959
            bars = g.loc[570:last]
            o0 = int(round(float(bars.B_open.iloc[0]) * 100))
            enc = lambda s: [int(round(float(v) * 100)) - o0 for v in s.values]  # noqa: E731
            dd = Dd[Dd.date == d]
            dms = sorted(dd.minute.unique().astype(int).tolist())
            P, A = [], []
            for pid in range(7):
                q = dd[dd.path_id == pid].set_index("minute").reindex(dms)
                P.append([[int(round(v * 1000)) for v in q.p_long.values], [int(round(v * 1000)) for v in q.p_short.values]])
                A.append([int(v) for v in q.a.values])
            S = []
            for k, _, _, _, dec in SCALARS:
                S.append([rnd(v, dec) for v in g.loc[dms, k].values])
            F = []
            for m in dms:
                fired = []
                row = g.loc[m]
                win = g.loc[max(570, m - 4):m]
                for ci, c in enumerate(codes):
                    if c["kind"] == "age":
                        v = row[c["col"]]
                        if not np.isfinite(v):
                            continue
                        if (c["tf"] == "1m" and v <= 4) or (c["tf"] != "1m" and v == 0):
                            fired.append(ci)
                    else:
                        if (win[c["col"]].values == c["side"]).any():
                            fired.append(ci)
                F.append(fired)
            out[d] = dict(o0=o0, half=half, bars=[enc(bars.B_open), enc(bars.B_high), enc(bars.B_low), enc(bars.B_close)],
                          dm=dms, P=P, A=A, S=S, F=F)
        # one file per month (m2022-03.json) so the page fetches only what it shows (phones)
        for ym in sorted({d[:7] for d in out}):
            fn = os.path.join(OUT, f"m{ym}.json")
            with open(fn, "w") as fh:
                json.dump({d: v for d, v in out.items() if d.startswith(ym)}, fh, separators=(",", ":"))
        print(f"{y}: {len(out)} days, {len({d[:7] for d in out})} month files")

    # ---------------------------------------------------------------- meta
    tf_fields = ["path_id", "entry_date", "dmin", "emin", "xmin", "side_num", "entry_px", "exit_px", "shares", "size_frac",
                 "fees", "pnl_usd", "gross_usd", "gross_bp", "cost_bp", "r_mult", "mae_pct", "mfe_pct", "exit_reason",
                 "stop_px", "target_px", "model_prob", "eq_before", "risk_pct"]
    trades = []
    for r in B[tf_fields].itertuples(index=False):
        row = []
        for f, v in zip(tf_fields, r):
            if isinstance(v, (float, np.floating)):
                row.append(None if not math.isfinite(v) else round(float(v), 4))
            elif isinstance(v, (int, np.integer)):
                row.append(int(v))
            else:
                row.append(str(v))
        trades.append(row)
    paths = []
    for pid, g in B.groupby("path_id"):
        e = ent[ent.path_id == pid]
        paths.append(dict(id=int(pid), n=int(len(g)), pnl=round(float(g.pnl_usd.sum()), 2), win=round(float((g.pnl_usd > 0).mean()), 4),
                          gross_bp=round(float(g.gross_bp.mean()), 2), cost_bp=round(float(g.cost_bp.mean()), 2),
                          time_exit=round(float((g.exit_reason == "time_or_eod").mean()), 4),
                          thr={str(k): float(v) for k, v in thr.loc[pid].items()},
                          over_med=round(float(e.over.median()), 4)))

    def label_input(c):
        if c.startswith("HMM_"):
            return "Regime model (HMM) " + c[4:]
        if c.startswith("L3b_") and c.endswith("_age"):
            code, tf = c[4:-4].rsplit("_", 1)
            return f"Candle: {NISON.get(code, (code,))[0]} ({tf}) - bars since"
        if c.startswith("L3c_"):
            body = c[4:]
            for suf, what in (("_c_age", "bars since confirmed"), ("_x_age", "bars since climax failure"),
                              ("_age", "bars since"), ("_pend", "awaiting confirmation"), ("_cA", "against higher trend")):
                if body.endswith(suf):
                    code, tf = body[:-len(suf)].rsplit("_", 1)
                    return f"Volume/range: {SEQ.get(code, (code,))[0]} ({tf}) - {what}"
        if c.startswith("L4s_") and c.endswith("_age"):
            s, tf = c[4:-4].rsplit("_", 1)
            return f"Setup: {setup_label(s)} ({tf}) - bars since"
        for lv in DAY_LEVELS:
            if c == f"L2_{lv}_d_bp":
                return f"Level: distance to {LEVEL_NAME[lv]}"
        return c

    fz = {}
    for hn, lab in (("head_long_", "long"), ("head_short_", "short")):
        h = frozen[hn]
        gain = np.array(h["lgbm_gain"], dtype=float)
        order = np.argsort(-gain)
        tot = gain.sum() or 1.0
        fz[lab] = [dict(col=h["sel"][i], label=label_input(h["sel"][i]), gain=round(float(gain[i] / tot), 4),
                        lr=round(float(h["lr_coef"][i]), 4)) for i in order]
        fz[lab + "_weights"] = h["weights"]
    meta = dict(
        built="2026-11-23", fields=tf_fields, trades=trades, paths=paths, days=days,
        scalars=[dict(key=k, label=lab, layer=ly, unit=u) for k, lab, ly, u, _ in SCALARS],
        codes=[{k: v for k, v in c.items() if k in ("label", "tf", "dir", "layer", "fam")} for c in codes],
        frozen=fz, k_tp=K_TP, dir_margin=DIR_MARGIN,
        totals=dict(trades=int(len(B)), time_exit=round(float((B.exit_reason == "time_or_eod").mean()), 4),
                    stop=round(float((B.exit_reason == "stop").mean()), 4), target=round(float((B.exit_reason == "target").mean()), 4),
                    gross_bp=round(float(B.gross_bp.mean()), 2), cost_bp=round(float(B.cost_bp.mean()), 2),
                    win=round(float((B.pnl_usd > 0).mean()), 4), over_med=round(float(ent.over.median()), 4),
                    over_lt_1c=round(float((ent.over < 0.01).mean()), 4), entries=int(len(ent))),
    )
    with open(os.path.join(OUT, "meta.json"), "w") as fh:
        json.dump(meta, fh, separators=(",", ":"))
    print(f"meta: {os.path.getsize(os.path.join(OUT, 'meta.json')) / 1e6:.2f} MB; codes {len(codes)}")
    print(json.dumps(meta["totals"]))
    for p in paths:
        print(p)


if __name__ == "__main__":
    main()
