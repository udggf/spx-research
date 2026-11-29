"""Build the sealed folder for an independent agent (owner 27 Nov 2026: "start another agent, give it all the notes ... and what you understood,
ask it to trade the ones I did, see if it arrives at the same conclusion").
- Teaching: Replay Desk moments m000-m059 (his call, holding time, note) + teach-back round 1 (my call, his grades, his own call, note).
- Test: m060-m119 renamed X01-X60 in random order; no calls, notes, moves or dates. Mapping kept OUTSIDE the folder.
Charts: one PNG per moment, six panels (D, 4h, 1h, 15m, 5m, 1m) as the desk showed them (finished candles; 4h / D with today's candle so
far), Bollinger 20/2, red = up / green = down (moomoo), RSI6 and NEW0 (短 / 中 / 长) values printed per panel.
Prices: desk moments from hf_spy_stock_1m_clean.parquet; teach-back moments from moomoo 1m through spy_clean_wicks_v1.clean (as its desk)."""
import glob, json, math, os, shutil, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
AN = os.path.dirname(os.path.abspath(__file__)); PB = os.path.join(os.path.dirname(AN), "paper_bots"); sys.path.insert(0, AN)
from spy_clean_wicks_v1 import clean  # noqa: E402
OUT = os.path.join(AN, "agent_blind_trade"); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(os.path.join(OUT, "charts"))


def load_hf():
    h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet"); ny = h.ts.dt.tz_convert("America/New_York")
    return pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute, o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values))


def load_mm():
    MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
    tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
    X = pd.DataFrame(dict(date=tk.dt.strftime("%Y-%m-%d"), m=tk.dt.hour * 60 + tk.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values))
    return X.drop_duplicates(["date", "m"])


def prep(X):
    X = X[(X.m >= 570) & (X.m < 960)]
    full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
    X = X[X.date.isin(full)]; days = sorted(X.date.unique()); return X, days, {d: i for i, d in enumerate(days)}, {d: g for d, g in X.groupby("date")}


def agg(g, w):
    gg = g.assign(b=(g.m - 570) // w).groupby("b")
    return pd.DataFrame(dict(m=570 + w * gg.b.first(), o=gg.o.first(), h=gg.h.max(), l=gg.l.min(), c=gg.c.last()))


def bars(BY, days, di, d, t, w, nd, forming):
    i = di[d]; P = [(agg(BY[x], w) if w > 1 else BY[x][["m", "o", "h", "l", "c"]]).assign(day=x) for x in days[max(0, i - nd):i]]
    T = BY[d][BY[d].m < t]; T = (T[["m", "o", "h", "l", "c"]] if w == 1 else agg(T, w)).assign(day=d)
    if w > 1 and not forming: T = T[T.m + w <= t]
    return pd.concat(P + [T], ignore_index=True)


def sma_cn(x, n):
    y = np.empty(len(x)); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


def panel(ax, B, title, show, daylines=True):
    c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values
    d_ = np.r_[np.nan, np.diff(c)]; rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
    def rsv(n): L, H = pd.Series(lo).rolling(n).min().values, pd.Series(hi).rolling(n).max().values; return (c - L) / np.where(H > L, H - L, np.nan) * 100
    s, mm, ll = sma_cn(sma_cn(rsv(8), 3), 3), sma_cn(rsv(21), 5), sma_cn(rsv(55), 5)
    k = slice(max(0, len(c) - show), len(c)); xs = np.arange(len(c))[k] - (len(c) - show)
    for x, oo, hh, lw, cc in zip(xs, o[k], hi[k], lo[k], c[k]):
        col = "#e5484d" if cc >= oo else "#30a46c"
        ax.plot([x, x], [lw, hh], color=col, lw=0.8); ax.add_patch(plt.Rectangle((x - 0.35, min(oo, cc)), 0.7, max(abs(cc - oo), 1e-6), color=col))
    ax.plot(xs, mid[k], color="#8b97a6", lw=0.8); ax.plot(xs, (mid + 2 * sd)[k], color="#c9a227", lw=0.8); ax.plot(xs, (mid - 2 * sd)[k], color="#3aa3e0", lw=0.8)
    day0 = B.day.values[k]
    for x in range(1, len(xs) if daylines else 1):
        if day0[x] != day0[x - 1]: ax.axvline(xs[x] - 0.5, color="#555", lw=0.5, ls=":")
    f = lambda v: "-" if not np.isfinite(v) else f"{v:.0f}"   # noqa: E731
    flag = "  [BOTTOM signal, 看底]" if mm[-1] < 20 else "  [TOP signal, 看顶]" if mm[-1] > 80 else ""
    ax.set_title(f"{title}   RSI6 {f(rsi[-1])} | NEW0 short {f(s[-1])} / mid {f(mm[-1])} / long {f(ll[-1])}{flag.split(',')[0] + (']' if flag else '')}", fontsize=8, loc="left", color="#e4e9ef")
    ax.tick_params(labelsize=6); ax.set_xticks([]); ax.set_facecolor("#161c23")


def render(BY, days, di, d, t, path):
    fig, axs = plt.subplots(3, 2, figsize=(14, 9), facecolor="#0f1318")
    spec = [("D (today so far)", 390, 200, True, 60), ("4h (today's candle so far)", 240, 60, True, 60), ("1h", 60, 30, False, 60),
            ("15m", 15, 8, False, 70), ("5m", 5, 3, False, 80), ("1m (decision is after the last candle)", 1, 1, False, 100)]
    for ax, (nm, w, nd, fm, show) in zip(axs.flat, spec):
        panel(ax, bars(BY, days, di, d, t, w, nd, fm), nm, show, daylines=w < 240)
        for sp in ax.spines.values(): sp.set_color("#27313c")
        ax.tick_params(colors="#8b97a6")
    hh, mmm = divmod(t, 60); fig.suptitle(f"Decision at {hh:02d}:{mmm:02d} New York (date hidden). Red = up candle, green = down. Dotted line = new day.",
                                         color="#e4e9ef", fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=90, facecolor=fig.get_facecolor()); plt.close(fig)


# ---- Desk 1 moments
K = json.load(open(os.path.join(PB, "replay_desk_key_v1.json")))
A = {}
for f in glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json")):
    a = json.load(open(f, encoding="utf8")); A[a["mid"]] = a
X, days, di, BY = prep(load_hf())
teach = []; rng = np.random.default_rng(271128); test_ids = [f"m{k:03d}" for k in range(60, 120)]; order = rng.permutation(60)
mapping = {}
for k in range(60):
    mid = f"m{k:03d}"; a = A[mid]; render(BY, days, di, K[mid]["date"], K[mid]["t"], os.path.join(OUT, "charts", f"T{k + 1:02d}.png"))
    teach.append(dict(chart=f"charts/T{k + 1:02d}.png", his_call=a["dir"], his_hold_min=a["horizon"], his_note=a.get("note", ""), his_reason_chips=a.get("why", [])))
for j, oi in enumerate(order):
    mid = test_ids[oi]; xid = f"X{j + 1:02d}"; mapping[xid] = mid
    render(BY, days, di, K[mid]["date"], K[mid]["t"], os.path.join(OUT, "charts", f"{xid}.png"))
print("desk charts done", flush=True)
# ---- Teach-back round 1 moments (moomoo source)
K2 = json.load(open(os.path.join(PB, "teachback_key_v1_LOCAL_ONLY.json")))
B2 = {}
for f in glob.glob(os.path.join(AN, "teachback_answers", "data", "users", "me", "t*.json")):
    a = json.load(open(f, encoding="utf8")); B2[a["mid"]] = a
C2 = {c["id"]: c["claude"] for f in sorted(glob.glob(os.path.join(AN, "teachback_src", "t[0-9].json"))) for c in json.load(open(f, encoding="utf8"))}
Xm = load_mm(); Xm = Xm[Xm.date >= "2022-01-01"]; Xm, d2, di2, BY2 = prep(Xm); Xm = clean(Xm); BY2 = {d: g for d, g in Xm.groupby("date")}
tb = []
for n, mid in enumerate(sorted(B2)):
    render(BY2, d2, di2, K2[mid]["date"], K2[mid]["t"], os.path.join(OUT, "charts", f"G{n + 1:02d}.png"))
    a = B2[mid]; c = C2[mid]
    tb.append(dict(chart=f"charts/G{n + 1:02d}.png", claude_call=c["dir"], claude_reason=c["summary"], owner_grade_of_call=a["grade_call"],
                   owner_grade_of_reasons=a.get("grade_why"), owner_own_call=a.get("own"), owner_note=a.get("note", "")))
json.dump(dict(teaching_desk=teach, teachback_round1=tb, test=[f"X{j + 1:02d}" for j in range(60)]), open(os.path.join(OUT, "materials.json"), "w", encoding="utf8"),
          ensure_ascii=False, indent=1)
shutil.copy(os.path.join(AN, "agent_blind_process_v1.md"), os.path.join(OUT, "OWNER_PROCESS.md"))
json.dump(mapping, open(os.path.join(AN, "agent_blind_trade_MAPPING_do_not_share.json"), "w"), indent=0)
print("done; files:", len(os.listdir(os.path.join(OUT, "charts"))))
