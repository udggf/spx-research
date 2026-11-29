"""Data audit (owner 27 Nov 2026: "make sure no inherent data issue"), laptop part.
A. moomoo SPY 1-minute bars (now the candle source): integrity, completeness, spikes, timestamp alignment, agreement with the hf file's closes.
B. The three desks' stored moments: no future bars, and stored 15m / 1h / 4h / D candles equal the 1-minute source re-aggregated.
C. Live Replay's per-second bid / ask: crossed or empty quotes and one-second spikes.
  py -3.14 -I -X utf8 data_audit_v1.py > data_audit_v1.out"""
import glob, json, os
import numpy as np, pandas as pd

A = r"D:\0dte\ibkr_analysis\anatomy"; P = r"D:\0dte\ibkr_analysis\paper_bots"
print("=== A. moomoo SPY 1-minute bars ===")
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
t0 = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values,
                      c=MM.close.values, v=MM.volume.values))
print("rows", len(X), "| duplicated (date, minute):", X.duplicated(["date", "m"]).sum())
R = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"]).copy()
print("regular-hours rows", len(R), "| NaN:", int(R[["o", "h", "l", "c"]].isna().sum().sum()), "| non-positive:", int((R[["o", "h", "l", "c"]] <= 0).sum().sum()),
      "| high < max(open, close):", int((R.h < R[["o", "c"]].max(axis=1) - 1e-9).sum()), "| low > min(open, close):", int((R.l > R[["o", "c"]].min(axis=1) + 1e-9).sum()),
      "| zero volume:", int((R.v <= 0).sum()))
g = R.groupby("date").m.agg(["min", "max", "size"])
full = g[(g["min"] == 570) & (g["max"] == 959) & (g["size"] >= 385)]
half = g[(g["max"] < 900)]
print("days", len(g), "| full days", len(full), "| half days (close before 15:00)", len(half), "| other incomplete days:",
      sorted(set(g.index) - set(full.index) - set(half.index))[:20])
print("full days with 1-14 missing minutes:", int(((full["size"] < 390)).sum()), "| worst:", int(390 - full["size"].min()), "missing")
R["rng"] = (R.h - R.l) / R.c * 100
R["med"] = R.groupby("date").rng.transform("median")
spk = R[(R.rng > 0.5) & (R.rng > 10 * R.med)]
print("1-minute candles with range > 0.5% AND > 10x the day's median range:", len(spk), "on", spk.date.nunique(), "days")
print(spk.sort_values("rng", ascending=False).head(12)[["date", "m", "o", "h", "l", "c", "v", "rng", "med"]].round(3).to_string(index=False))
R = R.sort_values(["date", "m"]); R["r1"] = R.groupby("date").c.pct_change() * 100; R["r2"] = R.groupby("date").c.pct_change().shift(-1) * 100
rev = R[(R.r1.abs() > 0.4) & (R.r2.abs() > 0.4) & (np.sign(R.r1) != np.sign(R.r2))]
print("close jumps > 0.4% that fully reverse the next minute (bad-print shape):", len(rev))
print(rev.head(10)[["date", "m", "c", "r1", "r2", "v"]].round(3).to_string(index=False))

print("\n--- alignment with hf_spy_stock_1m closes (start-stamped) ---")
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m.parquet"); ts = h.ts.dt.tz_convert("America/New_York")
H = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, C=h.close.values))
H = H[(H.m >= 570) & (H.m < 960)]
for sh in (-1, 0, 1):
    J = R[["date", "m", "c"]].assign(m=R.m + sh).merge(H, on=["date", "m"])
    print(f"moomoo minute shifted {sh:+d}: matches within 1c {np.mean(abs(J.c - J.C) <= 0.011):.3f} ({len(J)} rows)")
J = R[["date", "m", "c"]].merge(H, on=["date", "m"]); J["d"] = abs(J.c - J.C)
byday = J.groupby("date").d.median()
print("days whose MEDIAN close differs by > 2c (an adjustment or a shifted day):", int((byday > 0.02).sum()), list(byday[byday > 0.02].index[:10]))
J["yr"] = J.date.str[:4]; print("share of minutes within 2c by year:", J.assign(ok=J.d <= 0.02).groupby("yr").ok.mean().round(4).to_dict())

print("\n--- daily candles from 1m vs moomoo daily files ---")
dfiles = glob.glob(r"D:\0dte\market_data\moomoo\*day*\SPY*") + glob.glob(r"D:\0dte\market_data\moomoo\daily\*SPY*")
print("daily files found:", dfiles[:4])
if dfiles:
    f = [x for x in dfiles if "qfq" not in x.lower()] or dfiles
    Dd = pd.read_parquet(f[0]) if f[0].endswith(".parquet") else pd.read_csv(f[0])
    print("columns", list(Dd.columns)[:12])
    if "time_key" in Dd:
        Dd["date"] = pd.to_datetime(Dd.time_key).dt.strftime("%Y-%m-%d")
        A1 = R.groupby("date").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
        K = A1.join(Dd.set_index("date")[["open", "high", "low", "close"]], how="inner")
        for a, b in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")):
            print(f"  {a}: within 2c {np.mean(abs(K[a] - K[b]) <= 0.02):.3f}, worst {abs(K[a] - K[b]).max():.2f} ({len(K)} days)")

print("\n=== B. stored desk moments ===")


def bars(o): return pd.DataFrame(dict(d=o["d"], m=o["m"], o=o["o"], h=o["h"], l=o["l"], c=o["c"]))


DAYS = sorted(full.index.tolist()); DI = {d: i for i, d in enumerate(DAYS)}   # the builders use full days only
RF = R[R.date.isin(set(DAYS))]
AGG = {}
for w in (15, 60, 240, 390):
    gg = RF.assign(b=570 + w * ((RF.m - 570) // w)).groupby(["date", "b"])
    AGG[w] = pd.DataFrame(dict(c=gg.c.last(), h=gg.h.max()))
    AGG[w].index.names = ["date", "m"]


def check_set(name, files, key, ctx_name, src_ok):
    K = json.load(open(key)); future = mism = n = 0; worst = []
    for f in files:
        for mo in json.load(open(f, encoding="utf8")):
            n += 1; t = mo["t"]; m1 = bars(mo[ctx_name])
            future += int(((m1.d == 0) & (m1.m >= t)).sum())
            for k, w in (("m15", 15), ("m60", 60)):
                if k in mo:
                    b = bars(mo[k]); future += int(((b.d == 0) & (b.m + w > t)).sum())
            for k in ("h4", "dy"):
                if k in mo: future += int((bars(mo[k]).d >= 0).sum())
            if not src_ok: continue
            d0 = K[mo["id"]]["date"]; i = DI.get(d0)
            if i is None: continue
            for k, w in (("m15", 15), ("m60", 60), ("h4", 240), ("dy", 390)):
                if k not in mo: continue
                b = bars(mo[k]); b = b[b.d < 0]
                for dd, grp in b.groupby("d"):
                    day = DAYS[i + int(dd)]
                    if day not in AGG[w].index.get_level_values(0): continue
                    ref = AGG[w].loc[day]
                    for row in grp.itertuples():
                        if row.m in ref.index:
                            rc, rh = ref.loc[row.m, "c"], ref.loc[row.m, "h"]
                            if abs(rc - row.c) > 0.011 or abs(rh - row.h) > 0.011:
                                mism += 1; worst.append((mo["id"], k, day, row.m))
    print(f"{name}: {n} moments | bars at or after the decision (future): {future} | stored candles not matching moomoo: {mism}", worst[:5])


check_set("Teach-back v2", sorted(glob.glob(os.path.join(A, "teachback_src", "t[0-9].json"))), os.path.join(P, "teachback_key_LOCAL_ONLY.json"), "m1", True)
check_set("Live Replay", sorted(glob.glob(os.path.join(A, "live_replay_src", "L[0-9].json"))), os.path.join(P, "live_key_LOCAL_ONLY.json"), "ctx", True)
check_set("Replay Desk 1 (hf source, future check only)", sorted(glob.glob(os.path.join(A, "replay_desk_src", "c[0-9].json"))),
          os.path.join(P, "replay_desk_key_v1.json"), "m1", False)

print("\n=== C. Live Replay per-second bid / ask ===")
cross = empty = spikes = secs = 0; spr = []
for f in sorted(glob.glob(os.path.join(A, "live_replay_src", "L[0-9].json"))):
    for mo in json.load(open(f, encoding="utf8")):
        b = np.array(mo["bid"], float); a = np.array(mo["ask"], float); secs += len(b)
        cross += int((b > a).sum()); empty += int((~np.isfinite(b) | ~np.isfinite(a)).sum())
        mid = mo["base"] + (b + a) / 200; r = np.diff(mid) / mid[:-1] * 100
        spikes += int(((np.abs(r[:-1]) > 0.15) & (np.abs(r[1:]) > 0.15) & (np.sign(r[:-1]) != np.sign(r[1:]))).sum())
        spr.extend(((a - b) / 100).tolist())
spr = np.array(spr)
print(f"seconds {secs} | crossed (bid > ask) {cross} | empty {empty} | one-second spikes > 0.15% that reverse {spikes} | spread $ median {np.median(spr):.3f}, 99th pct {np.percentile(spr, 99):.3f}, max {spr.max():.3f}")
