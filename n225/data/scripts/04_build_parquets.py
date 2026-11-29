"""Build cleaned parquet datasets strictly from raw/ downloads under D:\\0dte\\n225\\data\\.

Re-runnable with:
    python -I D:\\0dte\\n225\\data\\scripts\\04_build_parquets.py

Hard rules enforced:
- Reads only from raw/, jpx_calendar.csv, n225_sq.csv inside DATA_DIR.
- Writes only cleaned .parquet files inside DATA_DIR.
- Stores ALL available rows from raw downloads (including >= 2025-07-01) untouched,
  while stdout logging strictly summarizes ONLY data dated < 2025-07-01.
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import re
import struct
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

DATA_DIR = Path(r"D:\0dte\n225\data")
RAW_DIR = DATA_DIR / "raw"
BLIND_CUTOFF = "2025-07-01"
JST = ZoneInfo("Asia/Tokyo")
NY_TZ = ZoneInfo("America/New_York")
LON_TZ = ZoneInfo("Europe/London")


# ---------------------------------------------------------------------------
# Pure-Python XLS (OLE2 + BIFF8) & XLSX readers (zero external deps beyond stdlib)
# ---------------------------------------------------------------------------

def _read_ole2_workbook_stream(data: bytes) -> bytes:
    if data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError("Not an OLE2 compound binary file")
    sec_size = 1 << struct.unpack_from("<H", data, 0x1E)[0]
    fat_count = struct.unpack_from("<I", data, 0x2C)[0]
    first_dir = struct.unpack_from("<I", data, 0x30)[0]
    mini_cutoff = struct.unpack_from("<I", data, 0x38)[0]
    first_minifat = struct.unpack_from("<I", data, 0x3C)[0]
    difat_first = struct.unpack_from("<I", data, 0x44)[0]
    difat = list(struct.unpack_from("<109I", data, 0x4C))

    def read_sec(s: int) -> bytes:
        off = (s + 1) * sec_size
        return data[off : off + sec_size]

    cur_d = difat_first
    while cur_d < 0xFFFFFFFA:
        b = read_sec(cur_d)
        ints = struct.unpack(f"<{sec_size // 4}I", b)
        difat.extend(ints[:-1])
        cur_d = ints[-1]

    fat: list[int] = []
    for fs in difat[:fat_count]:
        if fs < 0xFFFFFFFA:
            fat.extend(struct.unpack(f"<{sec_size // 4}I", read_sec(fs)))

    def read_chain(start: int) -> bytes:
        out = bytearray()
        s = start
        seen: set[int] = set()
        while s < 0xFFFFFFFA and s not in seen:
            seen.add(s)
            out.extend(read_sec(s))
            s = fat[s]
        return bytes(out)

    dir_bytes = read_chain(first_dir)
    entries = []
    for i in range(0, len(dir_bytes), 128):
        e = dir_bytes[i : i + 128]
        if len(e) < 128:
            break
        nlen = struct.unpack_from("<H", e, 0x40)[0]
        name = e[: nlen - 2].decode("utf-16-le", errors="replace") if nlen >= 2 else ""
        etype = e[0x42]
        start_s = struct.unpack_from("<I", e, 0x74)[0]
        sz = struct.unpack_from("<Q" if sec_size > 512 else "<I", e, 0x78)[0]
        entries.append((name, etype, start_s, sz))

    root = next(x for x in entries if x[1] == 5)
    target = next(x for x in entries if x[0].lower() == "workbook")
    if target[3] < mini_cutoff and first_minifat < 0xFFFFFFFA:
        minifat: list[int] = []
        ms = first_minifat
        while ms < 0xFFFFFFFA:
            minifat.extend(struct.unpack(f"<{sec_size // 4}I", read_sec(ms)))
            ms = fat[ms]
        ministream = read_chain(root[2])[: root[3]]
        out = bytearray()
        s = target[2]
        while s < 0xFFFFFFFA:
            out.extend(ministream[s * 64 : (s + 1) * 64])
            s = minifat[s]
        return bytes(out[: target[3]])
    return read_chain(target[2])[: target[3]]


def parse_xls_sheets(data: bytes) -> dict[str, dict[int, dict[int, object]]]:
    wb = _read_ole2_workbook_stream(data)
    pos = 0
    recs: list[tuple[int, bytes, list[bytes]]] = []
    while pos + 4 <= len(wb):
        rt, rl = struct.unpack_from("<HH", wb, pos)
        payload = wb[pos + 4 : pos + 4 + rl]
        pos += 4 + rl
        if rt == 0x003C and recs:
            recs[-1] = (recs[-1][0], recs[-1][1], recs[-1][2] + [payload])
        else:
            recs.append((rt, payload, []))

    sst: list[str] = []
    for rt, payload, conts in recs:
        if rt == 0x00FC:
            _, uniq = struct.unpack_from("<II", payload, 0)
            chunks = [payload] + conts
            ci, co = 0, 8

            def rb(n: int) -> bytes:
                nonlocal ci, co
                res = bytearray()
                while len(res) < n and ci < len(chunks):
                    take = min(n - len(res), len(chunks[ci]) - co)
                    res.extend(chunks[ci][co : co + take])
                    co += take
                    if co >= len(chunks[ci]):
                        ci += 1
                        co = 0
                return bytes(res)

            for _ in range(uniq):
                ln, flags = struct.unpack("<HB", rb(3))
                is_uni = bool(flags & 1)
                rt_cnt = struct.unpack("<H", rb(2))[0] if (flags & 8) else 0
                ph_sz = struct.unpack("<I", rb(4))[0] if (flags & 4) else 0
                chars: list[str] = []
                rem = ln
                while rem > 0 and ci < len(chunks):
                    if co >= len(chunks[ci]):
                        ci += 1
                        co = 0
                        if ci < len(chunks):
                            is_uni = bool(chunks[ci][co] & 1)
                            co += 1
                    avail = len(chunks[ci]) - co
                    bpc = 2 if is_uni else 1
                    take_c = min(rem, avail // bpc)
                    if take_c > 0:
                        raw_b = chunks[ci][co : co + take_c * bpc]
                        chars.append(
                            raw_b.decode("utf-16-le" if is_uni else "latin1", errors="replace")
                        )
                        co += take_c * bpc
                        rem -= take_c
                    else:
                        ci += 1
                        co = 0
                        if ci < len(chunks):
                            is_uni = bool(chunks[ci][co] & 1)
                            co += 1
                if rt_cnt:
                    rb(rt_cnt * 4)
                if ph_sz:
                    rb(ph_sz)
                sst.append("".join(chars))

    sheets: list[tuple[str, int]] = []
    for rt, payload, _ in recs:
        if rt == 0x0085:
            bof_off = struct.unpack_from("<I", payload, 0)[0]
            slen, sflags = payload[6], payload[7]
            name = (
                payload[8 : 8 + slen * 2].decode("utf-16-le", errors="replace")
                if (sflags & 1)
                else payload[8 : 8 + slen].decode("latin1", errors="replace")
            )
            sheets.append((name, bof_off))

    def decode_rk(rk: int) -> float:
        val = (
            (struct.unpack("<i", struct.pack("<I", rk))[0] >> 2)
            if (rk & 2)
            else struct.unpack("<d", b"\x00\x00\x00\x00" + struct.pack("<I", rk & 0xFFFFFFFC))[0]
        )
        return val / 100.0 if (rk & 1) else float(val)

    pos = 0
    cur_sheet: str | None = None
    out: dict[str, dict[int, dict[int, object]]] = {}
    while pos + 4 <= len(wb):
        rt, rl = struct.unpack_from("<HH", wb, pos)
        payload = wb[pos + 4 : pos + 4 + rl]
        for sname, bof_off in sheets:
            if pos == bof_off:
                cur_sheet = sname
                out[cur_sheet] = {}
        pos += 4 + rl
        if cur_sheet is None:
            continue
        if rt == 0x000A:
            cur_sheet = None
        elif rt == 0x00FD:
            r, c, _, idx = struct.unpack_from("<HHHI", payload, 0)
            out[cur_sheet].setdefault(r, {})[c] = sst[idx] if idx < len(sst) else ""
        elif rt == 0x0203:
            r, c, _, val = struct.unpack_from("<HHHd", payload, 0)
            out[cur_sheet].setdefault(r, {})[c] = val
        elif rt == 0x027E:
            r, c, _, rk = struct.unpack_from("<HHHI", payload, 0)
            out[cur_sheet].setdefault(r, {})[c] = decode_rk(rk)
        elif rt == 0x00BD:
            r, c0 = struct.unpack_from("<HH", payload, 0)
            n = (len(payload) - 6) // 6
            for k in range(n):
                _, rk = struct.unpack_from("<HI", payload, 4 + k * 6)
                out[cur_sheet].setdefault(r, {})[c0 + k] = decode_rk(rk)
        elif rt == 0x0204:
            r, c, _, slen = struct.unpack_from("<HHHH", payload, 0)
            out[cur_sheet].setdefault(r, {})[c] = payload[8 : 8 + slen].decode(
                "latin1", errors="replace"
            )
    return out


def _col_to_idx(ref: str) -> int:
    col_str = "".join(ch for ch in ref if ch.isalpha())
    idx = 0
    for ch in col_str:
        idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
    return idx - 1


def parse_xlsx_sheet_indexed(data: bytes, sheet_path: str = "xl/worksheets/sheet1.xml") -> dict[int, dict[int, str]]:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        ss: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root:
                if si.tag.endswith("si"):
                    ss.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("t")))
        ws_root = ET.fromstring(zf.read(sheet_path))
    rows: dict[int, dict[int, str]] = {}
    for row in ws_root.iter():
        if row.tag.endswith("row"):
            rnum = int(row.attrib.get("r", "0")) - 1
            rmap: dict[int, str] = {}
            for c in row:
                ref = c.attrib.get("r", "")
                cidx = _col_to_idx(ref) if ref else len(rmap)
                t = c.attrib.get("t", "")
                v_el = next((x for x in c if x.tag.endswith("v")), None)
                if v_el is not None and v_el.text is not None:
                    v = v_el.text
                    if t == "s" and v.isdigit():
                        v = ss[int(v)]
                    rmap[cidx] = v
                else:
                    is_el = next((x for x in c if x.tag.endswith("is")), None)
                    if is_el is not None:
                        rmap[cidx] = "".join(x.text or "" for x in is_el.iter() if x.tag.endswith("t"))
            rows[rnum] = rmap
    return rows


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def log_pre_blind(name: str, df: pd.DataFrame, date_col: str = "date") -> None:
    if df.empty:
        print(f"[build] {name}: pre-2025-07-01 rows=0 (empty table)", flush=True)
        return
    pre = df[df[date_col].astype(str) < BLIND_CUTOFF]
    if pre.empty:
        print(
            f"[build] {name}: pre-2025-07-01 rows=0 (available window starts at/after blinding cutoff)",
            flush=True,
        )
    else:
        print(
            f"[build] {name}: pre-2025-07-01 rows={len(pre)} range={pre[date_col].min()}..{pre[date_col].max()}",
            flush=True,
        )


def load_yahoo_daily(json_path: Path, date_tz: ZoneInfo) -> pd.DataFrame:
    obj = json.loads(json_path.read_text(encoding="utf-8"))
    res = obj["chart"]["result"][0]
    ts = res.get("timestamp", [])
    q = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose", [None] * len(ts))
    rows = []
    for i, t in enumerate(ts):
        dt_ex = dt.datetime.fromtimestamp(t, date_tz)
        dt_j = dt.datetime.fromtimestamp(t, JST)
        rows.append(
            {
                "date": dt_ex.strftime("%Y-%m-%d"),
                "ts_utc": int(t),
                "ts_jst": dt_j.strftime("%Y-%m-%d %H:%M:%S%z"),
                "open": q["open"][i],
                "high": q["high"][i],
                "low": q["low"][i],
                "close": q["close"][i],
                "adjclose": adj[i] if i < len(adj) else None,
                "volume": q["volume"][i],
            }
        )
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(["date", "ts_utc"]).drop_duplicates("date", keep="last").reset_index(drop=True)
    return df


def load_yahoo_intraday(json_path: Path, interval: str) -> pd.DataFrame:
    obj = json.loads(json_path.read_text(encoding="utf-8"))
    res = obj["chart"]["result"][0]
    ts = res.get("timestamp", [])
    q = res["indicators"]["quote"][0]
    rows = []
    for i, t in enumerate(ts):
        dt_u = dt.datetime.fromtimestamp(t, dt.timezone.utc)
        dt_j = dt_u.astimezone(JST)
        rows.append(
            {
                "timestamp_utc": pd.Timestamp(dt_u),
                "dt_jst": dt_j.strftime("%Y-%m-%d %H:%M:%S%z"),
                "date_jst": dt_j.strftime("%Y-%m-%d"),
                "time_jst": dt_j.strftime("%H:%M:%S"),
                "open": q["open"][i],
                "high": q["high"][i],
                "low": q["low"][i],
                "close": q["close"][i],
                "volume": q["volume"][i],
                "interval": interval,
            }
        )
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(
            columns=[
                "timestamp_utc",
                "dt_jst",
                "date_jst",
                "time_jst",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "interval",
            ]
        )
    else:
        df = (
            df.dropna(subset=["open", "high", "low", "close"], how="all")
            .sort_values("timestamp_utc")
            .drop_duplicates("timestamp_utc", keep="last")
            .reset_index(drop=True)
        )
    return df


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------

def build_index_daily(cal: pd.DataFrame, sq: pd.DataFrame) -> pd.DataFrame:
    fred = pd.read_csv(RAW_DIR / "fred" / "NIKKEI225.csv")
    fred = fred.rename(columns={"observation_date": "date", "NIKKEI225": "fred_close"})
    fred["fred_close"] = pd.to_numeric(fred["fred_close"], errors="coerce")
    fred = fred.dropna(subset=["fred_close"]).drop_duplicates("date", keep="last")

    yh = load_yahoo_daily(RAW_DIR / "yahoo" / "n225_1d.json", JST)
    yh = yh.rename(
        columns={
            "open": "yahoo_open",
            "high": "yahoo_high",
            "low": "yahoo_low",
            "close": "yahoo_close",
            "adjclose": "yahoo_adjclose",
            "volume": "yahoo_volume",
        }
    )
    yh = yh[["date", "yahoo_open", "yahoo_high", "yahoo_low", "yahoo_close", "yahoo_adjclose", "yahoo_volume"]]

    df = pd.merge(fred, yh, on="date", how="outer").sort_values("date").reset_index(drop=True)
    df["close"] = df["yahoo_close"].combine_first(df["fred_close"])
    df["open"] = df["yahoo_open"]
    df["high"] = df["yahoo_high"]
    df["low"] = df["yahoo_low"]
    df["volume"] = df["yahoo_volume"]
    df["close_source"] = np.where(df["yahoo_close"].notna(), "yahoo+fred" if False else "yahoo_or_both", "fred_only")
    df["close_source"] = np.where(
        df["yahoo_close"].notna() & df["fred_close"].notna(),
        "both_yahoo_and_fred",
        np.where(df["yahoo_close"].notna(), "yahoo_only", "fred_only"),
    )
    df["timezone"] = "Asia/Tokyo"

    # Merge SQ values (keep monthly + weekly columns cleanly when multiple SQs land on same Friday e.g. monthly + legacy? Wait check duplicates)
    sq_idx = (
        sq.sort_values(["sq_date", "expiry_type"])
        .drop_duplicates("sq_date", keep="first")
        .rename(
            columns={
                "sq_date": "date",
                "n225_sq_value": "sq_value",
                "product": "sq_product",
                "expiry_type": "sq_expiry_type",
                "nikkei_vi_sq_value": "nikkei_vi_sq_value",
            }
        )[["date", "sq_value", "sq_product", "sq_expiry_type", "nikkei_vi_sq_value"]]
    )
    df = pd.merge(df, sq_idx, on="date", how="left")

    cal_cols = cal[
        [
            "date",
            "is_cash_trading_day",
            "is_drv_trading_day",
            "is_monthly_sq",
            "is_weekly_fri_sq",
            "is_weekly_wed_sq",
        ]
    ]
    df = pd.merge(df, cal_cols, on="date", how="left")

    out_path = DATA_DIR / "n225_index_daily.parquet"
    df.to_parquet(out_path, index=False)
    log_pre_blind("n225_index_daily.parquet", df, "date")
    return df


def build_index_intraday() -> None:
    for iv, fname in [("60m", "n225_60m.json"), ("5m", "n225_5m.json"), ("1m", "n225_1m.json")]:
        df = load_yahoo_intraday(RAW_DIR / "yahoo" / fname, iv)
        out_name = f"n225_index_intraday_{iv}.parquet"
        df.to_parquet(DATA_DIR / out_name, index=False)
        log_pre_blind(out_name, df, "date_jst")


def build_futures_and_continuous(idx_daily: pd.DataFrame) -> None:
    niy = load_yahoo_daily(RAW_DIR / "yahoo" / "niy_f_1d.json", NY_TZ).rename(
        columns={
            "ts_utc": "niy_ts_utc",
            "ts_jst": "niy_ts_jst",
            "open": "niy_open",
            "high": "niy_high",
            "low": "niy_low",
            "close": "niy_close",
            "volume": "niy_volume",
        }
    )[["date", "niy_ts_utc", "niy_ts_jst", "niy_open", "niy_high", "niy_low", "niy_close", "niy_volume"]]

    nkd = load_yahoo_daily(RAW_DIR / "yahoo" / "nkd_f_1d.json", NY_TZ).rename(
        columns={
            "ts_utc": "nkd_ts_utc",
            "ts_jst": "nkd_ts_jst",
            "open": "nkd_open",
            "high": "nkd_high",
            "low": "nkd_low",
            "close": "nkd_close",
            "volume": "nkd_volume",
        }
    )[["date", "nkd_ts_utc", "nkd_ts_jst", "nkd_open", "nkd_high", "nkd_low", "nkd_close", "nkd_volume"]]

    fut = pd.merge(niy, nkd, on="date", how="outer").sort_values("date").reset_index(drop=True)
    spot = idx_daily[["date", "close"]].rename(columns={"close": "spot_close"})
    fut = pd.merge(fut, spot, on="date", how="left")
    fut["niy_minus_nkd_pts"] = fut["niy_close"] - fut["nkd_close"]
    fut["niy_minus_spot_pts"] = fut["niy_close"] - fut["spot_close"]
    fut["cme_trade_date_tz"] = "America/New_York"
    fut["ose_contract_data_note"] = "OSE per-contract OHLC/settlement/OI requires J-Quants Premium; CME continuous shown"

    fut.to_parquet(DATA_DIR / "n225_futures_daily.parquet", index=False)
    log_pre_blind("n225_futures_daily.parquet", fut, "date")

    # Front-month continuous proxy built from CME NIY=F (JPY-denominated Nikkei 225 futures)
    cont = fut.dropna(subset=["niy_close"]).copy()
    cont = pd.DataFrame(
        {
            "date": cont["date"],
            "open": cont["niy_open"],
            "high": cont["niy_high"],
            "low": cont["niy_low"],
            "close": cont["niy_close"],
            "volume": cont["niy_volume"],
            "spot_close": cont["spot_close"],
            "basis_pts": cont["niy_minus_spot_pts"],
            "basis_pct": (cont["niy_minus_spot_pts"] / cont["spot_close"]) * 100.0,
            "symbol": "NIY=F",
            "contract_unit_jpy": 500,
            "proxy_for": "OSE Nikkei 225 mini futures (JPY 100 multiplier unavailable free per contract)",
            "trade_date_tz": "America/New_York",
            "ts_jst": cont["niy_ts_jst"],
            "roll_rule": "Yahoo Finance CME NIY=F front-month continuous auto-roll on quarterly expiry",
        }
    ).reset_index(drop=True)
    cont.to_parquet(DATA_DIR / "n225m_front_continuous.parquet", index=False)
    log_pre_blind("n225m_front_continuous.parquet", cont, "date")


def build_usdjpy_daily() -> None:
    fred = pd.read_csv(RAW_DIR / "fred" / "DEXJPUS.csv")
    fred = fred.rename(columns={"observation_date": "date", "DEXJPUS": "fred_dexjpus"})
    fred["fred_dexjpus"] = pd.to_numeric(fred["fred_dexjpus"], errors="coerce")
    fred = fred.dropna(subset=["fred_dexjpus"]).drop_duplicates("date", keep="last")

    yh = load_yahoo_daily(RAW_DIR / "yahoo" / "jpyx_1d.json", LON_TZ).rename(
        columns={
            "open": "yahoo_open",
            "high": "yahoo_high",
            "low": "yahoo_low",
            "close": "yahoo_close",
            "ts_jst": "yahoo_ts_jst",
        }
    )[["date", "yahoo_open", "yahoo_high", "yahoo_low", "yahoo_close", "yahoo_ts_jst"]]

    df = pd.merge(fred, yh, on="date", how="outer").sort_values("date").reset_index(drop=True)
    df["fred_obs_time"] = "12:00 America/New_York"
    df["yahoo_bar_start_time"] = "00:00 Europe/London"
    df["close_diff_same_date"] = df["yahoo_close"] - df["fred_dexjpus"]

    df.to_parquet(DATA_DIR / "usdjpy_daily.parquet", index=False)
    log_pre_blind("usdjpy_daily.parquet", df, "date")


# ---------------------------------------------------------------------------
# JPX Investor Flows (Derivatives Tousi_DV CSVs + Cash Equities XLS/XLSX)
# ---------------------------------------------------------------------------

VOL_MULT_MAP = {"1_unit": 1.0, "10_units": 10.0, "100_units": 100.0, "1000_units": 1000.0, "1000_shares": 1000.0}
VAL_MULT_MAP = {"1_jpy": 1.0, "100_jpy": 100.0, "1000_jpy": 1000.0, "10000_jpy": 10000.0, "100m_jpy": 100_000_000.0}

VOL_UNIT_MAP = {"0": "1_unit", "1": "10_units", "2": "100_units", "3": "1000_units"}
VAL_UNIT_MAP = {"0": "1_jpy", "2": "100_jpy", "3": "1000_jpy", "4": "10000_jpy", "8": "100m_jpy"}
CYCLE_MAP = {"1": "weekly", "2": "monthly", "3": "annual"}
INV_CODE_MAP = {
    "10": ("proprietary", "total"),
    "20": ("financial_institutions", "total"),
    "21": ("life_nonlife_insurance", "financial_institutions"),
    "22": ("city_regional_banks", "financial_institutions"),
    "23": ("trust_banks", "financial_institutions"),
    "24": ("other_financials", "financial_institutions"),
    "30": ("institutions", "total"),
    "31": ("investment_trusts", "institutions"),
    "32": ("business_cos", "institutions"),
    "33": ("other_cos", "institutions"),
    "41": ("securities_cos", "brokerage"),
    "50": ("individuals", "brokerage"),
    "60": ("foreigners", "brokerage"),
    "70": ("brokerage", "total"),
    "80": ("market_total", "total"),
}
DRV_PROD_MAP = {
    "301": "Nikkei 225 Futures",
    "302": "TOPIX Futures",
    "303": "Nikkei 225 Options - Put",
    "304": "Nikkei 225 Options - Call",
    "307": "JGB(10-year) Futures",
    "308": "TOPIX Options - Put",
    "309": "TOPIX Options - Call",
    "312": "Options on JGB(10-year) Futures - Call",
    "313": "Nikkei 225 mini",
    "314": "mini-TOPIX Futures",
    "315": "Nikkei 225 VI Futures",
    "316": "Options on JGB(10-year) Futures - Put",
    "317": "Securities Options - Put",
    "318": "Securities Options - Call",
    "319": "TSE REIT Index Futures",
    "320": "JPX-Nikkei 400 Futures",
    "321": "JPX-Nikkei 400 Options - Put",
    "322": "JPX-Nikkei 400 Options - Call",
    "323": "OSE DJIA Futures",
    "324": "TSE Growth Market 250 Index Futures",
    "325": "FTSE China 50 Index Futures",
    "326": "TAIEX Futures",
    "328": "mini-20-year JGB Futures",
    "329": "JPX Prime 150 Index Futures",
    "330": "mini-10-year JGB Futures (Cash-Settled)",
    "331": "Nikkei 225 Micro Futures",
    "332": "Nikkei 225 mini Options - Put",
    "333": "Nikkei 225 mini Options - Call",
    "334": "3-Month TONA Futures",
}


def _compute_jpx_pub_date(period_to: str, cash_bdays: list[str]) -> str | None:
    """JPX rule: published ~15:30 JST on 4th cash business day of week following period_to."""
    if not period_to or len(period_to) != 10:
        return None
    d = dt.date.fromisoformat(period_to)
    # Next week Monday strictly after the week containing d
    days_to_next_mon = 7 - d.weekday()
    next_mon = d + dt.timedelta(days=days_to_next_mon)
    next_mon_str = next_mon.isoformat()
    # Find first business day >= next_mon_str, then take the 4th business day of that week block
    import bisect
    pos = bisect.bisect_left(cash_bdays, next_mon_str)
    idx = pos + 3
    if idx < len(cash_bdays):
        return cash_bdays[idx]
    return None


def _fmt_ymd(s: str) -> str:
    s = s.strip()
    if len(s) == 8 and s.isdigit():
        return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
    return s


def _to_float(v: object) -> float:
    if v is None:
        return float("nan")
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").replace("%", "").strip()
    if not s or s == "-":
        return float("nan")
    try:
        return float(s)
    except ValueError:
        return float("nan")


def _parse_derivatives_tousi_dv(cash_bdays: list[str]) -> list[dict]:
    sec_dir = RAW_DIR / "jpx" / "sector"
    rows_out: list[dict] = []
    seen_keys: set[tuple] = set()
    for p in sorted(sec_dir.glob("Tousi_DV_*.csv")):
        with open(p, "r", encoding="cp932", errors="replace") as f:
            for r in csv.reader(f):
                if len(r) < 24:
                    continue
                pcode = r[0].strip()
                cycle_code = r[3].strip()
                cycle = CYCLE_MAP.get(cycle_code, cycle_code)
                pfrom = _fmt_ymd(r[5])
                pto = _fmt_ymd(r[6])
                icode = r[7].strip()
                key = ("derivatives", pcode, cycle, pfrom, pto, icode)
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                igrp, sub = INV_CODE_MAP.get(icode, (f"code_{icode}", "other"))
                pub_date = _compute_jpx_pub_date(pto, cash_bdays)
                rows_out.append(
                    {
                        "market": "OSE Derivatives",
                        "source_family": "jpx_tousi_dv",
                        "product_code": pcode,
                        "product_name": DRV_PROD_MAP.get(pcode, f"Product_{pcode}"),
                        "cycle": cycle,
                        "period_code": r[4].strip(),
                        "period_from": pfrom,
                        "period_to": pto,
                        "pub_date": pub_date,
                        "pub_time_jst": "15:30",
                        "investor_code": icode,
                        "investor_group": igrp,
                        "sub_detail": sub,
                        "unit_vol": VOL_UNIT_MAP.get(r[1].strip(), r[1].strip()),
                        "unit_val": VAL_UNIT_MAP.get(r[2].strip(), r[2].strip()),
                        "sales_vol": _to_float(r[8]),
                        "sales_vol_pct": _to_float(r[9]),
                        "sales_balance_vol": _to_float(r[10]),
                        "sales_val": _to_float(r[11]),
                        "sales_val_pct": _to_float(r[12]),
                        "sales_balance_val": _to_float(r[13]),
                        "purchase_vol": _to_float(r[14]),
                        "purchase_vol_pct": _to_float(r[15]),
                        "purchase_balance_vol": _to_float(r[16]),
                        "purchase_val": _to_float(r[17]),
                        "purchase_val_pct": _to_float(r[18]),
                        "purchase_balance_val": _to_float(r[19]),
                        "total_vol": _to_float(r[20]),
                        "total_vol_pct": _to_float(r[21]),
                        "total_val": _to_float(r[22]),
                        "total_val_pct": _to_float(r[23]),
                        "net_purchase_vol": _to_float(r[14]) - _to_float(r[8]),
                        "net_purchase_val": _to_float(r[17]) - _to_float(r[11]),
                        "source_file": p.name,
                    }
                )
    return rows_out


def _parse_eq_period_from_xls(sheet_rows: dict[int, dict[int, object]], fname: str) -> tuple[str, str, str, str]:
    r3_txt = " ".join(str(v) for v in sheet_rows.get(3, {}).values())
    m_y = re.search(r"(20\d{2})", r3_txt)
    year = int(m_y.group(1)) if m_y else 2000
    m_mmdd = re.search(r"\(\s*(\d{1,2})/(\d{1,2})\s*[-～~]\s*(\d{1,2})/(\d{1,2})\s*\)", r3_txt)
    if m_mmdd:
        m1, d1, m2, d2 = map(int, m_mmdd.groups())
        pfrom = f"{year:04d}-{m1:02d}-{d1:02d}"
        pto = f"{year:04d}-{m2:02d}-{d2:02d}"
    else:
        pfrom = f"{year:04d}-01-01"
        pto = f"{year:04d}-12-31"
    if "_m" in fname:
        cycle = "monthly"
        mcode = re.search(r"_m(\d{4})", fname)
        pcode = f"20{mcode.group(1)}" if mcode else fname
    elif "_y" in fname:
        cycle = "annual"
        pcode = f"{year:04d}000"
    else:
        cycle = "weekly"
        pcode = fname
    return cycle, pcode, pfrom, pto


def _extract_xls_equity_metrics(sheet_rows: dict[int, dict[int, object]]) -> dict[tuple[str, str], dict[str, float]]:
    # Map lowercase English label tokens at col 0 to canonical (investor_group, sub_detail)
    # Rows come in triples: Sales (r), Purchases (r+1), Total (r+2) for standard sections,
    # and single rows for Individual Cash/Margin & Foreigners Institutions/Individuals.
    LABEL_MAP = {
        "Proprietary": ("proprietary", "total"),
        "Brokerage": ("brokerage", "total"),
        "Total": ("market_total", "total"),
        "Institutions": ("institutions", "total"),
        "Individuals": ("individuals", "brokerage"),
        "Foreigners": ("foreigners", "brokerage"),
        "Securities Cos.": ("securities_cos", "brokerage"),
        "Investment": ("investment_trusts", "institutions"),
        "Business Cos.": ("business_cos", "institutions"),
        "Other Cos.": ("other_cos", "institutions"),
        "Financial": ("financial_institutions", "total"),
        "Life & Non-Life": ("life_nonlife_insurance", "financial_institutions"),
        "City & Regional BK": ("city_regional_banks", "financial_institutions"),
        "Trust BK": ("trust_banks", "financial_institutions"),
        "Other Financials": ("other_financials", "financial_institutions"),
    }
    res: dict[tuple[str, str], dict[str, float]] = {}
    in_foreign_split = False
    for r in sorted(sheet_rows):
        c0 = str(sheet_rows[r].get(0, "")).strip()
        c2 = str(sheet_rows[r].get(2, "")).strip()
        if "海外投資家売買における" in c0 or c0.endswith("Foreign"):
            in_foreign_split = True
            continue
        if in_foreign_split:
            if "Institutions" in c0:
                sales = _to_float(sheet_rows[r].get(3))
                purch = _to_float(sheet_rows[r].get(5))
                res[("foreigners_institutions", "foreigners")] = {
                    "sales": sales,
                    "purchases": purch,
                    "total": sales + purch,
                    "balance": purch - sales,
                }
            elif "Individuals" in c0:
                sales = _to_float(sheet_rows[r].get(3))
                purch = _to_float(sheet_rows[r].get(5))
                res[("foreigners_individuals", "foreigners")] = {
                    "sales": sales,
                    "purchases": purch,
                    "total": sales + purch,
                    "balance": purch - sales,
                }
            continue

        if "Individual Cash" in c0 or "Individual Margin" in c0 or "Proprietary Cash" in c0 or "Proprietary Margin" in c0:
            key = (
                ("individuals_cash", "individuals") if "Individual Cash" in c0
                else ("individuals_margin", "individuals") if "Individual Margin" in c0
                else ("proprietary_cash", "proprietary") if "Proprietary Cash" in c0
                else ("proprietary_margin", "proprietary")
            )
            sales = _to_float(sheet_rows[r].get(2))
            purch = _to_float(sheet_rows[r].get(4))
            res[key] = {
                "sales": sales,
                "purchases": purch,
                "total": sales + purch,
                "balance": purch - sales,
            }
            continue

        if c2 == "Purchases":
            # Look at row r (Purchases) and r-1 (Sales) and r+1 (Total)
            c0_prev = str(sheet_rows.get(r - 1, {}).get(0, "")).strip()
            c0_next = str(sheet_rows.get(r + 1, {}).get(0, "")).strip()
            lbl = LABEL_MAP.get(c0) or LABEL_MAP.get(c0_prev) or LABEL_MAP.get(c0_next)
            if lbl is None:
                continue
            sales = _to_float(sheet_rows.get(r - 1, {}).get(4))
            sales_pct = _to_float(sheet_rows.get(r - 1, {}).get(5))
            purch = _to_float(sheet_rows[r].get(4))
            purch_pct = _to_float(sheet_rows[r].get(5))
            tot = _to_float(sheet_rows.get(r + 1, {}).get(4))
            tot_pct = _to_float(sheet_rows.get(r + 1, {}).get(5))
            res[lbl] = {
                "sales": sales,
                "sales_pct": sales_pct,
                "purchases": purch,
                "purchases_pct": purch_pct,
                "total": tot,
                "total_pct": tot_pct,
                "balance": purch - sales,
            }
    return res


def _parse_equities_flows(cash_bdays: list[str]) -> list[dict]:
    eq_dir = RAW_DIR / "jpx" / "equities"
    rows_out: list[dict] = []

    # Collect (name, bytes) pairs for stock_val & stock_vol xls (including 20220104-20220401.zip)
    xls_blobs: dict[str, bytes] = {}
    for p in sorted(eq_dir.glob("stock_*.xls")):
        xls_blobs[p.name] = p.read_bytes()
    z22 = eq_dir / "20220104-20220401.zip"
    if z22.exists():
        with zipfile.ZipFile(z22) as zf:
            for nm in zf.namelist():
                if nm.lower().endswith(".xls"):
                    xls_blobs[Path(nm).name] = zf.read(nm)

    # Pair stock_val_* with stock_vol_*
    val_names = sorted(k for k in xls_blobs if k.startswith("stock_val_"))
    for vname in val_names:
        vol_name = vname.replace("stock_val_", "stock_vol_", 1)
        val_sheets = parse_xls_sheets(xls_blobs[vname])
        vol_sheets = parse_xls_sheets(xls_blobs[vol_name]) if vol_name in xls_blobs else {}
        for sname, v_rows in val_sheets.items():
            cycle, pcode, pfrom, pto = _parse_eq_period_from_xls(v_rows, vname)
            pub_date = _compute_jpx_pub_date(pto, cash_bdays)
            val_metrics = _extract_xls_equity_metrics(v_rows)
            vol_metrics = _extract_xls_equity_metrics(vol_sheets.get(sname, {})) if sname in vol_sheets else {}
            all_keys = sorted(set(val_metrics.keys()) | set(vol_metrics.keys()))
            for (igrp, sub) in all_keys:
                vm = val_metrics.get((igrp, sub), {})
                sm = vol_metrics.get((igrp, sub), {})
                s_val = vm.get("sales", float("nan"))
                p_val = vm.get("purchases", float("nan"))
                s_vol = sm.get("sales", float("nan"))
                p_vol = sm.get("purchases", float("nan"))
                rows_out.append(
                    {
                        "market": f"Equities_{sname}",
                        "source_family": "jpx_equities_xls",
                        "product_code": "EQ",
                        "product_name": f"Cash Equities ({sname})",
                        "cycle": cycle,
                        "period_code": pcode,
                        "period_from": pfrom,
                        "period_to": pto,
                        "pub_date": pub_date,
                        "pub_time_jst": "15:30",
                        "investor_code": igrp,
                        "investor_group": igrp,
                        "sub_detail": sub,
                        "unit_vol": "1000_shares",
                        "unit_val": "1000_jpy",
                        "sales_vol": s_vol,
                        "sales_vol_pct": sm.get("sales_pct", float("nan")),
                        "sales_balance_vol": max(0.0, s_vol - p_vol) if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan"),
                        "sales_val": s_val,
                        "sales_val_pct": vm.get("sales_pct", float("nan")),
                        "sales_balance_val": max(0.0, s_val - p_val) if not np.isnan(s_val) and not np.isnan(p_val) else float("nan"),
                        "purchase_vol": p_vol,
                        "purchase_vol_pct": sm.get("purchases_pct", float("nan")),
                        "purchase_balance_vol": max(0.0, p_vol - s_vol) if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan"),
                        "purchase_val": p_val,
                        "purchase_val_pct": vm.get("purchases_pct", float("nan")),
                        "purchase_balance_val": max(0.0, p_val - s_val) if not np.isnan(s_val) and not np.isnan(p_val) else float("nan"),
                        "total_vol": sm.get("total", s_vol + p_vol if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan")),
                        "total_vol_pct": sm.get("total_pct", float("nan")),
                        "total_val": vm.get("total", s_val + p_val if not np.isnan(s_val) and not np.isnan(p_val) else float("nan")),
                        "total_val_pct": vm.get("total_pct", float("nan")),
                        "net_purchase_vol": p_vol - s_vol if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan"),
                        "net_purchase_val": p_val - s_val if not np.isnan(s_val) and not np.isnan(p_val) else float("nan"),
                        "source_file": vname,
                    }
                )

    # Also parse modern combined .xlsx files (stock_1_m*.xlsx, stock_1_w_*.xlsx)
    XLSX_GROUPS = [
        (3, "proprietary_cash", "proprietary"),
        (7, "proprietary_margin", "proprietary"),
        (11, "individuals_cash", "individuals"),
        (15, "individuals_margin", "individuals"),
        (19, "foreigners_institutions", "foreigners"),
        (23, "foreigners_individuals", "foreigners"),
        (27, "securities_cos", "brokerage"),
        (31, "investment_trusts", "institutions"),
        (35, "business_cos", "institutions"),
        (39, "other_cos", "institutions"),
        (43, "life_nonlife_insurance", "financial_institutions"),
        (47, "city_regional_banks", "financial_institutions"),
        (51, "trust_banks", "financial_institutions"),
        (55, "other_financials", "financial_institutions"),
    ]
    for xp in sorted(eq_dir.glob("stock_1_*.xlsx")):
        xrows = parse_xlsx_sheet_indexed(xp.read_bytes())
        is_w = "_w_" in xp.name
        cycle = "weekly" if is_w else "monthly"
        m_w = re.search(r"_w_(\d{8})_(\d{8})", xp.name)
        m_m = re.search(r"_m(\d{6})", xp.name)
        if m_w:
            pfrom, pto = _fmt_ymd(m_w.group(1)), _fmt_ymd(m_w.group(2))
            pcode = f"{m_w.group(1)}_{m_w.group(2)}"
        elif m_m:
            ym = m_m.group(1)
            y, m = int(ym[:4]), int(ym[4:6])
            last_day = (dt.date(y + (m == 12), (m % 12) + 1, 1) - dt.timedelta(days=1))
            pfrom = f"{y:04d}-{m:02d}-01"
            pto = last_day.isoformat()
            pcode = ym
        else:
            continue
        pub_date = _compute_jpx_pub_date(pto, cash_bdays)

        # Data starts at row index 7 in 0-based rows (Excel row 8): pairs of Shares / Value rows per market
        cur_mkt = ""
        paired: dict[str, dict[str, dict[int, float]]] = {}
        for r in sorted(xrows):
            if r < 7:
                continue
            rmap = xrows[r]
            mkt_raw = rmap.get(1, "").strip()
            if mkt_raw:
                cur_mkt = mkt_raw.splitlines()[-1].strip()
            kind = rmap.get(2, "")
            if "Shares" in kind:
                ktype = "vol"
            elif "Value" in kind:
                ktype = "val"
            else:
                continue
            paired.setdefault(cur_mkt, {})[ktype] = {c: _to_float(v) for c, v in rmap.items()}

        for mkt_label, dmap in paired.items():
            vol_r = dmap.get("vol", {})
            val_r = dmap.get("val", {})
            for col0, igrp, sub in XLSX_GROUPS:
                s_vol = vol_r.get(col0, float("nan"))
                p_vol = vol_r.get(col0 + 1, float("nan"))
                t_vol = vol_r.get(col0 + 3, float("nan"))
                s_val = val_r.get(col0, float("nan"))
                p_val = val_r.get(col0 + 1, float("nan"))
                t_val = val_r.get(col0 + 3, float("nan"))
                rows_out.append(
                    {
                        "market": f"Equities_{mkt_label}",
                        "source_family": "jpx_equities_xlsx",
                        "product_code": "EQ",
                        "product_name": f"Cash Equities ({mkt_label})",
                        "cycle": cycle,
                        "period_code": pcode,
                        "period_from": pfrom,
                        "period_to": pto,
                        "pub_date": pub_date,
                        "pub_time_jst": "15:30",
                        "investor_code": igrp,
                        "investor_group": igrp,
                        "sub_detail": sub,
                        "unit_vol": "1000_shares",
                        "unit_val": "1000_jpy",
                        "sales_vol": s_vol,
                        "sales_vol_pct": float("nan"),
                        "sales_balance_vol": max(0.0, s_vol - p_vol) if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan"),
                        "sales_val": s_val,
                        "sales_val_pct": float("nan"),
                        "sales_balance_val": max(0.0, s_val - p_val) if not np.isnan(s_val) and not np.isnan(p_val) else float("nan"),
                        "purchase_vol": p_vol,
                        "purchase_vol_pct": float("nan"),
                        "purchase_balance_vol": max(0.0, p_vol - s_vol) if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan"),
                        "purchase_val": p_val,
                        "purchase_val_pct": float("nan"),
                        "purchase_balance_val": max(0.0, p_val - s_val) if not np.isnan(s_val) and not np.isnan(p_val) else float("nan"),
                        "total_vol": t_vol,
                        "total_vol_pct": float("nan"),
                        "total_val": t_val,
                        "total_val_pct": float("nan"),
                        "net_purchase_vol": p_vol - s_vol if not np.isnan(s_vol) and not np.isnan(p_vol) else float("nan"),
                        "net_purchase_val": p_val - s_val if not np.isnan(s_val) and not np.isnan(p_val) else float("nan"),
                        "source_file": xp.name,
                    }
                )
    return rows_out


def build_investor_flows(cal: pd.DataFrame) -> None:
    cash_bdays = sorted(cal.loc[cal["is_cash_trading_day"] == True, "date"].astype(str).tolist())
    drv_rows = _parse_derivatives_tousi_dv(cash_bdays)
    eq_rows = _parse_equities_flows(cash_bdays)
    df = pd.DataFrame(drv_rows + eq_rows)
    vol_mult = df["unit_vol"].map(VOL_MULT_MAP).astype(float)
    val_mult = df["unit_val"].map(VAL_MULT_MAP).astype(float)
    df["sales_vol_units"] = df["sales_vol"] * vol_mult
    df["purchase_vol_units"] = df["purchase_vol"] * vol_mult
    df["net_purchase_vol_units"] = df["net_purchase_vol"] * vol_mult
    df["total_vol_units"] = df["total_vol"] * vol_mult
    df["sales_val_jpy"] = df["sales_val"] * val_mult
    df["purchase_val_jpy"] = df["purchase_val"] * val_mult
    df["net_purchase_val_jpy"] = df["net_purchase_val"] * val_mult
    df["total_val_jpy"] = df["total_val"] * val_mult
    df = df.sort_values(["period_to", "market", "product_code", "cycle", "investor_group"]).reset_index(drop=True)
    df.to_parquet(DATA_DIR / "investor_flows.parquet", index=False)
    log_pre_blind("investor_flows.parquet", df, "period_to")


def build_optional_jquants_and_nikkei() -> None:
    jq_dir = RAW_DIR / "jquants"
    if jq_dir.exists() and list(jq_dir.rglob("*.json")):
        opt_recs: list[dict] = []
        for sub in ("options_225", "options_all", "options_daily"):
            sdir = jq_dir / sub
            if sdir.exists():
                for jp in sorted(sdir.rglob("*.json")):
                    payload = json.loads(jp.read_text(encoding="utf-8"))
                    opt_recs.extend(payload.get("data", []))
        if opt_recs:
            odf = pd.DataFrame(opt_recs)
            odf.to_parquet(DATA_DIR / "n225_options_eod.parquet", index=False)
            dcol = "Date" if "Date" in odf.columns else "date"
            if dcol in odf.columns:
                log_pre_blind("n225_options_eod.parquet", odf, dcol)
        fut_recs: list[dict] = []
        for sub in ("futures", "futures_daily"):
            sdir = jq_dir / sub
            if sdir.exists():
                for jp in sorted(sdir.rglob("*.json")):
                    payload = json.loads(jp.read_text(encoding="utf-8"))
                    fut_recs.extend(payload.get("data", []))
        if fut_recs:
            fdf = pd.DataFrame(fut_recs)
            fdf.to_parquet(DATA_DIR / "n225_futures_ose_daily.parquet", index=False)
            dcol = "Date" if "Date" in fdf.columns else "date"
            if dcol in fdf.columns:
                log_pre_blind("n225_futures_ose_daily.parquet", fdf, dcol)

    nm_dir = RAW_DIR / "nikkei_manual"
    vi_csv = nm_dir / "nikkei_stock_average_volatility_index_daily_en.csv"
    if vi_csv.exists():
        vi = pd.read_csv(vi_csv, encoding="utf-8-sig")
        vi.to_parquet(DATA_DIR / "nikkei_vi_daily.parquet", index=False)
        dcol = vi.columns[0]
        log_pre_blind("nikkei_vi_daily.parquet", vi, dcol)


def main() -> None:
    cal = pd.read_csv(DATA_DIR / "jpx_calendar.csv")
    sq = pd.read_csv(DATA_DIR / "n225_sq.csv")
    idx_daily = build_index_daily(cal, sq)
    build_index_intraday()
    build_futures_and_continuous(idx_daily)
    build_usdjpy_daily()
    build_investor_flows(cal)
    build_optional_jquants_and_nikkei()


if __name__ == "__main__":
    main()
