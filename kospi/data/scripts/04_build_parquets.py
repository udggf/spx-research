"""Build clean Parquet datasets under D:/0dte/kospi/data/ solely from data/raw/.

Re-runnable in isolated mode:
    python -I D:/0dte/kospi/data/scripts/04_build_parquets.py
"""

from __future__ import annotations

import ast
import datetime as dt
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = DATA_DIR / "raw"
NAVER_DIR = RAW_DIR / "naver"
YAHOO_DIR = RAW_DIR / "yahoo"
FRED_DIR = RAW_DIR / "fred"
KRX_API_DIR = RAW_DIR / "krx_openapi"


def parse_naver_fchart(path: Path) -> pd.DataFrame:
    raw = path.read_text(encoding="utf-8").strip()
    # fchart returns a Python/JS literal array-of-arrays with single quotes on header
    rows = ast.literal_eval(raw)
    if len(rows) <= 1:
        return pd.DataFrame()
    body = rows[1:]
    df = pd.DataFrame(
        body,
        columns=["date_raw", "open", "high", "low", "close", "volume", "foreign_limit_pct"],
    )
    df["date"] = pd.to_datetime(df["date_raw"].astype(str), format="%Y%m%d").dt.date
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop(columns=["date_raw", "foreign_limit_pct"]).drop_duplicates(subset=["date"]).sort_values("date")
    return df.reset_index(drop=True)


def parse_yahoo_chart(path: Path) -> pd.DataFrame:
    j = json.loads(path.read_text(encoding="utf-8"))
    res = j["chart"]["result"][0]
    ts = res.get("timestamp") or []
    q = res["indicators"]["quote"][0]
    if not ts:
        return pd.DataFrame()
    df = pd.DataFrame({
        "timestamp_utc": pd.to_datetime(ts, unit="s", utc=True),
        "open": pd.to_numeric(q.get("open"), errors="coerce"),
        "high": pd.to_numeric(q.get("high"), errors="coerce"),
        "low": pd.to_numeric(q.get("low"), errors="coerce"),
        "close": pd.to_numeric(q.get("close"), errors="coerce"),
        "volume": pd.to_numeric(q.get("volume"), errors="coerce"),
    })
    df["timestamp_kst"] = df["timestamp_utc"].dt.tz_convert("Asia/Seoul")
    df["date"] = df["timestamp_kst"].dt.date
    return df.dropna(subset=["close"]).reset_index(drop=True)


def load_krx_openapi_index(target_idx_name: str, subdir: str) -> pd.DataFrame:
    folder = KRX_API_DIR / subdir
    if not folder.exists():
        return pd.DataFrame()
    rows = []
    for p in sorted(folder.rglob("*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        for r in obj.get("OutBlock_1", []):
            if (r.get("IDX_NM") or "").strip() == target_idx_name:
                rows.append(r)
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["BAS_DD"], format="%Y%m%d").dt.date
    for c in ["CLSPRC_IDX", "OPNPRC_IDX", "HGPRC_IDX", "LWPRC_IDX", "ACC_TRDVOL", "ACC_TRDVAL", "MKTCAP"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce")
    return df.drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)


def build_index_datasets() -> pd.DataFrame:
    df_kpi200 = parse_naver_fchart(NAVER_DIR / "fchart_KPI200_day.txt").rename(columns={"volume": "volume_k_shares"})
    df_kospi = parse_naver_fchart(NAVER_DIR / "fchart_KOSPI_day.txt")[["date", "close"]].rename(
        columns={"close": "kospi_close"}
    )
    df_etf = parse_naver_fchart(NAVER_DIR / "fchart_069500_day.txt")[["date", "close"]].rename(
        columns={"close": "kodex200_etf_close"}
    )
    df_yf_60m = parse_yahoo_chart(YAHOO_DIR / "ks200_60m.json")
    df_yf_1d = parse_yahoo_chart(YAHOO_DIR / "ks200_1d.json")

    yf_60m_daily = (
        df_yf_60m.sort_values("timestamp_kst")
        .groupby("date", as_index=False)
        .last()[["date", "close"]]
        .rename(columns={"close": "yahoo_ks200_60m_last"})
    ) if not df_yf_60m.empty else pd.DataFrame(columns=["date", "yahoo_ks200_60m_last"])

    yf_1d_daily = (
        df_yf_1d[["date", "close"]].drop_duplicates(subset=["date"]).rename(columns={"close": "yahoo_ks200_1d_close"})
    ) if not df_yf_1d.empty else pd.DataFrame(columns=["date", "yahoo_ks200_1d_close"])

    out = (
        df_kpi200
        .merge(df_kospi, on="date", how="left")
        .merge(df_etf, on="date", how="left")
        .merge(yf_60m_daily, on="date", how="left")
        .merge(yf_1d_daily, on="date", how="left")
    )

    krx_idx = load_krx_openapi_index("코스피 200", "kospi_dd_trd")
    if not krx_idx.empty:
        krx_sub = krx_idx[["date", "CLSPRC_IDX"]].rename(columns={"CLSPRC_IDX": "krx_official_close"})
        out = out.merge(krx_sub, on="date", how="left")
    else:
        out["krx_official_close"] = np.nan

    out["source"] = "naver_fchart_KPI200"
    out["timezone"] = "Asia/Seoul"
    out["date"] = pd.to_datetime(out["date"])
    out.to_parquet(DATA_DIR / "k200_index_daily.parquet", index=False)
    print(f"[build] k200_index_daily.parquet: {len(out)} rows ({out['date'].min().date()} .. {out['date'].max().date()})")

    # Intraday 1m (Naver KPI200/minute + Yahoo ^KS200 1m)
    naver_min_raw = json.loads((NAVER_DIR / "kpi200_minute_latest.json").read_text(encoding="utf-8"))
    df_nm = pd.DataFrame(naver_min_raw)
    if not df_nm.empty:
        df_nm["timestamp_kst"] = pd.to_datetime(df_nm["localDateTime"], format="%Y%m%d%H%M%S").dt.tz_localize("Asia/Seoul")
        df_nm["date"] = df_nm["timestamp_kst"].dt.date
        for col in ["openPrice", "highPrice", "lowPrice", "currentPrice", "accumulatedTradingVolume"]:
            df_nm[col] = pd.to_numeric(df_nm[col], errors="coerce")
        df_nm = df_nm.sort_values("timestamp_kst").reset_index(drop=True)
        # Despite Naver's JSON field name, values are already per-minute incremental volume (daily sum == fchart volume)
        df_nm["volume_k_shares"] = df_nm["accumulatedTradingVolume"]
        df_nm = df_nm.rename(
            columns={"openPrice": "open", "highPrice": "high", "lowPrice": "low", "currentPrice": "close"}
        )[["timestamp_kst", "date", "open", "high", "low", "close", "volume_k_shares"]]
        df_nm["source"] = "naver_stock_api_1m"
    else:
        df_nm = pd.DataFrame(columns=["timestamp_kst", "date", "open", "high", "low", "close", "volume_k_shares", "source"])

    df_ym1 = parse_yahoo_chart(YAHOO_DIR / "ks200_1m.json")
    if not df_ym1.empty:
        df_ym1["volume_k_shares"] = np.nan
        df_ym1["source"] = "yahoo_ks200_1m"
        df_ym1 = df_ym1[["timestamp_kst", "date", "open", "high", "low", "close", "volume_k_shares", "source"]]
        # Prefer Naver 1m where timestamps collide (Naver includes closing auction 15:30 & volume)
        df_1m = pd.concat([df_ym1, df_nm], ignore_index=True)
        df_1m = df_1m.drop_duplicates(subset=["timestamp_kst"], keep="last").sort_values("timestamp_kst")
    else:
        df_1m = df_nm
    df_1m["date"] = pd.to_datetime(df_1m["date"])
    df_1m["interval"] = "1m"
    df_1m["timezone"] = "Asia/Seoul"
    df_1m.to_parquet(DATA_DIR / "k200_index_intraday_1m.parquet", index=False)
    print(f"[build] k200_index_intraday_1m.parquet: {len(df_1m)} rows ({df_1m['timestamp_kst'].min()} .. {df_1m['timestamp_kst'].max()})")

    # Intraday 5m & 60m (Yahoo ^KS200)
    for tag, fname in [("5m", "ks200_5m.json"), ("60m", "ks200_60m.json")]:
        df_y = parse_yahoo_chart(YAHOO_DIR / fname)
        df_y = df_y[["timestamp_kst", "date", "open", "high", "low", "close", "volume"]].copy()
        df_y["date"] = pd.to_datetime(df_y["date"])
        df_y["source"] = f"yahoo_ks200_{tag}"
        df_y["interval"] = tag
        df_y["timezone"] = "Asia/Seoul"
        df_y.to_parquet(DATA_DIR / f"k200_index_intraday_{tag}.parquet", index=False)
        print(f"[build] k200_index_intraday_{tag}.parquet: {len(df_y)} rows ({df_y['timestamp_kst'].min()} .. {df_y['timestamp_kst'].max()})")

    return out


def build_futures(df_idx: pd.DataFrame) -> None:
    df_fut = parse_naver_fchart(NAVER_DIR / "fchart_FUT_day.txt").rename(columns={"volume": "volume_contracts"})
    df_fut["date"] = pd.to_datetime(df_fut["date"])
    df_idx_sub = df_idx[["date", "close"]].rename(columns={"close": "k200_spot_close"})
    out = df_fut.merge(df_idx_sub, on="date", how="left")
    out["basis_close_pts"] = out["close"] - out["k200_spot_close"]
    out["basis_close_pct"] = (out["basis_close_pts"] / out["k200_spot_close"]) * 100.0
    out["settlement_price"] = np.nan
    out["open_interest"] = np.nan
    out["front_month_contract"] = pd.NA
    out["source"] = "naver_fchart_FUT_continuous"
    out["timezone"] = "Asia/Seoul"

    # Merge official KRX Open API front-month settlement & OI if raw downloaded
    fut_dir = KRX_API_DIR / "fut_bydd_trd"
    if fut_dir.exists() and any(fut_dir.rglob("*.json")):
        k200_rows = []
        for p in sorted(fut_dir.rglob("*.json")):
            obj = json.loads(p.read_text(encoding="utf-8"))
            for r in obj.get("OutBlock_1", []):
                prod = (r.get("PROD_NM") or "").strip()
                mkt = (r.get("MKT_NM") or "").strip()
                if "코스피200선물" in prod.replace(" ", "") and "정규" in (mkt or "정규"):
                    k200_rows.append(r)
        if k200_rows:
            kf = pd.DataFrame(k200_rows)
            kf["date"] = pd.to_datetime(kf["BAS_DD"], format="%Y%m%d")
            for c in ["SETL_PRC", "ACC_OPNINT_QTY", "ACC_TRDVOL"]:
                kf[c] = pd.to_numeric(kf[c].astype(str).str.replace(",", ""), errors="coerce")
            # Nearest active front month by highest trading volume per date
            kf_front = kf.sort_values(["date", "ACC_TRDVOL"], ascending=[True, False]).drop_duplicates("date")
            kf_front = kf_front[["date", "ISU_NM", "SETL_PRC", "ACC_OPNINT_QTY"]]
            out = out.merge(kf_front, on="date", how="left")
            out["settlement_price"] = out["SETL_PRC"].combine_first(out["settlement_price"])
            out["open_interest"] = out["ACC_OPNINT_QTY"].combine_first(out["open_interest"])
            out["front_month_contract"] = out["ISU_NM"].combine_first(out["front_month_contract"])
            out = out.drop(columns=["ISU_NM", "SETL_PRC", "ACC_OPNINT_QTY"])

    out.to_parquet(DATA_DIR / "k200_futures_daily.parquet", index=False)
    print(f"[build] k200_futures_daily.parquet: {len(out)} rows ({out['date'].min().date()} .. {out['date'].max().date()})")


def parse_market_trend_daily(path: Path, is_futures: bool) -> pd.DataFrame:
    """Parse stock.naver.com/api/domestic/market/trend/daily JSONL into clean daily flow columns."""
    if not path.exists():
        return pd.DataFrame(columns=["date"])
    rows: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        bd = obj.get("bizdate")
        if not bd:
            continue
        by_g = {x.get("investorGubun"): x for x in obj.get("netAmounts", [])}

        def net_val_100m(g_codes: list[str]) -> float:
            total = 0.0
            found = False
            for c in g_codes:
                if c not in by_g:
                    continue
                found = True
                if is_futures:
                    bp = float(by_g[c].get("buyPrice") or 0)
                    sp = float(by_g[c].get("sellPrice") or 0)
                    total += (bp - sp) / 100.0  # buyPrice/sellPrice are in 1M KRW -> 100M KRW
                else:
                    total += float(by_g[c].get("diffValue") or 0) / 1e8  # KRW -> 100M KRW
            return total if found else np.nan

        def net_qty(g_codes: list[str]) -> float:
            total = 0.0
            found = False
            for c in g_codes:
                if c not in by_g:
                    continue
                found = True
                total += float(by_g[c].get("diffValue") or 0)
            return total if found else np.nan

        prefix = "futures" if is_futures else "kospi"
        rec: dict[str, object] = {
            "date": pd.to_datetime(bd, format="%Y%m%d"),
            f"{prefix}_individual": net_val_100m(["8000"]),
            f"{prefix}_foreign": net_val_100m(["9000", "9001"]),
            f"{prefix}_institutional": net_val_100m(["1000", "2000", "3000", "3100", "4000", "5000", "6000", "7000"]),
            f"{prefix}_other_corp": net_val_100m(["7100"]),
            f"{prefix}_financial": net_val_100m(["1000"]),
            f"{prefix}_insurance": net_val_100m(["2000"]),
            f"{prefix}_trust_private": net_val_100m(["3000", "3100"]),
            f"{prefix}_bank": net_val_100m(["4000"]),
            f"{prefix}_other_fin": net_val_100m(["5000"]),
            f"{prefix}_pension": net_val_100m(["6000", "7000"]),
        }
        if is_futures:
            rec["futures_individual_contracts"] = net_qty(["8000"])
            rec["futures_foreign_contracts"] = net_qty(["9000", "9001"])
            rec["futures_institutional_contracts"] = net_qty(["1000", "2000", "3000", "3100", "4000", "5000", "6000", "7000"])
            rec["futures_other_corp_contracts"] = net_qty(["7100"])
            rec["futures_financial_contracts"] = net_qty(["1000"])
            rec["futures_insurance_contracts"] = net_qty(["2000"])
            rec["futures_trust_private_contracts"] = net_qty(["3000", "3100"])
            rec["futures_pension_contracts"] = net_qty(["6000", "7000"])
            if "9999" in by_g:
                rec["futures_total_contracts_vol"] = float(by_g["9999"].get("buyQuant") or np.nan)
            else:
                rec["futures_total_contracts_vol"] = np.nan
        rows.append(rec)

    if not rows:
        return pd.DataFrame(columns=["date"])
    return pd.DataFrame(rows).drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)


def parse_trend_folder(code: str, prefix: str) -> pd.DataFrame:
    tdir = NAVER_DIR / "trends"
    rows = []
    for p in sorted(tdir.glob(f"trend_{code}_*.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
    if not rows:
        return pd.DataFrame(columns=["date"])
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["bizdate"], format="%Y%m%d")
    for raw_k, dst_k in [
        ("personalValue", f"{prefix}_individual"),
        ("foreignValue", f"{prefix}_foreign"),
        ("institutionalValue", f"{prefix}_institutional"),
    ]:
        df[dst_k] = pd.to_numeric(df[raw_k].astype(str).str.replace(",", "").str.replace("+", ""), errors="coerce")
    cols = ["date", f"{prefix}_individual", f"{prefix}_foreign", f"{prefix}_institutional"]
    return df[cols].drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)


def build_investor_flows() -> None:
    df_kospi = parse_market_trend_daily(NAVER_DIR / "market_trend_daily_KOSPI.jsonl", is_futures=False)
    df_fut = parse_market_trend_daily(NAVER_DIR / "market_trend_daily_FUT.jsonl", is_futures=True)
    df_kpi200 = parse_trend_folder("KPI200", "k200")

    out = df_kospi.merge(df_kpi200, on="date", how="outer").merge(df_fut, on="date", how="outer")
    out = out.sort_values("date").reset_index(drop=True)
    # K200 options investor flows are unavailable without KRX Data Marketplace login
    out["options_individual"] = np.nan
    out["options_foreign"] = np.nan
    out["options_institutional"] = np.nan
    out["unit_value"] = "100M_KRW"
    out["unit_futures_contracts"] = "contracts"
    out["source"] = "naver_market_trend_daily_plus_mstock_kpi200"
    out["timezone"] = "Asia/Seoul"
    out.to_parquet(DATA_DIR / "investor_flows_daily.parquet", index=False)
    print(f"[build] investor_flows_daily.parquet: {len(out)} rows ({out['date'].min().date()} .. {out['date'].max().date()})")


def build_usdkrw() -> None:
    # 1. FRED DEXKOUS
    df_fred = pd.read_csv(FRED_DIR / "DEXKOUS.csv")
    df_fred.columns = ["date_str", "fred_dexkous_noon_ny"]
    df_fred["date"] = pd.to_datetime(df_fred["date_str"])
    df_fred["fred_dexkous_noon_ny"] = pd.to_numeric(df_fred["fred_dexkous_noon_ny"], errors="coerce")
    df_fred = df_fred[["date", "fred_dexkous_noon_ny"]].dropna(subset=["fred_dexkous_noon_ny"])

    # 2. Yahoo KRW=X
    df_yf = parse_yahoo_chart(YAHOO_DIR / "krwx_1d.json")
    df_yf["date"] = pd.to_datetime(df_yf["date"])
    df_yf = (
        df_yf[["date", "open", "high", "low", "close"]]
        .drop_duplicates(subset=["date"])
        .rename(
            columns={
                "open": "yahoo_krwx_open",
                "high": "yahoo_krwx_high",
                "low": "yahoo_krwx_low",
                "close": "yahoo_krwx_close",
            }
        )
    )

    # 3. Naver FX_USDKRW (KEB Hana Bank daily closing rate)
    fx_raw = json.loads((NAVER_DIR / "fx_usdkrw_pages.json").read_text(encoding="utf-8"))
    df_nv = pd.DataFrame(fx_raw)
    df_nv["date"] = pd.to_datetime(df_nv["localTradedAt"])
    df_nv["naver_hana_close"] = pd.to_numeric(df_nv["closePrice"].astype(str).str.replace(",", ""), errors="coerce")
    df_nv = df_nv[["date", "naver_hana_close"]].drop_duplicates(subset=["date"])

    out = (
        df_fred
        .merge(df_yf, on="date", how="outer")
        .merge(df_nv, on="date", how="outer")
        .sort_values("date")
        .reset_index(drop=True)
    )
    out["primary_close"] = (
        out["naver_hana_close"]
        .combine_first(out["yahoo_krwx_close"])
        .combine_first(out["fred_dexkous_noon_ny"])
    )
    out["primary_source"] = np.where(
        out["naver_hana_close"].notna(),
        "naver_hana_seoul",
        np.where(out["yahoo_krwx_close"].notna(), "yahoo_krwx", "fred_dexkous"),
    )
    out.to_parquet(DATA_DIR / "usdkrw_daily.parquet", index=False)
    print(f"[build] usdkrw_daily.parquet: {len(out)} rows ({out['date'].min().date()} .. {out['date'].max().date()})")


def build_krx_openapi_products_if_available() -> None:
    # Build vkospi_daily.parquet and k200_options_eod.parquet if KRX Open API raw files exist
    vk = load_krx_openapi_index("코스피 200 변동성지수", "drvprod_dd_trd")
    if not vk.empty:
        vk_out = vk.rename(
            columns={
                "OPNPRC_IDX": "open",
                "HGPRC_IDX": "high",
                "LWPRC_IDX": "low",
                "CLSPRC_IDX": "close",
            }
        )[["date", "open", "high", "low", "close"]].copy()
        vk_out["date"] = pd.to_datetime(vk_out["date"])
        vk_out["source"] = "krx_openapi_drvprod_dd_trd"
        vk_out["timezone"] = "Asia/Seoul"
        vk_out.to_parquet(DATA_DIR / "vkospi_daily.parquet", index=False)
        print(f"[build] vkospi_daily.parquet: {len(vk_out)} rows")
    else:
        print("[skip] vkospi_daily.parquet: no raw/krx_openapi/drvprod_dd_trd files (needs KRX Open API key).")

    opt_dir = KRX_API_DIR / "opt_bydd_trd"
    if opt_dir.exists() and any(opt_dir.rglob("*.json")):
        cal = pd.read_csv(DATA_DIR / "krx_calendar.csv")
        rows = []
        for p in sorted(opt_dir.rglob("*.json")):
            obj = json.loads(p.read_text(encoding="utf-8"))
            for r in obj.get("OutBlock_1", []):
                prod = (r.get("PROD_NM") or "").replace(" ", "")
                if "코스피200" in prod and "미니" not in prod:
                    rows.append(r)
        if rows:
            df = pd.DataFrame(rows)
            df["date"] = pd.to_datetime(df["BAS_DD"], format="%Y%m%d")
            for c in ["TDD_OPNPRC", "TDD_HGPRC", "TDD_LWPRC", "TDD_CLSPRC", "NXTDD_BAS_PRC", "IMP_VOLT", "ACC_TRDVOL", "ACC_TRDVAL", "ACC_OPNINT_QTY"]:
                if c in df.columns:
                    df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce")
            # Parse expiry_type, pair key & strike from ISU_NM (e.g. "코스피200 C 202503 340.0", "코스피200 위클리(목) C 2503W2 340.0")
            def parse_opt_meta(name: str, prod: str) -> tuple[str, str, str, float]:
                if "월" in prod or "(월)" in name:
                    et = "mon_weekly"
                elif "목" in prod or "위클리" in prod or "W" in name:
                    et = "thu_weekly"
                else:
                    et = "monthly"
                s_name = str(name).strip()
                m_strike = re.search(r"(\d+(?:\.\d+)?)\s*$", s_name)
                strike = float(m_strike.group(1)) if m_strike else np.nan
                m_ym = re.search(r"(20\d{4})", s_name)
                ym = m_ym.group(1) if m_ym else ""
                # Strip C/P indicator and strike to create exact Call/Put pair key across weeklies too
                pair_key = re.sub(r"\s+[CP]\s+", " ", s_name)
                pair_key = re.sub(r"\s+(\d+(?:\.\d+)?)\s*$", "", pair_key).strip()
                return et, ym, pair_key, strike

            meta = [parse_opt_meta(n, p) for n, p in zip(df["ISU_NM"], df["PROD_NM"])]
            df["expiry_type"] = [m[0] for m in meta]
            df["contract_code_ym"] = [m[1] for m in meta]
            df["contract_pair_key"] = [m[2] for m in meta]
            df["strike"] = [m[3] for m in meta]
            m_map = cal[cal["is_monthly_expiry"]].set_index("monthly_contract_ym")["date"].to_dict()
            df["expiry_date"] = pd.to_datetime(
                df.apply(
                    lambda r: m_map.get(f"{r['contract_code_ym'][:4]}-{r['contract_code_ym'][4:]}")
                    if r["expiry_type"] == "monthly" and len(r["contract_code_ym"]) == 6
                    else None,
                    axis=1,
                ),
                errors="coerce",
            )
            df = df.rename(
                columns={
                    "RGHT_TP_NM": "call_put",
                    "ISU_CD": "symbol",
                    "ISU_NM": "contract_name",
                    "TDD_OPNPRC": "open",
                    "TDD_HGPRC": "high",
                    "TDD_LWPRC": "low",
                    "TDD_CLSPRC": "close",
                    "NXTDD_BAS_PRC": "settlement_price",
                    "IMP_VOLT": "implied_volatility",
                    "ACC_TRDVOL": "volume",
                    "ACC_TRDVAL": "trading_value_krw",
                    "ACC_OPNINT_QTY": "open_interest",
                }
            )
            df.to_parquet(DATA_DIR / "k200_options_eod.parquet", index=False)
            print(f"[build] k200_options_eod.parquet: {len(df)} rows")
    else:
        print("[skip] k200_options_eod.parquet: no raw/krx_openapi/opt_bydd_trd files (needs KRX Open API key).")


def main() -> None:
    df_idx = build_index_datasets()
    build_futures(df_idx)
    build_investor_flows()
    build_usdkrw()
    build_krx_openapi_products_if_available()


if __name__ == "__main__":
    main()
