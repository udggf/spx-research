#!/usr/bin/env python3
"""PREREG_2026-12-09_research-batch1-15m-noise-band-and-5m-steady_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rb1_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
RES = os.path.join(HERE, "rb1_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build")
YEARS = ["2016", "2017", "2018", "2019", "2020", "2022", "2023"]; TRAIN = {"2016", "2018", "2020", "2023"}; JUDGED = ["2017", "2019", "2022"]


def load():
    parts = []
    for y in YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_volume", "B_half_day", "B_prev_close"])
        b["date"] = b.date.astype(str).str[:10]; b["di"] = b.date.str.replace("-", "").astype(np.int64); b = b[HO.keep(b.di.to_numpy())]; parts.append(b)
    base = pd.concat(parts, ignore_index=True); HO.refuse(base.di.to_numpy(), "rb1"); base = base[(base.minute >= 570) & (base.minute <= 959)]
    D = []
    for d, g in base.groupby("date", sort=True):
        a = np.full((5, 390), np.nan); i = g.minute.to_numpy(int) - 570
        for k, c in enumerate(("B_open", "B_high", "B_low", "B_close", "B_volume")): a[k, i] = g[c].to_numpy(float)
        D.append(dict(date=d, y=d[:4], half=bool(g.B_half_day.max() == 1), pc=float(g.B_prev_close.dropna().iloc[0]) if g.B_prev_close.notna().any() else np.nan, a=a))
    return D


def close_at(a, T):                       # close of the bar ending at clock minute T (minutes from midnight)
    return a[3, T - 571]


def score(rows):
    """rows: list of dicts with y, date, s (0/+1/-1), R1, R4. Returns per horizon, per split."""
    X = pd.DataFrame(rows); out = {}
    for h in ("R1", "R4"):
        o = {}
        for split, ys in (("train", sorted(TRAIN)), ("judged", JUDGED)):
            Z = X[X.y.isin(ys)]; legal = len(Z); C = Z[Z.s != 0].copy()
            C["hit"] = ((C.s * C[h]) > 0).astype(float); C["up"] = (C[h] > 0).astype(float)
            if len(C) == 0: o[split] = dict(legal=legal, calls=0); continue
            g = C.groupby("date").hit.agg(["sum", "size"]); p = g["sum"].sum() / g["size"].sum(); Dn = len(g)
            se = float(np.sqrt(Dn / (Dn - 1) * ((g["sum"] - p * g["size"]) ** 2).sum()) / g["size"].sum()) if Dn > 1 else np.nan
            e = dict(legal=legal, calls=int(len(C)), coverage=round(len(C) / legal, 4), right=round(float(p), 4), always_up=round(float(C.up.mean()), 4),
                     excess_pts=round(float(p - C.up.mean()) * 100, 2), active_days=Dn, se=round(se, 4), lcb95=round(float(p - 1.96 * se), 4),
                     up_share=round(float((C.s > 0).mean()), 4), up_right=round(float(C[C.s > 0].hit.mean()), 4) if (C.s > 0).any() else None,
                     down_right=round(float(C[C.s < 0].hit.mean()), 4) if (C.s < 0).any() else None,
                     years={y_: dict(n=int((C.y == y_).sum()), right=round(float(C[C.y == y_].hit.mean()), 4) if (C.y == y_).any() else None,
                                     always_up=round(float(C[C.y == y_].up.mean()), 4) if (C.y == y_).any() else None) for y_ in ys})
            o[split] = e
        J = o["judged"]
        o["WORD"] = ("PASS" if J.get("calls") and J["right"] >= 0.55 and J["excess_pts"] >= 2.0 and J["lcb95"] > 0.52 and J["coverage"] >= 0.10
                     and all((v["right"] or 0) >= 0.53 for v in J["years"].values()) else "FAIL")
        out["next_1_bar" if h == "R1" else "next_4_bars"] = o
    return out


def nb_path(D):
    rows = []; hist = {}                                   # slot -> list of |close/open0930 - 1| from earlier days
    for day in D:
        a = day["a"]; cap = 775 if day["half"] else 955; last = 765 if day["half"] else 945; o930 = a[0, 0]; pc = day["pc"]; todays = {}
        for T in range(585, last + 1, 15):                 # decision closes 09:45 .. 15:45 (12:45 half day)
            c = close_at(a, T); todays[T] = abs(c / o930 - 1) if np.isfinite(c) and np.isfinite(o930) else np.nan
            s = 0; h_ = [v for v in hist.get(T, []) if np.isfinite(v)][-14:]
            if T >= 600 and len(h_) == 14 and np.isfinite(c) and np.isfinite(pc):
                sig = float(np.mean(h_)); ub = max(o930, pc) * (1 + sig); lb = min(o930, pc) * (1 - sig)
                sd = 1 if c > ub else -1 if c < lb else 0
                i0 = T - 585                                # first minute index of the bar = (T-15) - 570
                c0 = a[0, i0]; cs = a[3, i0:i0 + 15]
                if sd and np.isfinite(c0) and np.all(np.isfinite(cs)):
                    r = np.diff(np.concatenate([[c0], cs])); g = np.maximum(0, sd * r); tot = np.abs(r).sum()
                    if sd * (c - c0) > 0 and g.sum() > 0 and g.max() / g.sum() <= 0.40 and tot > 0 and abs(c - c0) / tot >= 0.30: s = sd
            rows.append(dict(y=day["y"], date=day["date"], s=s, R1=close_at(a, min(T + 15, cap)) - c, R4=close_at(a, min(T + 60, cap)) - c))
        for T, v in todays.items(): hist.setdefault(T, []).append(v)
    return rows


def steady5(D):
    rows = []; hv = {}
    for day in D:
        a = day["a"]; cap = 775 if day["half"] else 955; last = 770 if day["half"] else 950; todays = {}
        for T in range(575, last + 1, 5):                  # decision closes 09:35 .. 15:50 (12:50 half day)
            i0 = T - 575; c0 = a[0, i0]; cs = a[3, i0:i0 + 5]; c = cs[-1]; v = np.nansum(a[4, i0:i0 + 5]); todays[T] = v
            hi = np.nanmax(a[1, i0:i0 + 5]); lo = np.nanmin(a[2, i0:i0 + 5]); s = 0; h_ = hv.get(T, [])[-20:]
            if len(h_) == 20 and np.isfinite(c0) and np.all(np.isfinite(cs)):
                d5 = c - c0
                if d5 != 0:
                    sd = 1 if d5 > 0 else -1; r = np.diff(np.concatenate([[c0], cs])); mv = float(np.median(h_))
                    ibs = (c - lo) / max(hi - lo, 0.01)
                    A = (np.sum(sd * r > 0) >= 3) and (np.max(sd * r) / abs(d5) <= 0.45)
                    B = mv > 0 and 0.95 < v / mv < 2.50
                    Cc = ibs >= 0.70 if sd > 0 else ibs <= 0.30
                    if A and B and Cc: s = sd
            rows.append(dict(y=day["y"], date=day["date"], s=s, R1=close_at(a, min(T + 5, cap)) - c, R4=close_at(a, min(T + 20, cap)) - c))
        for T, v in todays.items(): hv.setdefault(T, []).append(v)
    return rows


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = load()
    out = dict(days=len(D), half_days=sum(d["half"] for d in D), reads={"15M-NB-PATH": score(nb_path(D)), "5M-META-STEADY": score(steady5(D))})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
