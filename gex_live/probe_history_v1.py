"""Read-only probe: what history can moomoo OpenAPI give? (quote context only; no orders). Prints quota and the first rows only."""
from moomoo import OpenQuoteContext, RET_OK, KLType

q = OpenQuoteContext(host="127.0.0.1", port=11111)
try:
    ret, d = q.get_history_kl_quota(get_detail=True); print("history quota:", d if ret == RET_OK else f"error {d}")
    for code, kt, start, end in (("US.SPY", KLType.K_1M, "2016-01-04", "2016-01-05"), ("US.SPY", KLType.K_1M, "2023-01-03", "2023-01-04"),
                                 ("US.SPY", KLType.K_1M, "2025-11-03", "2025-11-04"), ("US.SPY", KLType.K_DAY, "2010-01-04", "2010-01-08"),
                                 ("US.SPY261127C720000", KLType.K_1M, "2026-11-24", "2026-11-25"), ("US.SPY251128C680000", KLType.K_DAY, "2025-11-20", "2025-11-28")):
        ret, df, nxt = q.request_history_kline(code, start=start, end=end, ktype=kt, max_count=5)
        print(f"\n{code} {kt} {start}..{end}:", "error " + str(df)[:200] if ret != RET_OK else f"{len(df)} rows, columns {list(df.columns)}")
        if ret == RET_OK and len(df):
            print(df.head(3).to_string())
    ret, d = q.get_history_kl_quota(get_detail=False); print("\nquota after:", d if ret == RET_OK else f"error {d}")
finally:
    q.close()
