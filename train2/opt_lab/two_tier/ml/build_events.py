"""Check Gemini's event calendar against dates I know independently, then add event inputs to the extra-feature file
(written to a separate folder so the run already on the server is not disturbed). 2018-2023 only."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ev = pd.read_csv(r"D:\0dte\market_data\hf_gemini\us_events_2018_2024.csv")
ev["wd"] = pd.to_datetime(ev.date).dt.day_name()
print("rows", len(ev), "| events", ev.event.value_counts().to_dict())
KNOWN = {
    "FOMC_RATE": ["2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13", "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
                  "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
                  "2020-01-29", "2020-03-03", "2020-03-15", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
                  "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
                  "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
                  "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
                  "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18"],
    "CPI": ["2022-01-12", "2022-02-10", "2022-03-10", "2022-04-12", "2022-05-11", "2022-06-10", "2022-07-13", "2022-08-10", "2022-09-13", "2022-10-13", "2022-11-10", "2022-12-13",
            "2023-01-12", "2023-02-14", "2023-03-14", "2023-04-12", "2023-05-10", "2023-06-13", "2023-07-12", "2023-08-10", "2023-09-13", "2023-10-12", "2023-11-14", "2023-12-12"],
    "NFP": ["2022-01-07", "2022-02-04", "2022-03-04", "2022-04-01", "2022-05-06", "2022-06-03", "2022-07-08", "2022-08-05", "2022-09-02", "2022-10-07", "2022-11-04", "2022-12-02",
            "2023-01-06", "2023-02-03", "2023-03-10", "2023-04-07", "2023-05-05", "2023-06-02", "2023-07-07", "2023-08-04", "2023-09-01", "2023-10-06", "2023-11-03", "2023-12-08"],
}
for k, dates in KNOWN.items():
    have = set(ev[ev.event == k].date); yrs = {d[:4] for d in dates}
    scope = {d for d in have if d[:4] in yrs}
    print(f"{k}: my list {len(dates)}; missing from the file {sorted(set(dates) - have)}; in the file but not in my list {sorted(scope - set(dates))}")
nfp = ev[ev.event == "NFP"]; print("NFP weekdays:", nfp.wd.value_counts().to_dict(), "| not Friday:", nfp[nfp.wd != "Friday"].date.tolist())
print("CPI weekdays:", ev[ev.event == "CPI"].wd.value_counts().to_dict(), "| FOMC decision weekdays:", ev[ev.event == "FOMC_RATE"].wd.value_counts().to_dict())
print("times by event:", ev.groupby("event").time_et.agg(lambda s: s.value_counts().to_dict()).to_dict())
cpi = ev[ev.event == "CPI"].sort_values("date"); gaps = pd.to_datetime(cpi.date).diff().dt.days.dropna()
print("CPI spacing in days: min", int(gaps.min()), "max", int(gaps.max()), "| day of month range", pd.to_datetime(cpi.date).dt.day.min(), "-", pd.to_datetime(cpi.date).dt.day.max())

# ---- event inputs ----
ex = pd.read_parquet(HERE / "extra_2018_2023.parquet")
days = sorted(ex.night.unique()); di = {d: i for i, d in enumerate(days)}
ev["tmin"] = ev.time_et.str[:2].astype(int) * 60 + ev.time_et.str[3:].astype(int)
sched = ev[ev.unscheduled != 1]
D = pd.DataFrame({"night": days})
for name, e in (("fomc", "FOMC_RATE"), ("cpi", "CPI"), ("nfp", "NFP"), ("pce", "PCE"), ("gdp", "GDP_ADVANCE"), ("fmin", "FOMC_MINUTES")):
    D[f"ev_{name}_day"] = D.night.isin(set(sched[sched.event == e].date)).astype("float32")
D["ev_any_0830"] = D[["ev_cpi_day", "ev_nfp_day", "ev_pce_day", "ev_gdp_day"]].max(axis=1)
fomc = sorted(sched[sched.event == "FOMC_RATE"].date); big = sorted(set(sched[sched.event.isin(["FOMC_RATE", "CPI", "NFP"])].date))
allcal = pd.bdate_range("2017-12-01", "2025-01-31").strftime("%Y-%m-%d").tolist()


def days_to_next(d, lst):                      # business days until the next scheduled date (0 = today); schedules are public in advance
    nxt = next((x for x in lst if x >= d), None)
    return float(min(20, np.busday_count(d, nxt))) if nxt else np.nan


def days_since(d, lst):
    prv = next((x for x in reversed(lst) if x < d), None)
    return float(min(20, np.busday_count(prv, d))) if prv else np.nan


D["ev_days_to_fomc"] = [days_to_next(d, fomc) for d in days]; D["ev_days_since_fomc"] = [days_since(d, fomc) for d in days]
D["ev_days_to_big"] = [days_to_next(d, big) for d in days]
out = ex.merge(D, on="night", how="left")
out["ev_min_to_fomc"] = np.where(out.ev_fomc_day == 1, (840 - out["T"]).clip(lower=-120).astype("float32"), np.nan)     # minutes until the 14:00 decision (negative = after)
out["ev_min_to_fmin"] = np.where(out.ev_fmin_day == 1, (840 - out["T"]).clip(lower=-120).astype("float32"), np.nan)
uns = ev[ev.unscheduled == 1]
out["ev_unsched_seen"] = 0.0
for _, r in uns.iterrows():                    # an emergency move is known only from its announcement time
    out.loc[(out.night == r.date) & (out["T"] >= r.tmin), "ev_unsched_seen"] = 1.0
E = [c for c in out.columns if c.startswith("ev_")]; out[E] = out[E].astype("float32")
(HERE / "ev").mkdir(exist_ok=True); out.to_parquet(HERE / "ev" / "extra_2018_2023.parquet", index=False)
print("\nsaved", out.shape, "| event inputs:", E)
print("days flagged 2018-2023:", {c: int(D[c].sum()) for c in D.columns if c.endswith("_day")}, "| rows with unscheduled seen:", int(out.ev_unsched_seen.sum()))
