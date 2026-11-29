"""OPT-B Part BI: McMillan's call + put credit spread on the fear dips (trigger A), against the lone call. Real SPY end-of-day quotes 2014-2025.
Entry / exit days frozen from Part BE (unchanged code). Laptop.
py -3.14 -I -X utf8 optB_partBI_call_plus_putspread_v1.py <anatomy dir> <spy option parquet>"""
import io, contextlib, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1:3]; OUT = os.path.join(A, "optB_out_v1")
LOG = open(os.path.join(OUT, "optB_partBI_run.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, c, TR, CO, vix = NS["d"], NS["c"], NS["TR"], NS["CO"], NS["vix"]
PATHS, DROPPED = NS["build_real"]("2014-01-02", "2025-12-23")
MINPX = 0.05; SIZE = 0.15; YEARS = 12.0
TRD = []
for p in PATHS:
    te = int(p["kb"])
    while te >= 1 and not np.isfinite(p["val"][te]):
        te -= 1
    if te >= 1:
        TRD.append(dict(i=p["i"], tg=p["tg"], te=te))
days = sorted({d[t["i"]] for t in TRD} | {d[t["i"] + t["te"]] for t in TRD})
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=ds.field("date").isin(days)).to_pandas().drop_duplicates()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
Q = Q.drop_duplicates(["date", "right", "expiry", "strike"]).set_index(["date", "right", "expiry", "strike"]).sort_index()


def q(date, right, ex, K):
    try:
        b, a = Q.loc[(date, right, ex, K), ["bid", "ask"]]
    except KeyError:
        return None
    b, a = float(b), float(a)
    if not (np.isfinite(b) and np.isfinite(a)) or a <= 0 or b < 0 or b > a:
        return None
    return b, a


def strikes(date, right, ex):
    try:
        ch = Q.loc[(date, right, ex)]
    except KeyError:
        return np.array([])
    ch = ch[(ch.ask > 0) & (ch.ask >= ch.bid)]
    return ch.index.values.astype(float)


CELLS = {"P": dict(call=1.05, sp=0.96, lp=0.92), "S1": dict(call=1.00, sp=0.96, lp=0.92), "S2": dict(call=1.05, sp=0.95, lp=0.90), "S3": dict(call=1.05, sp=0.96, lp=("usd", 5.0))}
ROWS = []; MISS = {k: 0 for k in CELLS}; FLOOR = {k: 0 for k in CELLS}
for t in TRD:
    i, tg, te = t["i"], t["tg"], t["te"]; R = TR[tg]; d0, d1 = d[i], d[i + te]; S0, S1 = float(c[i]), float(c[i + te])
    day = Q.loc[(d0, "call")]; ex = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d0)).days >= R["md"])[0]
    ck = strikes(d0, "call", ex); pk = strikes(d0, "put", ex)
    row = dict(entry=d0, exit=d1, year=d0[:4], tg=tg, S0=S0, S1=S1, vix0=float(vix[i]), ex=ex, dte=(pd.Timestamp(ex) - pd.Timestamp(d0)).days)

    def call_leg(mult):
        K = float(ck[np.argmin(np.abs(ck - mult * S0))]); e0 = q(d0, "call", ex, K); e1 = q(d1, "call", ex, K)
        if e0 is None or e1 is None or e0[1] < MINPX:
            return None
        return dict(K=K, ask0=e0[1], bid0=e0[0], bid1=e1[0], ask1=e1[1])

    for nm, m in (("call105", 1.05), ("call100", 1.00), ("own", R["m"])):
        L = call_leg(m)
        if L:
            row.update({f"{nm}_K": L["K"], f"{nm}_risk": L["ask0"], f"{nm}_pnl": L["bid1"] - L["ask0"] - 2 * CO, f"{nm}_r": (L["bid1"] - L["ask0"] - 2 * CO) / L["ask0"],
                        f"{nm}_mid": ((L["bid1"] + L["ask1"]) / 2 - (L["ask0"] + L["bid0"]) / 2) / ((L["ask0"] + L["bid0"]) / 2)})
    for key, cd in CELLS.items():
        L = call_leg(cd["call"])
        if L is None or not len(pk):
            MISS[key] += 1; continue
        Ks = float(pk[np.argmin(np.abs(pk - cd["sp"] * S0))])
        tgt = Ks - cd["lp"][1] if isinstance(cd["lp"], tuple) else cd["lp"] * S0
        below = pk[pk < Ks]
        if not len(below):
            MISS[key] += 1; continue
        Kl = float(below[np.argmin(np.abs(below - tgt))]); w = Ks - Kl
        s0, l0, s1, l1 = q(d0, "put", ex, Ks), q(d0, "put", ex, Kl), q(d1, "put", ex, Ks), q(d1, "put", ex, Kl)
        if None in (s0, l0, s1, l1) or w <= 0:
            MISS[key] += 1; continue
        credit = s0[0] - l0[1]; raw = s1[1] - l1[0]; cost = min(max(raw, 0.0), w); FLOOR[key] += int(cost != raw)
        cm = (s0[0] + s0[1]) / 2 - (l0[0] + l0[1]) / 2; xm = min(max((s1[0] + s1[1]) / 2 - (l1[0] + l1[1]) / 2, 0.0), w)
        risk = L["ask0"] + (w - credit); pnl = (L["bid1"] - L["ask0"]) + (credit - cost) - 6 * CO
        mid_pnl = ((L["bid1"] + L["ask1"]) / 2 - (L["ask0"] + L["bid0"]) / 2) + (cm - xm); mid_risk = (L["ask0"] + L["bid0"]) / 2 + (w - cm)
        row.update({f"{key}_Kc": L["K"], f"{key}_Ks": Ks, f"{key}_Kl": Kl, f"{key}_w": w, f"{key}_credit": credit, f"{key}_net_debit": L["ask0"] - credit, f"{key}_risk": risk,
                    f"{key}_pnl": pnl, f"{key}_r": pnl / risk, f"{key}_mid": mid_pnl / mid_risk, f"{key}_spread_pnl": credit - cost - 4 * CO})
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "optB_partBI_trades_v1.csv"), index=False)
rng = np.random.default_rng(25); NB = 10000


def summ(g, k):
    x = g[f"{k}_r"].dropna().values
    if len(x) < 3:
        return None
    return dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 1), median=round(100 * float(np.median(x)), 1), worst=round(100 * float(x.min()), 1),
                best=round(100 * float(x.max()), 1), mid=round(100 * float(g[f"{k}_mid"].dropna().mean()), 1), usd_unit=round(100 * float(g[f"{k}_pnl"].dropna().mean()), 0),
                risk_unit=round(100 * float(g[f"{k}_risk"].dropna().mean()), 0), risk_unit_max=round(100 * float(g[f"{k}_risk"].dropna().max()), 0),
                money15=round(float(np.log1p(SIZE * x).sum()) / YEARS * 100, 2), money15_usd_per=None)


def paired(g, k, base, q_lo):
    j = g[[f"{k}_r", f"{base}_r"]].dropna(); dlt = (j[f"{k}_r"] - j[f"{base}_r"]).values
    if len(dlt) < 5:
        return None
    bm = dlt[rng.integers(0, len(dlt), (NB, len(dlt)))].mean(1); wo2 = np.sort(dlt)[:-2].mean()
    return dict(n=int(len(dlt)), mean_diff=round(100 * float(dlt.mean()), 1), lb=round(100 * float(np.percentile(bm, q_lo)), 1), better=int((dlt > 0).sum()), wo2=round(100 * float(wo2), 1))


RES = dict(missing=MISS, floored=FLOOR, trades=len(T), dropped=DROPPED)
P(f"trades {len(T)} ({T.tg.value_counts().to_dict()}); cells not buildable {MISS}; put-spread exits floored / capped {FLOOR}")
for lab, m in (("TRIGGER A (fear, VIX >= 30) - the test", T.tg == "A"), ("TRIGGER B (deep, VIX < 30) - contrast only", T.tg == "B")):
    g = T[m]; P(f"\n=== {lab}: {len(g)} trades ===")
    for k, nm in (("call105", "lone call 1.05 x"), ("call100", "lone call at the money"), ("P", "P: 1.05 x call + puts 0.96 / 0.92"), ("S1", "S1: ATM call + puts 0.96 / 0.92"),
                  ("S2", "S2: 1.05 x call + puts 0.95 / 0.90"), ("S3", "S3: 1.05 x call + puts 0.96 / $5 wide")):
        s = summ(g, k); RES[f"{lab[:9]}_{k}"] = s
        if s:
            P(f"   {nm:38s} N {s['n']:2d} win {s['win']:5.1f}% | on capital at risk: mean {s['mean']:+7.1f}% median {s['median']:+7.1f}% worst {s['worst']:+7.1f}% best {s['best']:+7.1f}% (mid {s['mid']:+6.1f}%) | "
              f"${s['usd_unit']:+6.0f} a unit, capital ${s['risk_unit']:,.0f} (max ${s['risk_unit_max']:,.0f}) | money a year at 15%: {s['money15']:+6.2f}")
    for k, base in (("P", "call105"), ("S1", "call100"), ("S2", "call105"), ("S3", "call105")):
        pr = paired(g, k, base, 5 if k == "P" else 1.25); RES[f"{lab[:9]}_paired_{k}"] = pr
        if pr:
            P(f"   paired {k} minus {base}: mean {pr['mean_diff']:+6.1f} points of return on capital at risk, lower bound {pr['lb']:+6.1f} ({'95%' if k == 'P' else '98.75%'}), better on {pr['better']} of {pr['n']}, without its 2 best {pr['wo2']:+6.1f}")
    if lab.startswith("TRIGGER A"):
        j = g.dropna(subset=["P_r", "call105_r"])
        P(f"   P details: mean credit ${100 * j.P_credit.mean():.0f}, width ${100 * j.P_w.mean():,.0f}, net debit ${100 * j.P_net_debit.mean():.0f} against call ${100 * j.call105_risk.mean():.0f}; "
          f"put spread alone ${100 * j.P_spread_pnl.mean():+.0f} a unit, {100 * (j.P_spread_pnl > 0).mean():.0f}% winners; dollars a unit: P ${100 * j.P_pnl.mean():+.0f} vs call ${100 * j.call105_pnl.mean():+.0f}")
        P("   per trade (entry, VIX, call r, P r, P put-spread $ a unit, P capital $ a unit):")
        for _, r in j.iterrows():
            P(f"      {r.entry} VIX {r.vix0:5.1f} | call {100 * r.call105_r:+7.1f}% | P {100 * r.P_r:+7.1f}% | puts ${100 * r.P_spread_pnl:+6.0f} | capital ${100 * r.P_risk:,.0f} (call ${100 * r.call105_risk:,.0f})")
a = T[T.tg == "A"]; sP, sC, pr = RES["TRIGGER A_P"], RES["TRIGGER A_call105"], RES["TRIGGER A_paired_P"]
lead = bool(sP and sC and pr and sP["mean"] > sC["mean"] and pr["lb"] > 0 and sP["money15"] > sC["money15"] and pr["wo2"] > 0 and sP["worst"] >= sC["worst"])
RES["P_LEAD"] = lead
P(f"\nPRIMARY P is a LEAD: {lead}  (mean {sP['mean']} vs {sC['mean']}; paired bound {pr['lb']}; money a year {sP['money15']} vs {sC['money15']}; without 2 best {pr['wo2']}; worst {sP['worst']} vs {sC['worst']})")
json.dump(RES, open(os.path.join(OUT, "optB_partBI_result_v1.json"), "w"), indent=1, default=str)
P("done")
