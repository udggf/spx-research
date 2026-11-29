"""Export the A100 kit (local). Signal DEFINITIONS stay on the laptop; Colab gets 1m prices, event times and bar pools.
python -I a100_export_v1.py <hf_spy_stock_1m_pre20251103.parquet> <frozen 2016-23 panel parquet> <VIX_History.csv> <kit dir>
Writes <kit>/a100_main.zip (2016-2023) and <kit>/a100_lockbox.zip (2024-2025, opened once at the very end)."""
import os
import sys
import zipfile

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a100_signals_v1 import build_events  # noqa: E402
from a100_features_v1 import build_features  # noqa: E402
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RAW, FROZEN, VIXF, KIT = sys.argv[1:5]
os.makedirs(KIT, exist_ok=True); TMP = os.path.join(KIT, "_tmp"); os.makedirs(TMP, exist_ok=True)
log = []


def say(s):
    print(s, flush=True); log.append(s)


# 1. one-source panel 2016-2025 (same convention as the frozen panel: NY time, m = minutes after midnight, 570..959)
A = pd.read_parquet(RAW)
ts = A.ts.dt.tz_convert("America/New_York")
A = pd.DataFrame({"d": ts.dt.strftime("%Y-%m-%d"), "m": (ts.dt.hour * 60 + ts.dt.minute).astype("int32"),
                  "open": A.open.values, "high": A.high.values, "low": A.low.values, "close": A.close.values, "volume": A.volume.values})
A = A[(A.m >= 570) & (A.m <= 959)].reset_index(drop=True)
FZ = pd.read_parquet(FROZEN)
mg = FZ.merge(A, on=["d", "m"], suffixes=("_f", "_n"))
dmax = max(float(np.nanmax(np.abs(mg[f"{c}_f"] - mg[f"{c}_n"]))) for c in ("open", "high", "low", "close"))
say(f"panel check: {len(FZ)} frozen rows, {len(mg)} matched, rows only in rebuild <= 2023: "
    f"{int((A.d <= '2023-12-31').sum() - len(mg))}, max OHLC diff {dmax:.6f}")
assert len(mg) == len(FZ) and dmax < 1e-6, "rebuilt 2016-2023 panel differs from the frozen Layer 0 panel"
FULL = os.path.join(TMP, "panel_full.parquet"); A.to_parquet(FULL, index=False)
vix = pd.read_csv(VIXF); vix["d"] = pd.to_datetime(vix.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = vix.set_index("d")

P = Panel(FULL)
say(f"days {P.DAYS[0]} .. {P.DAYS[-1]}: {P.D}")
HTF = {"15m": "1h", "1h": "4h", "4h": "daily", "daily": None}


def events(P):
    E = build_events(P, vix).reset_index(drop=True); X = build_features(P, vix, E).add_prefix("f_")
    n = len(E); cols = {k: np.empty(n) for k in ("o", "h", "l", "c", "atr")}; day = np.empty(n, np.int64); endm = np.empty(n, np.int64)
    htf = np.zeros(n, np.int64)
    for tf in set(E.tf):
        B = P.bars(tf); m = (E.tf == tf).values; k = E.bar.values[m]
        for c_ in cols:
            cols[c_][m] = B[{"o": "o", "h": "h", "l": "l", "c": "c", "atr": "atr"}[c_]][k]
        day[m], endm[m] = B["day"][k], B["endm"][k]
        if HTF[tf]:
            Hb = P.bars(HTF[tf]); jx = np.searchsorted(Hb["key"], B["key"][k], side="right") - 1
            htf[m] = np.where(jx >= 0, np.sign(Hb["st"][np.clip(jx, 0, None)]), 0)
    D = pd.DataFrame({"setup": E.setup.values, "tf": E.tf.values, "date": P.DAYS[day], "endm": endm, "dir": E.dir.values, **cols, "htf": htf})
    D = pd.concat([D, X], axis=1)
    return D.sort_values(["date", "endm", "setup"]).reset_index(drop=True)


EV = events(P)
say(f"events: {len(EV)} on {EV.setup.nunique()} setups x tf ({EV.groupby(['setup', 'tf']).ngroups} combos)")

# 2. look-ahead check (gate 9, 5B.12 T-N): rebuild on data cut at 2020-12-31; every event up to 2020-12-23 must be identical
CUT = os.path.join(TMP, "panel_cut.parquet"); A[A.d <= "2020-12-31"].to_parquet(CUT, index=False)
EC = events(Panel(CUT))
key = ["setup", "tf", "date", "endm", "dir"]
a = EV[EV.date <= "2020-12-23"][key]; b = EC[EC.date <= "2020-12-23"][key]
diff = pd.concat([a, b]).drop_duplicates(keep=False)
FC = [c_ for c_ in EV.columns if c_.startswith("f_")]
mm = EV[EV.date <= "2020-12-23"].merge(EC[EC.date <= "2020-12-23"], on=key, suffixes=("", "_cut"))
bad = {c_: int((~np.isclose(mm[c_].values, mm[c_ + "_cut"].values, rtol=1e-4, atol=1e-4, equal_nan=True)).sum()) for c_ in FC}
bad = {k_: v_ for k_, v_ in bad.items() if v_}
say(f"look-ahead check (cut 2020-12-31, compare <= 2020-12-23): full {len(a)}, cut {len(b)}, differing events {len(diff)}; "
    f"{len(FC)} feature columns, differing values {sum(bad.values())} -> {'PASS' if len(diff) == 0 and not bad else 'FAIL'}")
if bad:
    say(str(bad))
if len(diff):
    say(diff.groupby("setup").size().to_string())

# 3. bar pools for the random-entry benchmark (every bar of each timeframe, 2016-2023 only)
pools = []
for tf in ("15m", "1h", "4h", "daily"):
    B = P.bars(tf); htf = np.zeros(B["n"], int)
    if HTF[tf]:
        Hb = P.bars(HTF[tf]); j = np.searchsorted(Hb["key"], B["key"], side="right") - 1
        htf = np.where(j >= 0, np.sign(Hb["st"][np.clip(j, 0, None)]), 0)
    pools.append(pd.DataFrame({"tf": tf, "date": P.DAYS[B["day"]], "endm": B["endm"], "o": B["o"], "h": B["h"], "l": B["l"], "c": B["c"],
                               "atr": B["atr"], "htf": htf}))
POOL = pd.concat(pools, ignore_index=True); POOL = POOL[(POOL.date <= "2023-12-31") & (POOL.date >= "2017-01-01")]

# 4. setup list (public names; the owner's rule is only 'OWN_rev')
S = EV.groupby(["setup", "tf"]).agg(dir=("dir", "first"), n_2016_19=("date", lambda x: int((x <= "2019-12-31").sum())),
                                     n_2020_23=("date", lambda x: int(((x >= "2020-01-01") & (x <= "2023-12-31")).sum()))).reset_index()

# 5. write the two bundles
px = A[["d", "m", "open", "high", "low", "close"]].astype({"open": "float32", "high": "float32", "low": "float32", "close": "float32"})
main_px, lock_px = px[px.d <= "2023-12-31"], px[(px.d >= "2024-01-01")]
f = {n: os.path.join(TMP, n) for n in ("spy_1m.parquet", "events.parquet", "bar_pool.parquet", "setups.csv", "export_log.txt",
                                       "spy_1m_lockbox.parquet", "events_lockbox.parquet")}
main_px.to_parquet(f["spy_1m.parquet"], index=False)
EV[EV.date <= "2023-12-31"].to_parquet(f["events.parquet"], index=False)
POOL.to_parquet(f["bar_pool.parquet"], index=False); S.to_csv(f["setups.csv"], index=False)
lock_px.to_parquet(f["spy_1m_lockbox.parquet"], index=False)
EV[EV.date >= "2024-01-01"].to_parquet(f["events_lockbox.parquet"], index=False)
say(f"main: {main_px.d.nunique()} days, {int((EV.date <= '2023-12-31').sum())} events | lockbox: {lock_px.d.nunique()} days "
    f"({lock_px.d.min()} .. {lock_px.d.max()}), {int((EV.date >= '2024-01-01').sum())} events")
open(f["export_log.txt"], "w", encoding="utf-8").write("\n".join(log))
with zipfile.ZipFile(os.path.join(KIT, "a100_main.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for n in ("spy_1m.parquet", "events.parquet", "bar_pool.parquet", "setups.csv", "export_log.txt"):
        z.write(f[n], n)
with zipfile.ZipFile(os.path.join(KIT, "a100_lockbox.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for n in ("spy_1m_lockbox.parquet", "events_lockbox.parquet"):
        z.write(f[n], n)
for n in os.listdir(TMP):
    os.remove(os.path.join(TMP, n))
os.rmdir(TMP)
print(S.to_string())
