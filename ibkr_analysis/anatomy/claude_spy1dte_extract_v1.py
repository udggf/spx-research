"""Extract NEXT-day-expiry (1DTE) SPY option quotes from the owner's Databento chain files into a per-day cache (market data only).
Row at minute m = BBO sampled at m:00 New York. Cache: claude_cache_spy1dte/<trade date>.parquet (minute, right, K, bid, ask; expiry = next trading day)."""
import os, numpy as np, pandas as pd, pyarrow as pa, pyarrow.csv as pcsv, pyarrow.compute as pc
import claude_spy0dte_quotes_v1 as Q
AN = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(AN, "claude_cache_spy1dte"); os.makedirs(OUT, exist_ok=True)
days = sorted(pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"), columns=["date"]).date.unique())
days = [d for d in days if "2025-11-03" <= d <= "2026-10-30"]
for i, d in enumerate(days[:-1]):
    cp = os.path.join(OUT, f"{d}.parquet"); p = Q._src(d)
    if os.path.exists(cp) or p is None: continue
    nx = days[i + 1]; tag = "SPY   " + nx[2:4] + nx[5:7] + nx[8:10]
    rd = pcsv.open_csv(pa.input_stream(p, compression="zstd"), convert_options=pcsv.ConvertOptions(include_columns=["ts_recv", "bid_px_00", "ask_px_00", "symbol"],
                       column_types={"bid_px_00": pa.float64(), "ask_px_00": pa.float64(), "symbol": pa.string()}), read_options=pcsv.ReadOptions(block_size=1 << 26))
    parts = [pa.Table.from_batches([b]).filter(pc.starts_with(b.column("symbol"), tag)) for b in rd]
    t = pa.concat_tables(parts).to_pandas()
    if not len(t): continue
    ts = pd.to_datetime(t.ts_recv, utc=True).dt.tz_convert("America/New_York"); t["minute"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    t = t[(t.minute >= 570) & (t.minute <= 960)]; t["right"] = t.symbol.str[12]; t["K"] = t.symbol.str[13:].astype(int) / 1000.0
    t = t.rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})[["minute", "right", "K", "bid", "ask"]].sort_values(["right", "K", "minute"])
    t.to_parquet(cp, index=False)
    if (i + 1) % 20 == 0: print(i + 1, d, len(t), flush=True)
print("done", len(os.listdir(OUT)))
