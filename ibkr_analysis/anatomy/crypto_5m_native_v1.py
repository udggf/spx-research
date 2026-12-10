"""PREREG_2026-12-09_crypto-5m-native-inputs-bigger-trees_v1.md: 5-minute-native inputs (last 10 minutes second by second) and tree size chosen on
held-back 2025; N1 native only, N2 native + v2 + M3 1m / 5m inputs; judged against M3-5m on Mar - Oct 2026. train2 ~/mm/crypto1s."""
import os
import numpy as np

src = open(os.path.expanduser("~/mm/crypto1s/crypto_5m_m3inputs_v1.py")).read()
exec(src.split("v2 = xgb.XGBClassifier(); v2.load_model")[0])   # noqa: S102  ALL (v2 + M3 inputs), windows(), M3, FEATS, VOTES, NEG_V2, M3F, HOME, E


def sec_arrays(coin, d0, d1, root):
    days = [d0 - dt.timedelta(days=1) + dt.timedelta(days=i) for i in range((d1 - d0).days + 2)]
    fs = [f"{root}/{coin}/{d.isoformat()}.parquet" for d in days]
    d = pd.concat([pd.read_parquet(f) for f in fs if os.path.exists(f)]).drop_duplicates("ts").sort_values("ts")
    t_lo = int(d.ts.min()); n = int(d.ts.max()) - t_lo + 1
    mid = np.full(n, np.nan); vol = np.zeros(n)
    mid[d.ts.values - t_lo] = ((d.high + d.low) / 2).values; vol[d.ts.values - t_lo] = d.volume.values
    mid = pd.Series(mid).ffill().values
    return t_lo, mid, vol


def native(coin, d0, d1, root=HOME):
    t_lo, mid, vol = sec_arrays(coin, d0, d1, root)
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()),
                    int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 300)
    last = t0s - 6 - t_lo                         # index of the last second known 5 s before the open (second t0-6 .. t0-5)
    ok = (last - 599 >= 0) & (last < len(mid))
    t0s, last = t0s[ok], last[ok]
    ix = last[:, None] - np.arange(599, -1, -1)[None, :]
    M = np.log(mid[ix]) * 1e4; V = vol[ix]          # 600 seconds, last column = t0-6
    lr = np.diff(M, axis=1)
    rv = np.maximum(np.nanstd(lr[:, -300:], axis=1), 0.05)
    F = pd.DataFrame({"coin": coin, "t0": t0s})
    p = M[:, -1]; sa = M[:, -55:].mean(1)
    F["hs_bp"] = p - sa; F["hs_z"] = (p - sa) / (rv * np.sqrt(30))
    for k in (10, 20, 30, 60): F[f"s_r{k}"] = (p - M[:, -1 - k]) / (rv * np.sqrt(k))
    x = np.arange(60) - 29.5; F["s_slope60"] = (M[:, -60:] @ x) / (x ** 2).sum() / rv
    F["s_updn60"] = np.sign(lr[:, -59:]).sum(1) / 59
    for k in (60, 300):
        hi, lo = M[:, -k:].max(1), M[:, -k:].min(1); F[f"s_pos{k}"] = np.where(hi > lo, (p - (hi + lo) / 2) / np.where(hi > lo, hi - lo, 1), 0.0)
    F["s_prevw"] = (sa - M[:, 245:305].mean(1)) / (rv * np.sqrt(300))
    for size, cnt in ((10, 6), (30, 4)):
        for j in range(cnt):
            b = M[:, 600 - size * (j + 1): 600 - size * j]; o, c, h, l = b[:, 0], b[:, -1], b.max(1), b.min(1)
            F[f"c{size}_{j}_body"] = (c - o) / (rv * np.sqrt(size))
            F[f"c{size}_{j}_wbal"] = np.where(h > l, ((np.minimum(o, c) - l) - (h - np.maximum(o, c))) / np.where(h > l, h - l, 1), 0.0)
    eps = 1e-9
    F["u_vol60"] = np.log((V[:, -60:].sum(1) + eps) / (V.sum(1) / 10 + eps)); F["u_vol10"] = np.log((V[:, -10:].sum(1) * 6 + eps) / (V[:, -60:].sum(1) + eps))
    F["s_vsign60"] = (V[:, -59:] * np.sign(lr[:, -59:])).sum(1) / (V[:, -59:].sum(1) + eps)
    F["u_rv1"] = np.log(rv); F["u_rvratio"] = np.log(np.maximum(np.nanstd(lr[:, -60:], axis=1), 0.01) / rv)
    return F


def native_span(coins, a, b, root=HOME):
    parts = {c: pd.concat([native(c, x, y, root) for x, y in months(a, b)], ignore_index=True) for c in coins}
    out = []
    for c in coins:
        o = parts["ETH" if c == "BTC" else "BTC"].set_index("t0"); d = parts[c].copy()
        for nm in ("hs_z", "s_r30", "s_slope60"): d[f"sx_{nm}"] = o[nm].reindex(d.t0.values).values
        out.append(d)
    return pd.concat(out, ignore_index=True)


ncache = f"{HOME}/m5_native_windows_v1.parquet"
if os.path.exists(ncache): NAT = pd.read_parquet(ncache)
else:
    NAT = pd.concat([native_span(["BTC", "ETH"], dt.date(2025, 1, 1), dt.date(2025, 12, 31)),
                     native_span(["BTC", "ETH"], dt.date(2026, 3, 1), dt.date(2026, 10, 31))], ignore_index=True); NAT.to_parquet(ncache)
NF = [c for c in NAT.columns if c not in ("coin", "t0")]
SIGNED = [c for c in NF if not c.startswith("u_")]
M3S = [f for f in M3F if f.startswith(("m1_", "m5_")) or f in ("xb_m1_ret", "xb_m5_trend", "xb_m5_pos")]
SETS = {"N1 native": NF, "N2 native + v2 + M3 1m/5m": NF + FEATS + M3S}

X = ALL.merge(NAT, on=["coin", "t0"], how="inner").dropna(subset=["y5", "r240", "rv60", "hs_z"] + M3F)
Fi, Ch = X[X.part == "fit"], X[X.part == "check"]
print(f"fit {len(Fi)}, check {len(Ch)} windows ({Ch.t0.floordiv(86400).nunique()} days); native inputs {len(NF)}")


def mirror_x(df, F):
    m = M3.mirror(df.assign(y=df.y5), [f for f in F if f in M3F])
    for f in F:
        if f in SIGNED or f in NEG_V2: m[f] = -df[f].values
    m["y5"] = 1 - df.y5.values
    return m


def aug(df, F): return pd.concat([df, mirror_x(df, F)], ignore_index=True)


cut = int(dt.datetime(2025, 10, 1, tzinfo=dt.timezone.utc).timestamp())
models = {}
for nm, F in SETS.items():
    tr, va = aug(Fi[Fi.t0 < cut], F), aug(Fi[Fi.t0 >= cut], F); best = None
    for depth in (4, 6, 8):
        m = xgb.XGBClassifier(max_depth=depth, n_estimators=3000, learning_rate=0.03, subsample=0.8, colsample_bytree=0.8, min_child_weight=20,
                              eval_metric="logloss", early_stopping_rounds=100, n_jobs=4)
        m.fit(tr[F], tr.y5, eval_set=[(va[F], va.y5)], verbose=False)
        ll = m.best_score; print(f"   {nm}: depth {depth}, trees {m.best_iteration + 1}, held-back Oct - Dec 2025 log loss {ll:.5f}")
        if best is None or ll < best[0]: best = (ll, depth, m.best_iteration + 1)
    full = aug(Fi, F)
    mf = xgb.XGBClassifier(max_depth=best[1], n_estimators=best[2], learning_rate=0.03, subsample=0.8, colsample_bytree=0.8, min_child_weight=20,
                           eval_metric="logloss", n_jobs=4).fit(full[F], full.y5)
    mf.save_model(f"{HOME}/m5_native_{nm.split()[0]}_v1.json"); models[nm] = (mf, F)
    print(f"   {nm}: kept depth {best[1]}, {best[2]} trees")
m3 = xgb.XGBClassifier(); m3.load_model("m5_m3alone_v1.json"); models = {"M3-5m (current best)": (m3, M3F), **models}

yb = Ch.y5.mean(); res = {}
print(f"== check Mar - Oct 2026 (Up settled {yb:.1%}; base log loss {log_loss(Ch.y5, np.full(len(Ch), yb)):.5f})")
for nm, (m, F) in models.items():
    p = m.predict_proba(Ch[F])[:, 1]; ps = np.maximum(p, 1 - p); right = (p >= .5) == (Ch.y5.values == 1)
    res[nm] = dict(ll=log_loss(Ch.y5, p), auc=roc_auc_score(Ch.y5, p), up=float(np.mean(p >= .5)))
    print(f"   {nm}: log loss {res[nm]['ll']:.5f}, AUC {res[nm]['auc']:.4f}, >= 0.55 on {(ps >= .55).mean():.1%} right {right[ps >= .55].mean():.1%}, "
          f">= 0.58 on {(ps >= .58).mean():.1%} right {right[ps >= .58].mean():.1%}, says Up {res[nm]['up']:.1%}")
a = res["M3-5m (current best)"]
for nm in SETS:
    b = res[nm]; ok = b["ll"] < a["ll"] and b["auc"] >= a["auc"] + 0.003 and abs(b["up"] - yb) <= 0.02
    print(f"   {nm} HELPS (against M3-5m): {'YES' if ok else 'no'}")
    imp = pd.Series(models[nm][0].feature_importances_, index=models[nm][1]).sort_values(ascending=False)
    print("      strongest: " + ", ".join(f"{k} {v:.3f}" for k, v in imp.head(8).items()))


def show(D, nm):
    for mn, (m, F) in models.items():
        p = m.predict_proba(D[F])[:, 1]; upm = p >= 0.5; ps = np.where(upm, p, 1 - p); ask = np.where(upm, D.ask_up, D.ask_dn)
        fee = np.where(D.coin == "BTC", 0.05, 0.01) * ask * (1 - ask); won = np.where(upm, D.up == 1, D.up == 0)
        take = (ps >= ask + fee + 0.03) & (ask <= 0.60) & (ask > 0); r = won / (ask + fee) - 1; ret = r[take]
        t = ret.mean() / ret.std() * np.sqrt(len(ret)) if len(ret) > 1 else np.nan
        by = "; ".join(f"{c} {int((take & (D.coin == c)).sum())} {np.mean(r[take & (D.coin == c)]):+.1%}" for c in D.coin.unique() if (take & (D.coin == c)).sum())
        print(f"   {nm}, {mn}: {take.sum()} trades, won {won[take].mean():.1%}, {ret.mean():+.1%} a trade, t {t:.2f} | {by}")


print("== shown at the real asks (not a pass or fail)")
K = pd.DataFrame(json.load(open("hs5m_books_outcomes_v1.json"))).assign(coin="BTC")
Wb = windows(["BTC", "ETH"], dt.date(2026, 11, 19), dt.date(2026, 12, 6)).merge(native_span(["BTC", "ETH"], dt.date(2026, 11, 19), dt.date(2026, 12, 6)), on=["coin", "t0"])
show(K.merge(Wb[Wb.coin == "BTC"].drop(columns=["coin"]), on="t0").dropna(subset=["r240", "rv60", "up", "hs_z"]), "BTC hs5m books 20 Nov - 6 Dec")
books, seen = [], set()
for line in open(f"{E}/books_20261208.jsonl"):
    o = json.loads(line)
    if o["horizon"] != "5m" or (o["t0"], o["coin"]) in seen: continue
    seen.add((o["t0"], o["coin"])); a_up, a_dn = o["books"]["up"]["asks"], o["books"]["dn"]["asks"]
    books.append({"t0": o["t0"], "coin": o["coin"], "ask_up": a_up[0][0] if a_up else np.nan, "ask_dn": a_dn[0][0] if a_dn else np.nan})
K = pd.DataFrame(books)
off = {(x["t0"], x["coin"]): x["up"] for x in map(json.loads, open(f"{E}/outcomes.jsonl")) if x.get("horizon") == "5m"}
K["up"] = [off.get((t, c), np.nan) for t, c in zip(K.t0, K.coin)]
C4 = ["BTC", "ETH", "SOL", "XRP"]
Wn = windows(C4, dt.date(2026, 12, 8), dt.date(2026, 12, 8), root=E).merge(native_span(C4, dt.date(2026, 12, 8), dt.date(2026, 12, 8), root=E), on=["coin", "t0"])
show(K.merge(Wn, on=["coin", "t0"]).dropna(subset=["r240", "rv60", "up", "hs_z"]), "last night 8 Dec, four coins")
