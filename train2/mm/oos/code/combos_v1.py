import json, numpy as np, pandas as pd
A = pd.read_csv("all_sleeves_daily.csv", index_col=0); A.index = A.index.astype(str); SD = pd.read_csv("all_sleeves_side.csv", index_col=0)
SC = json.load(open("/home/replay/fwdTT/grand/grand_scales_v1.json"))["scale"]
T3 = pd.read_csv("/home/replay/mm/r3/out/r3_trades.csv"); f = T3[T3.setup.str.startswith("PAPER-ON-20a")]; SC["FOMC"] = 1 / f[f.date <= "2019-12-31"].pnl_bp.std(ddof=1)
yr = A.index.str[:4]
PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": (yr >= "2024") & (A.index < "2025-11-03"), "unseen year": A.index >= "2025-11-03"}
# trades per year
act = A.notna(); start = act & ~act.shift(1, fill_value=False)
tr = {}
for c in A.columns:
    n = start[c] if c == "DIP" else act[c]
    tr[c] = {p: round(float(n[m].sum() / (m.sum() / 252)), 1) for p, m in PER.items()}
tp = pd.DataFrame(tr).T; tp["history avg 2016-25"] = [round(float((start[c] if c == "DIP" else act[c])[A.index < "2025-11-03"].sum() / ((A.index < "2025-11-03").sum() / 252)), 1) for c in A.columns]
print("TRADES PER YEAR (DIP = trades; others = trade days)"); print(tp.to_string())
def book(cols, m):
    sc = np.array([SC[c] for c in cols]); w = sc / sc.sum(); r = A.loc[m, cols].fillna(0).values @ w / 1e4
    eq = np.cumprod(1 + r); dd = (eq / np.maximum.accumulate(eq) - 1).min(); yrs = m.sum() / 252
    return dict(ret_yr=round(float((eq[-1] ** (1 / yrs) - 1) * 100), 2), sharpe=round(float(r.mean() / r.std() * np.sqrt(252)), 2) if r.std() > 0 else 0, maxdd=round(float(dd * 100), 2))
others = [c for c in A.columns if c != "DIP"]
sets = {"DIP alone": ["DIP"]} | {f"DIP + {x}": ["DIP", x] for x in others} | {"DIP + GR3 + GR2 (no overnight shares)": ["DIP", "GR3", "GR2"], "DIP + NIGHT + GR3 (drift)": ["DIP", "NIGHT", "GR3"],
        "DIP + all 11 (= v2)": list(A.columns)}
rows = []
for nm, cols in sets.items():
    r = {"book": nm}
    for p, m in PER.items():
        b = book(cols, m); r[f"{p} %/yr"] = b["ret_yr"]; r[f"{p} Sh"] = b["sharpe"]; r[f"{p} DD"] = b["maxdd"]
    rows.append(r)
R = pd.DataFrame(rows); pd.set_option("display.width", 250); print(R.to_string(index=False))
tp.to_csv("trades_per_year.csv"); R.to_csv("dip_combos.csv", index=False)
