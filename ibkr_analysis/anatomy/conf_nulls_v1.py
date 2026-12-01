"""Shared scorer with honest controls, for any book of (date, minute, side) picks on real SPY 0DTE quotes. Runs in parallel parts on train2.
Rule: buy the at-the-money call (side +1) or put (-1) at the ask, sell at the bid 15 minutes later, one position at a time, no cap.
Controls (why four: Antigravity's 1 Dec audit showed the circular same-side shift leaks hindsight when sides follow the earlier move):
  against   same minutes, opposite side                      -> with-minus-against gap = direction skill net of costs
  flip      same minutes, each day's sides all kept or all flipped (coin per day)
  rside     minutes shifted within the day, side drawn at random per trade
  fwd / bwd minutes shifted later only / earlier only, same sides (bwd carries the hindsight; shown as a diagnostic)
  python conf_nulls_v1.py work <label> <i> <n>      python conf_nulls_v1.py combine <label>
labels: 9b = confluence v1 top 5%, 3 Nov 2025 - 30 Apr 2026 | c8:<preds.csv> = cycle 8 forecasts, 27 rules, Mar - Apr 2026"""
import sys, glob, zlib, pickle, numpy as np, pandas as pd, confluence_bench_v1 as B
EX = (None, -0.999, 15); NULLS = 200; _atm0 = B.atm; _ac = {}
def _atm(QQ, e, spot=None):
    if e not in _ac: _ac[e] = _atm0(QQ, e)
    return _ac[e]
B.atm = _atm


def books(label):
    if label in ("9b", "9conf"):                                                               # 9conf = the ONE read of the unread half, same frozen rule
        t0, t1, sp = ("2025-11-03", "2026-04-30", "2026-02-01") if label == "9b" else ("2026-05-01", "2026-10-30", "2026-08-01")
        P1 = pd.read_parquet("confluence_v1_preds.parquet"); return {"v1top5": B.picks(P1, "full", 0.05, t0, t1)}, sp
    if label.startswith("c19"):                                                                # c19 / c19d = strongest tenth; c19q05d = strongest 5% entered one minute later, etc.
        import re; mm = re.match(r"c19(?:q(\d+))?(d)?$", label); qq = int(mm.group(1)) / 100 if mm.group(1) else 0.10; dl = 1 if mm.group(2) else 0                                                               # cycle 19: 16-seed order-flow mean, strongest tenth (cut-off from the training days), Mar - Apr only; c19d enters one minute later
        P = pd.read_csv("cycle19_ens16_preds.csv"); cut = P[P.date <= "2026-02-28"].ens.abs().quantile(1 - qq); X = P[(P.date >= "2026-03-01") & (P.date <= "2026-04-30") & (P.ens.abs() >= cut)]
        return {f"ens16top{int(round(qq * 100)):02d}": pd.DataFrame(dict(date=X.date.values, e=X.e.values.astype(int) + dl, side=np.sign(X.ens.values).astype(int))).sort_values(["date", "e"])}, "2026-04-01"
    P = pd.read_csv(label.split(":", 1)[1]); X = P[(P.date >= "2026-03-01") & (P.date <= "2026-04-30")]; out = {}
    for m in ("flow", "chart", "both"):
        for h in (60, 300, 900):
            for b in (0.05, 0.10, 0.20):
                f = X[f"{m}_{h}"].values; sel = np.abs(f) >= b
                out[f"{m}_{h}s_{b:.2f}"] = pd.DataFrame(dict(date=X.date.values[sel], e=X.e.values[sel].astype(int), side=np.sign(f[sel]).astype(int))).sort_values(["date", "e"])
    return out, "2026-04-01"


def tag(label): return label.replace(":", "_").replace(".csv", "").replace("/", "_")


if sys.argv[1] == "work":
    label, i, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); BK, _ = books(label); days = sorted(set().union(*[set(c.date) for c in BK.values()]))[i::n]
    by = {k: dict(tuple(c.groupby("date"))) for k, c in BK.items()}
    res = {k: dict(days=[], **{f"{z}{w}": np.zeros(NULLS) for z in ("rside", "fwd", "bwd", "circ") for w in ("s", "c")}) for k in BK}
    for d in days:
        QQ = B.day_quotes(d, "spy")
        if QQ is None: continue
        _ac.clear(); pc = {}
        def gp(e, s):
            if (e, s) not in pc: pc[(e, s)] = B.price(QQ, e, s, EX, 10)
            return pc[(e, s)]
        def run(es, sd):
            out = []; busy = -1
            for e, s in zip(es, sd):
                if e <= busy: continue
                t = gp(int(e), int(s))
                if t is None: continue
                busy = t["exit_m"]; out.append((int(e), int(s), t["ret"], t["ret_mid"], t["prem"]))
            return out
        rg = np.random.default_rng(zlib.crc32(d.encode())); shifts = rg.integers(15, 330, NULLS)
        for k, R in res.items():
            g = by[k].get(d)
            if g is None: continue
            es, sd = g.e.values, g.side.values; w = run(es, sd); a = run(es, -sd); R["days"].append((d, w, [x[2] for x in a]))
            for j in range(NULLS):
                e2 = 585 + (es - 585 + int(shifts[j])) % 346; o = np.argsort(e2); e2o, sdo, f = e2[o], sd[o], (e2 > es)[o]
                for z, rr in (("rside", run(e2o, rg.choice((-1, 1), len(sd)))), ("fwd", run(e2o[f], sdo[f])), ("bwd", run(e2o[~f], sdo[~f])), ("circ", run(e2o, sdo))):
                    R[z + "s"][j] += sum(x[2] for x in rr); R[z + "c"][j] += len(rr)
        print(label, i, d, flush=True)
    pickle.dump(res, open(f"cn_{tag(label)}_{i}.pkl", "wb")); print("PART DONE", label, i, flush=True)
else:
    label = sys.argv[2]; BK, split = books(label); parts = sorted(glob.glob(f"cn_{tag(label)}_*.pkl")); res = None
    for f in parts:
        r = pickle.load(open(f, "rb"))
        if res is None: res = r; continue
        for k in r:
            res[k]["days"] += r[k]["days"]
            for z in r[k]:
                if z != "days": res[k][z] += r[k][z]
    def clt(day_lists):
        allr = np.array([x for dl in day_lists for x in dl], float); G = len(day_lists)
        if len(allr) < 5 or G < 3: return float("nan")
        mu = allr.mean(); rs = np.array([sum(x - mu for x in dl) for dl in day_lists]); se = np.sqrt(G / (G - 1) * (rs ** 2).sum() / len(allr) ** 2)
        return mu / se if se > 0 else float("nan")
    print(f"{label}: {len(parts)} parts. All figures are % of premium per trade, bought at the ask and sold at the bid. p = share of null draws at or above the real mean.")
    print("rule | trades days | WITH mean (mid) | w/o best 3 | halves | t | AGAINST | gap (t) | flip p | random-side null mean sd p | later-only mean p | earlier-only | circular mean p")
    rows = []; rg = np.random.default_rng(11)
    for k, R in res.items():
        D = sorted(R["days"]); W = [[x[2] for x in w] for _, w, _ in D]; A = [a for _, _, a in D]; r = np.sort(np.array([x for w in W for x in w]))
        if len(r) < 10: print(f"{k:16s} | n {len(r)}"); continue
        T = pd.DataFrame([(d, *x) for d, w, _ in D for x in w], columns=["date", "e", "side", "ret", "mid", "prem"]); T.to_csv(f"cn_{tag(label)}_{k}_trades.csv", index=False)
        mu = r.mean(); am = np.mean([x for a in A for x in a]); ws = np.array([sum(w) for w in W]); wc = np.array([len(w) for w in W]); As = np.array([sum(a) for a in A]); acn = np.array([len(a) for a in A])
        u = (ws - mu * wc) / wc.sum() - (As - am * acn) / max(acn.sum(), 1); gt = (mu - am) / np.sqrt(len(D) / (len(D) - 1) * (u ** 2).sum())   # day-clustered t of (with - against)
        fl = rg.integers(0, 2, (5000, len(D))).astype(bool); fm = np.where(fl, ws, As).sum(1) / np.maximum(np.where(fl, wc, acn).sum(1), 1)
        nm = {z: R[z + "s"] / np.maximum(R[z + "c"], 1) for z in ("rside", "fwd", "bwd", "circ")}
        print(f"{k:16s} | {len(r):5d} {len(D):3d} | {mu:+6.2f}% ({T.mid.mean():+5.2f}%) | {r[:-3].mean():+6.2f}% | {T[T.date < split].ret.mean():+5.2f}% / {T[T.date >= split].ret.mean():+5.2f}% | {clt(W):+5.2f} | "
              f"{am:+6.2f}% | {mu - am:+5.2f} ({gt:+5.2f}) | {(fm >= mu).mean():.3f} | {nm['rside'].mean():+5.2f}% {nm['rside'].std():.2f} {(nm['rside'] >= mu).mean():.3f} | "
              f"{nm['fwd'].mean():+5.2f}% {(nm['fwd'] >= mu).mean():.3f} | {nm['bwd'].mean():+5.2f}% | {nm['circ'].mean():+5.2f}% {(nm['circ'] >= mu).mean():.3f}")
        if len(BK) == 1:
            net = T.ret - 1.40 / T.prem; print(f"   after $1.40 commission a round trip: {net.mean():+.2f}% a trade (mean premium ${T.prem.mean() * 100:.0f} a contract), w/o best 3 {np.sort(net.values)[:-3].mean():+.2f}%, total ${(T.ret * T.prem - 1.40).sum():+,.0f} for one contract a trade, trades a day {len(T) / T.date.nunique():.1f}")
            print("   calls " + f"{T[T.side > 0].ret.mean():+.2f}% (n {int((T.side > 0).sum())}) puts {T[T.side < 0].ret.mean():+.2f}% (n {int((T.side < 0).sum())})"
                  + " | by hour: " + ", ".join(f"{h}h {g.ret.mean():+.1f}% (n {len(g)})" for h, g in T.groupby(T.e // 60)))
