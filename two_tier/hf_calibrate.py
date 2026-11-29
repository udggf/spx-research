"""Timestamp and fill calibration: HF trade bars vs real OPRA quotes on the discovery nights (<= 2026-01-14; options to 2025-12-31).
Read-only on inputs. Decision time T = bar END (factors.csv convention)."""
import math
import sqlite3
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

COMM = 0.65
fac = pd.read_csv(r"D:\0dte\factors.csv", usecols=["night", "time_et", "set", "spy"])
fac = fac[(fac["set"] == "discovery") & (fac.night <= "2026-01-14")]
assert fac.night.max() <= "2026-01-14"

# ---------- 1. stock bar stamp ----------
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m.parquet")
assert s.ts.max() < pd.Timestamp("2026-01-15", tz="UTC")
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[s.et >= "2025-11-03"]
s["d"] = s.et.dt.strftime("%Y-%m-%d")
for name, shift in (("label = bar START (bar ends at label+1min)", 1), ("label = bar END", 0)):
    s["hm_end"] = (s.et + pd.Timedelta(minutes=shift)).dt.strftime("%H:%M")
    m = fac.merge(s[["d", "hm_end", "close", "open"]], left_on=["night", "time_et"], right_on=["d", "hm_end"])
    dd = (m.close - m.spy).abs()
    print(f"STOCK if {name}: rows {len(m)}, |HF close - real mid at that instant| median {dd.median():.3f}, mean {dd.mean():.3f}, within 2 cents {float((dd <= 0.02).mean()) * 100:.1f}%")
print("discovery nights present in the HF stock file:", s[s.d.isin(fac.night.unique())].d.nunique(), "of", fac.night.nunique())

# ---------- 2. options: 0DTE rows of the discovery nights from the 2025-expiry file ----------
pf = pq.ParquetFile(r"D:\0dte\market_data\hf_spy_options_2025.parquet"); parts = []
lo = pa.scalar(pd.Timestamp("2025-11-03", tz="UTC").to_pydatetime(), type=pf.schema_arrow.field("ts").type)
for i in range(pf.metadata.num_row_groups):
    t = pf.read_row_group(i)
    t = t.filter(pc.and_(pc.greater_equal(t["ts"], lo), pc.equal(pc.cast(t["ts"], pa.date32()), t["expiry"])))
    if t.num_rows:
        parts.append(t)
z = pa.concat_tables(parts).to_pandas(); del parts
z["et"] = z.ts.dt.tz_convert("America/New_York"); z["d"] = z.et.dt.strftime("%Y-%m-%d"); z["hm"] = z.et.dt.strftime("%H:%M")
print(f"\nHF 0DTE rows on discovery nights: {len(z):,} on {z.d.nunique()} nights ({z.d.min()} .. {z.d.max()})")
bar = {k: v for k, v in zip(zip(z.d, z.hm, z.strike, z.right), zip(z.open, z.high, z.low, z.close, z.volume))}

conn = sqlite3.connect("file:D:/0dte/databento/databento.db?mode=ro", uri=True)


def quote(cid, us):
    return conn.execute("select bid,ask from quotes where con_id=? and received_us<=? and received_us>=? and data_type=1 and bid is not null and ask is not null order by received_us desc limit 1", (cid, us, us - 120_000_000)).fetchone()


def hm_add(hm, k):
    t = int(hm[:2]) * 60 + int(hm[3:]) + k
    return f"{t // 60:02d}:{t % 60:02d}"


rows = []
for night, g in fac[fac.night <= "2025-12-31"].groupby("night"):
    if night not in set(z.d):
        continue
    cids = {(float(k), r): c for c, k, r in conn.execute("select con_id,strike,option_right from contracts where symbol='SPY' and expiry=?", (night.replace("-", ""),))}
    spy = dict(zip(g.time_et, g.spy))
    for T in [f"{h:02d}:{m:02d}" for h in range(10, 15) for m in range(0, 60, 5)]:
        if not ("10:15" <= T <= "14:45") or T not in spy:
            continue
        K = float(round(spy[T])); us = int(pd.Timestamp(f"{night} {T}", tz="America/New_York").timestamp() * 1e6)
        for rt in ("C", "P"):
            cid = cids.get((K, rt))
            if not cid:
                continue
            q0, qm, q1 = quote(cid, us), quote(cid, us - 60_000_000), quote(cid, us + 60_000_000)
            qx = quote(cid, us + 45 * 60_000_000)
            Tx = hm_add(T, 45)
            rec = dict(night=night, T=T, right=rt, K=K,
                       bid=q0[0] if q0 else np.nan, ask=q0[1] if q0 else np.nan,
                       mid_m1=(qm[0] + qm[1]) / 2 if qm else np.nan, mid_p1=(q1[0] + q1[1]) / 2 if q1 else np.nan,
                       xbid=qx[0] if qx else np.nan, xask=qx[1] if qx else np.nan)
            for nm, lab in (("prev", hm_add(T, -1)), ("next", T), ("xprev", hm_add(Tx, -1)), ("xnext", Tx)):
                b = bar.get((night, lab, K, rt))
                rec[nm + "_o"], rec[nm + "_h"], rec[nm + "_l"], rec[nm + "_c"], rec[nm + "_v"] = b if b else (np.nan,) * 5
            rows.append(rec)
c = pd.DataFrame(rows); c["mid"] = (c.bid + c.ask) / 2; c["sp"] = c.ask - c.bid
c.to_csv(r"D:\0dte\two_tier\hf_calibration_samples.csv", index=False)
ok = c.dropna(subset=["bid", "ask"])
print(f"samples {len(c)} on {c.night.nunique()} nights; real quote present {len(ok)}; HF bar ending at T present {ok.prev_c.notna().mean() * 100:.2f}%, bar starting at T present {ok.next_c.notna().mean() * 100:.2f}%")

print("\n--- option bar stamp: which real mid is the trade close of the bar LABELLED T-1 closest to? ---")
a = ok.dropna(subset=["prev_c", "mid_m1", "mid_p1"])
for nm, col in (("mid one minute before T", "mid_m1"), ("mid at T", "mid"), ("mid one minute after T", "mid_p1")):
    print(f"  {nm}: mean |close - mid| ${(a.prev_c - a[col]).abs().mean():.4f}")
a = ok.dropna(subset=["next_c", "mid_p1"])
print(f"  bar LABELLED T: mean |close - mid at T| ${(a.next_c - a.mid).abs().mean():.4f}, |close - mid at T+1| ${(a.next_c - a.mid_p1).abs().mean():.4f}; |open - mid at T| ${(a.next_o - a.mid).abs().mean():.4f}")

print("\n--- where does the last trade of the minute ending at T sit against the real quote at T? ---")
a = ok.dropna(subset=["prev_c"])
d = a.prev_c - a.mid
print(f"  close - mid: mean ${d.mean():+.4f}, median ${d.median():+.4f}, sd ${d.std():.4f}; |close - mid| median ${d.abs().median():.4f}, p90 ${d.abs().quantile(.9):.4f}, p99 ${d.abs().quantile(.99):.4f}")
print(f"  at or above the ask {float((a.prev_c >= a.ask - 1e-9).mean()) * 100:.1f}%, at or below the bid {float((a.prev_c <= a.bid + 1e-9).mean()) * 100:.1f}%, strictly inside {float(((a.prev_c > a.bid) & (a.prev_c < a.ask)).mean()) * 100:.1f}%, outside the quote by more than 2 cents {float(((a.prev_c > a.ask + .02) | (a.prev_c < a.bid - .02)).mean()) * 100:.1f}%")
e = a.ask - a.prev_c
print(f"  ENTRY: real ask - trade close: mean ${e.mean():+.4f}, median ${e.median():+.4f}, p75 ${e.quantile(.75):+.3f}, p90 ${e.quantile(.9):+.3f}, p99 ${e.quantile(.99):+.3f}; as % of ask mean {float((e / a.ask).mean()) * 100:+.2f}%")
b = c.dropna(subset=["xbid", "xprev_c"]); x = b.xprev_c - b.xbid
print(f"  EXIT (45 min later): trade close - real bid: mean ${x.mean():+.4f}, median ${x.median():+.4f}, p75 ${x.quantile(.75):+.3f}, p90 ${x.quantile(.9):+.3f}, p99 ${x.quantile(.99):+.3f}")
print("  by hour, mean (ask - close) $:", a.assign(e=e, hr=a["T"].str[:2]).groupby("hr").e.mean().round(4).to_dict(), "| mean spread $:", a.assign(hr=a["T"].str[:2]).groupby("hr").sp.mean().round(4).to_dict())

print("\n--- end to end: 45-minute return on cost, same samples, real quotes vs trade-bar fill models ---")
f = c.dropna(subset=["ask", "xbid", "prev_c", "xprev_c", "next_c", "xnext_c"]); f = f[f.ask >= 0.25]


def ror(buy, sell):
    cost = buy * 100 + COMM
    return ((sell * 100 - COMM) - cost) / cost * 100


true = ror(f.ask, f.xbid)
models = {
    "A0 close of bar ending at T, no penalty": ror(f.prev_c, f.xprev_c),
    "A1 same, 1 cent against us each side": ror(f.prev_c + .01, (f.xprev_c - .01).clip(lower=0)),
    "A2 same, 2 cents each side": ror(f.prev_c + .02, (f.xprev_c - .02).clip(lower=0)),
    "B1 close of the NEXT bar (1 min later), 1 cent each side": ror(f.next_c + .01, (f.xnext_c - .01).clip(lower=0)),
    "H  worst case: high of next bar in, low of next bar out": ror(f.next_h, f.xnext_l),
}
nights = f.night.nunique()
print(f"  samples {len(f)} on {nights} nights; REAL (ask in, bid out, fees): mean {true.mean():+.3f}%, median {true.median():+.2f}%")
for nm, r in models.items():
    dd = r - true; byn = dd.groupby(f.night).mean()
    print(f"  {nm}: mean {r.mean():+.3f}%  | model - real: mean {dd.mean():+.3f} pts (night t {byn.mean() / (byn.std() / math.sqrt(len(byn))):+.1f}), sd {dd.std():.2f}, corr {np.corrcoef(r, true)[0, 1]:.4f}, |diff| > 10 pts on {float((dd.abs() > 10).mean()) * 100:.1f}%")
for rt in ("C", "P"):
    m = f.right == rt
    print(f"  {rt}: real {true[m].mean():+.2f}%, A1 {models['A1 same, 1 cent against us each side'][m].mean():+.2f}%")
