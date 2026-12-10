#!/usr/bin/env python3
"""PREREG_2026-12-09_put-g4-faithful_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pg4_train2_v1.py"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm"))
import holdout_2021 as HO
import pig_train2_v1 as P                                                  # PER, cell()
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES   # the filed G4 run's early-close list
RES = os.path.join(HERE, "pg4_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build"); H = 60
YEARS = ["2016", "2017", "2018", "2019", "2020", "2022", "2023", "2024", "2025"]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    parts = []
    for y in YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"])
        b["st15"] = pd.read_parquet(os.path.join(BD, "L1", f"{y}.parquet"), columns=["L1_state_15m"]).L1_state_15m.values
        b["date"] = b.date.astype(str).str[:10]; b["di"] = b.date.str.replace("-", "").astype(np.int64); b = b[HO.keep(b.di.to_numpy())]; parts.append(b)
    base = pd.concat(parts, ignore_index=True); HO.refuse(base.di.to_numpy(), "pg4 build"); base["minute"] = base.minute.astype(int)
    early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
    CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
    ST = {d: g.set_index("minute").st15.sort_index() for d, g in base.groupby("date")}

    def eff(d_, m_):
        s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0.0
        return abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan
    # grid exactly as filed (dord over the kept days; 2021 absent, so offsets after 2020 differ from the filed run: stated, not a choice of outcome)
    ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
    R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True); R["d"] = np.sign(R.st15.values)
    R["er"] = [eff(d_, m_) for d_, m_ in zip(R.date, R.minute)]
    R["r"] = [float(CL[d_].get(m_ + H, np.nan) / CL[d_].get(m_, np.nan) - 1) for d_, m_ in zip(R.date, R.minute)]
    R["hit"] = np.where((R.d != 0) & np.isfinite(R.r), (R.d * R.r > 0).astype(float), np.nan)
    fit = R.date.str[:4] <= "2019"
    # record at every grid row, as filed
    rec = np.full(len(R), np.nan); past = deque(maxlen=20); pend = deque()
    for i, (d_, m_, hit) in enumerate(zip(R.date.values, R.minute.values, R.hit.values)):
        while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and pend[0][1] + H <= m_)): past.append(pend.popleft()[2])
        if len(past) == 20: rec[i] = np.mean(past)
        if np.isfinite(hit): pend.append((d_, m_, hit))
    R["rec"] = rec; c1 = float(np.nanquantile(R.loc[fit, "rec"], 2 / 3)); c2 = float(np.nanquantile(R.loc[fit, "er"], 2 / 3))
    # the puts: everything read at build minute t-1
    T = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); HO.refuse(T.d.to_numpy(), "pg4 rows"); assert HO.keep(T.d.to_numpy()).all()
    T = T[np.isfinite(T.ITM_at0)].reset_index(drop=True); T["date"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]
    out_rec, out_er, out_st = [], [], []
    for d_, t in zip(T.date, T.t.astype(int)):
        m_ = t - 1
        if d_ not in CL or d_ in early: out_rec.append(np.nan); out_er.append(np.nan); out_st.append(np.nan); continue
        sel = R[((R.date < d_) | ((R.date == d_) & (R.minute + H <= m_))) & R.hit.notna()]
        out_rec.append(float(sel.hit.iloc[-20:].mean()) if len(sel) >= 20 else np.nan); out_er.append(eff(d_, m_)); v = ST[d_].get(m_, np.nan); out_st.append(float(np.sign(v)) if np.isfinite(v) else np.nan)
    T["rec"], T["er"], T["st"] = out_rec, out_er, out_st
    have = T.rec.notna() & T.er.notna() & T.st.notna(); T["G4_ON"] = np.where(have, ((T.rec >= c1) & (T.er >= c2)).astype(float), np.nan)
    T["STATE_DOWN"] = np.where(T.st.notna(), (T.st == -1).astype(float), np.nan); T["G4_DOWN"] = np.where(have, ((T.G4_ON == 1) & (T.st == -1)).astype(float), np.nan)
    filed = json.load(open(os.path.join(HERE, "optB_out_v1", "trend_when_it_works_v1.json"))) if os.path.exists(os.path.join(HERE, "optB_out_v1", "trend_when_it_works_v1.json")) else None
    out = dict(rows=int(len(T)), no_build_row=int((~have).sum()), cuts=dict(record=round(c1, 4), efficiency=round(c2, 4)), filed_json_found=filed is not None,
               grid_rows=int(len(R)), grid_hit_2016_19=round(float(R.loc[fit, "hit"].mean()), 4), all=P.cell(T[have]), readings={})
    for k in ("G4_DOWN", "STATE_DOWN", "G4_ON"):
        X = T[T[k].notna()]; kp, dr = X[X[k] == 1], X[X[k] == 0]; a, b = P.cell(kp), P.cell(dr)
        per = {p: dict(kept=P.cell(kp[kp.per == p]), dropped=P.cell(dr[dr.per == p])) for p in P.PER}
        base_ = dict(kept=a, dropped=b, share_on_pct=round(float(len(kp) / max(len(X), 1) * 100)), periods=per)
        if a["n"] < 40 or b["n"] < 40: out["readings"][k] = dict(WORD="TOO FEW", **base_); continue
        z = (a["mean"] - b["mean"]) / np.hypot(a["se"], b["se"])
        above = sum((v["kept"].get("mean") is not None and v["dropped"].get("mean") is not None and v["kept"]["mean"] > v["dropped"]["mean"]) for v in per.values())
        pos = all((v["kept"]["mean"] or 0) > 0 for v in per.values() if v["kept"]["n"] >= 10)
        word = ("IMPROVES" if z >= 2.4 and a["n"] >= 60 and pos and above >= 3 else "LEAN" if z >= 1.5 and above >= 3 else "WORSE" if z <= -1.5 else "SAME")
        out["readings"][k] = dict(WORD=word, z=round(float(z), 2), periods_kept_above=int(above), kept_positive_every_period=bool(pos),
                                  years={int(y): dict(kept=P.cell(g[g[k] == 1]), dropped=P.cell(g[g[k] == 0])) for y, g in X.groupby(X.d // 10000)}, **base_)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
