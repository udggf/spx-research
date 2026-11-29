"""Route 2: SPY order book (1-second BBO) against the next 1-300 seconds (PREREG_2026-11-26_orderbook-seconds_v1.md). Laptop:
py -3.14 -I -X utf8 orderbook_seconds_v1.py <spy bbo-1s dir> <out dir>"""
import glob, json, os, sys
import numpy as np, pandas as pd, pyarrow.csv as pcsv

SRC, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "orderbook_seconds.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


HZ = (1, 5, 30, 60, 300); FEATS = ["imb", "micro", "ofi5", "ofi30", "mom5", "mom30"]; parts = []
files = sorted(glob.glob(os.path.join(SRC, "equs-mini-*.bbo-1s.csv.zst")))
for f in files:
    t = pcsv.read_csv(f, read_options=pcsv.ReadOptions(block_size=1 << 24), convert_options=pcsv.ConvertOptions(include_columns=["ts_recv", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"])).to_pandas()
    ts = pd.to_datetime(t.ts_recv, utc=True).dt.tz_convert("America/New_York"); t["s"] = ts.dt.hour * 3600 + ts.dt.minute * 60 + ts.dt.second
    t = t[(t.s >= 9 * 3600 + 30 * 60) & (t.s <= 16 * 3600)].drop_duplicates("s", keep="last").set_index("s").reindex(range(9 * 3600 + 30 * 60, 16 * 3600 + 1)).ffill()
    b, a, bs, as_ = t.bid_px_00.values, t.ask_px_00.values, t.bid_sz_00.values.astype(float), t.ask_sz_00.values.astype(float)
    ok = np.isfinite(b) & np.isfinite(a) & (a > b) & (bs > 0) & (as_ > 0)
    mid = (a + b) / 2; spr = a - b
    imb = (bs - as_) / (bs + as_); micro = ((b * as_ + a * bs) / (bs + as_) - mid) / np.where(spr > 0, spr, np.nan)
    db, da = np.r_[np.nan, np.diff(b)], np.r_[np.nan, np.diff(a)]
    e_b = np.where(db > 0, bs, np.where(db == 0, np.r_[np.nan, np.diff(bs)], -np.r_[np.nan, bs[:-1]]))
    e_a = np.where(da < 0, as_, np.where(da == 0, np.r_[np.nan, np.diff(as_)], -np.r_[np.nan, as_[:-1]]))
    e = np.nan_to_num(e_b) - np.nan_to_num(e_a); cs = np.cumsum(e)
    ofi = lambda w: (cs - np.r_[np.zeros(w), cs[:-w]]) / pd.Series(bs + as_).rolling(300, min_periods=30).mean().values  # noqa: E731
    mom = lambda w: (mid - np.r_[np.full(w, np.nan), mid[:-w]]) * 100  # noqa: E731
    D = pd.DataFrame(dict(day=os.path.basename(f)[10:18], s=np.arange(len(mid)) + 9 * 3600 + 30 * 60, imb=imb, micro=micro, ofi5=ofi(5), ofi30=ofi(30), mom5=mom(5), mom30=mom(30), spr=spr * 100, ok=ok))
    for h in HZ:
        D[f"y{h}"] = (np.r_[mid[h:], np.full(h, np.nan)] - mid) * 100            # cents
    D = D[(D.s >= 9 * 3600 + 35 * 60) & (D.s <= 15 * 3600 + 55 * 60) & D.ok]
    parts.append(D.astype({c: np.float32 for c in FEATS + [f"y{h}" for h in HZ] + ["spr"]}))
A = pd.concat(parts, ignore_index=True); days = sorted(A.day.unique()); fit = A.day <= "20260731"; red = ~fit
P(f"days {len(days)} ({days[0]} .. {days[-1]}), seconds {len(A):,}; fit days {A[fit].day.nunique()}, read days {A[red].day.nunique()}; median quoted spread {A.spr.median():.2f} c")
dmap = {d: i for i, d in enumerate(days)}; dayid = A.day.map(dmap).values; rng = np.random.default_rng(26)


def auc(y, s):
    r = pd.Series(s).rank().values; pos = y > 0; n1, n0 = pos.sum(), (~pos).sum()
    return float((r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else np.nan


mu = A.loc[fit, FEATS].mean(); sd = A.loc[fit, FEATS].std().replace(0, 1); Z = ((A[FEATS] - mu) / sd).clip(-6, 6).fillna(0).values
RES = {}
for h in HZ:
    y = A[f"y{h}"].values; mv = np.isfinite(y) & (y != 0)
    tf, tr = mv & fit.values, mv & red.values
    w = np.linalg.lstsq(np.c_[np.ones(tf.sum()), Z[tf]], np.sign(y[tf]), rcond=None)[0]; score = np.c_[np.ones(len(A)), Z] @ w
    a = auc(y[tr], score[tr])
    sub = np.where(tr)[0]; ud = np.unique(dayid[sub]); bs_ = []
    pos = {d: sub[dayid[sub] == d] for d in ud}
    for _ in range(200):
        pick = np.concatenate([pos[d] for d in rng.choice(ud, len(ud))]); bs_.append(auc(y[pick], score[pick]))
    single = {}
    for j, f_ in enumerate(FEATS):
        x = A[f_].values; okx = np.isfinite(x)
        sgn = 1 if auc(y[tf & okx], x[tf & okx]) >= 0.5 else -1
        single[f_] = round(auc(y[tr & okx], sgn * x[tr & okx]), 4)
    hi = tr & (score >= np.quantile(score[tr], 0.95)); lo = tr & (score <= np.quantile(score[tr], 0.05))
    RES[f"{h}s"] = dict(auc=round(a, 4), ci=[round(float(v), 4) for v in np.percentile(bs_, [2.5, 97.5])], moving_share=round(float(mv[red.values].mean()), 3),
                        abs_move_c=round(float(np.abs(y[tr]).mean()), 3), top5_move_c=round(float(y[hi].mean()), 3), bottom5_move_c=round(float(y[lo].mean()), 3),
                        top5_up=round(float((y[hi] > 0).mean()), 4), single=single, weights=dict(zip(FEATS, np.round(w[1:], 4).tolist())))
    r = RES[f"{h}s"]
    P(f"next {h:3d} s: AUC {r['auc']:.4f} {r['ci']} | mid moves in {100 * r['moving_share']:.0f}% of seconds, average |move| {r['abs_move_c']:.2f} c | most confident 5% up-calls: "
      f"up {100 * r['top5_up']:.1f}%, average {r['top5_move_c']:+.3f} c; down-calls {r['bottom5_move_c']:+.3f} c | each input alone {single}")
RES["PASS"] = {k: bool(v["auc"] >= 0.60 and v["ci"][0] > 0.5) for k, v in RES.items() if k.endswith("s")}
P(f"\nPASSES (AUC >= 0.60, interval above 0.50): {RES['PASS']}"); json.dump(RES, open(os.path.join(OUT, "orderbook_seconds_result.json"), "w"), indent=1)
