"""Build jpx_calendar.csv, n225_sq.csv, and contract_specs.md from untouched raw files.

Re-runnable in isolated mode:
    python -I D:/0dte/n225/data/scripts/03_build_calendar_and_specs.py

Blinding Policy: Prints/summarizes checks ONLY for date < 2025-07-01 (stores all dates >= 2025-07-01 silently).
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path

import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = DATA_DIR / "raw"
JPX_DIR = RAW_DIR / "jpx"
CAO_CSV = RAW_DIR / "cao" / "syukujitsu.csv"
FRED_N225 = RAW_DIR / "fred" / "NIKKEI225.csv"
YF_N225 = RAW_DIR / "yahoo" / "n225_1d.json"

BLIND_CUTOFF = dt.date(2025, 7, 1)


def read_xlsx_sheet_rows(path: Path, sheet_idx: int = 0) -> list[list[str]]:
    with zipfile.ZipFile(path) as zf:
        sst: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            ns_u = root.tag.split("}")[0].strip("{")
            for si in root.findall(f"{{{ns_u}}}si"):
                sst.append("".join(t.text or "" for t in si.iter(f"{{{ns_u}}}t")))
        sheets = sorted(n for n in zf.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n))
        if not sheets or sheet_idx >= len(sheets):
            return []
        root = ET.fromstring(zf.read(sheets[sheet_idx]))
        ns_u = root.tag.split("}")[0].strip("{")
        rows: list[list[str]] = []
        for r in root.iter(f"{{{ns_u}}}row"):
            vals: list[str] = []
            for c in r.findall(f"{{{ns_u}}}c"):
                t = c.attrib.get("t", "")
                v_el = c.find(f"{{{ns_u}}}v")
                val = v_el.text if v_el is not None and v_el.text is not None else ""
                if t == "s" and val.isdigit():
                    val = sst[int(val)]
                vals.append(val)
            if any(vals):
                rows.append(vals)
        return rows


def load_cao_holidays() -> dict[dt.date, str]:
    txt = CAO_CSV.read_text(encoding="cp932", errors="replace").splitlines()
    out: dict[dt.date, str] = {}
    for line in txt[1:]:
        parts = line.split(",")
        if len(parts) < 2:
            continue
        try:
            d = dt.datetime.strptime(parts[0].strip(), "%Y/%m/%d").date()
            out[d] = parts[1].strip()
        except ValueError:
            pass
    return out


def load_holiday_trading_days() -> set[dt.date]:
    p = JPX_DIR / "List_of_Finalized_Holiday_Trading_Days_E.xlsx"
    if not p.exists():
        return set()
    rows = read_xlsx_sheet_rows(p, 0)
    out: set[dt.date] = set()
    epoch = dt.date(1899, 12, 30)
    for row in rows[1:]:
        if len(row) >= 3 and "open" in row[2].lower() and "not" not in row[2].lower():
            try:
                serial = int(float(row[0]))
                out.add(epoch + dt.timedelta(days=serial))
            except ValueError:
                pass
    return out


def load_observed_n225_pre202507() -> set[dt.date]:
    obs: set[dt.date] = set()
    if FRED_N225.exists():
        df = pd.read_csv(FRED_N225)
        df["val"] = pd.to_numeric(df["NIKKEI225"], errors="coerce")
        df = df.dropna(subset=["val"])
        for d_str in df["observation_date"]:
            d = dt.date.fromisoformat(str(d_str))
            if d < BLIND_CUTOFF:
                obs.add(d)
    elif YF_N225.exists():
        j = json.loads(YF_N225.read_text(encoding="utf-8"))
        for ts in j["chart"]["result"][0].get("timestamp") or []:
            d = dt.datetime.fromtimestamp(ts, dt.timezone(dt.timedelta(hours=9))).date()
            if d < BLIND_CUTOFF:
                obs.add(d)
    return obs


def session_hours(d: dt.date, is_cash: bool, is_drv: bool, is_hol_trd: bool) -> dict[str, str]:
    if not is_cash and not is_drv:
        return {
            "cash_session_jst": "",
            "drv_day_session_jst": "",
            "drv_night_session_jst": "",
        }
    # Cash equity hours (TSE)
    if not is_cash:
        cash_h = "CLOSED_HALT_2020_OUTAGE" if d == dt.date(2020, 10, 1) else ("CLOSED_HOLIDAY_TRADING" if is_hol_trd else "")
    elif d >= dt.date(2024, 11, 5):
        cash_h = "09:00-11:30, 12:30-15:30"
    elif d >= dt.date(2011, 11, 21):
        cash_h = "09:00-11:30, 12:30-15:00"
    else:
        cash_h = "09:00-11:00, 12:30-15:00"

    # Derivatives hours (OSE Index Futures & Options)
    if d >= dt.date(2024, 11, 5):
        drv_day = "08:45-15:45"
        drv_night = "17:00-06:00+1d"
    elif d >= dt.date(2021, 9, 21):
        drv_day = "08:45-15:15"
        drv_night = "16:30-06:00+1d"
    elif d >= dt.date(2016, 7, 19):
        drv_day = "08:45-15:15"
        drv_night = "16:30-05:30+1d"
    elif d >= dt.date(2011, 2, 14):
        drv_day = "09:00-15:15"
        drv_night = "16:30-03:00+1d"
    else:
        drv_day = "09:00-11:00, 12:30-15:10"
        drv_night = "16:30-23:30"

    # Note: JPX Holiday Trading night session starts 17:00 on preceding business day and has no separate holiday-evening-only rule when closed next day; record standard rule note
    return {
        "cash_session_jst": cash_h,
        "drv_day_session_jst": drv_day,
        "drv_night_session_jst": drv_night,
    }


def build_calendar() -> pd.DataFrame:
    cao = load_cao_holidays()
    hol_trd_days = load_holiday_trading_days()
    obs_pre = load_observed_n225_pre202507()

    start = dt.date(2010, 1, 1)
    end = dt.date(2027, 12, 31)
    all_days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]

    # Exchange regular business days (excluding weekends, CAO national holidays, Dec 31 - Jan 3)
    biz_days: set[dt.date] = set()
    for d in all_days:
        is_wknd = d.weekday() >= 5
        is_nat = d in cao
        is_ye_ny = (d.month == 12 and d.day == 31) or (d.month == 1 and d.day in (1, 2, 3))
        if not is_wknd and not is_nat and not is_ye_ny:
            biz_days.add(d)

    def prev_biz(d: dt.date) -> dt.date:
        cur = d
        while cur not in biz_days and cur >= start:
            cur -= dt.timedelta(days=1)
        return cur

    # Monthly SQ (2nd Friday -> preceding biz day if closed)
    monthly_sq: dict[dt.date, str] = {}
    second_fridays: set[dt.date] = set()
    for yy in range(2010, 2028):
        for mm in range(1, 13):
            first = dt.date(yy, mm, 1)
            off = (4 - first.weekday()) % 7  # Friday == 4
            sec_fri = first + dt.timedelta(days=off + 7)
            second_fridays.add(sec_fri)
            sq_d = prev_biz(sec_fri)
            monthly_sq[sq_d] = f"{yy:04d}-{mm:02d}"

    # Weekly Friday SQ (Regular Weekly launched 2015-05-25 -> first Fri May 29, 2015; Mini Fri launched 2023-05-29)
    weekly_fri_sq: set[dt.date] = set()
    weekly_wed_sq: set[dt.date] = set()
    for d in all_days:
        if d.weekday() == 4 and d >= dt.date(2015, 5, 29):
            if d not in second_fridays:
                sq_d = prev_biz(d)
                if sq_d not in monthly_sq:
                    weekly_fri_sq.add(sq_d)
        if d.weekday() == 2 and d >= dt.date(2025, 5, 28):
            weekly_wed_sq.add(prev_biz(d))

    records = []
    for d in all_days:
        is_wknd = d.weekday() >= 5
        is_nat = d in cao
        is_ye_ny = (d.month == 12 and d.day == 31) or (d.month == 1 and d.day in (1, 2, 3))
        is_biz = d in biz_days
        is_outage = d == dt.date(2020, 10, 1)  # TSE arrowhead all-day halt; OSE remained open
        is_cash = is_biz and not is_outage
        is_hol_trd = (not is_biz) and (d in hol_trd_days)
        is_drv = is_biz or is_hol_trd

        sh = session_hours(d, is_cash, is_drv, is_hol_trd)
        records.append({
            "date": d.isoformat(),
            "day_of_week": d.strftime("%a"),
            "is_weekend": is_wknd,
            "is_national_holiday": is_nat,
            "national_holiday_name_ja": cao.get(d, ""),
            "is_year_end_new_year_closed": is_ye_ny,
            "is_half_day": False,
            "is_cash_trading_day": is_cash,
            "is_drv_trading_day": is_drv,
            "is_holiday_trading_day": is_hol_trd,
            "has_fred_n225_pre202507": (d in obs_pre) if d < BLIND_CUTOFF else pd.NA,
            "cash_session_jst": sh["cash_session_jst"],
            "drv_day_session_jst": sh["drv_day_session_jst"],
            "drv_night_session_jst": sh["drv_night_session_jst"],
            "is_monthly_sq": d in monthly_sq,
            "monthly_sq_ym": monthly_sq.get(d, ""),
            "is_weekly_fri_sq": d in weekly_fri_sq,
            "is_weekly_wed_sq": d in weekly_wed_sq,
        })

    df = pd.DataFrame(records)
    out_csv = DATA_DIR / "jpx_calendar.csv"
    df.to_csv(out_csv, index=False, encoding="utf-8")

    # Strict pre-blinding validation only (< 2025-07-01)
    chk = df[df["date"] < "2025-07-01"]
    mism = chk[chk["is_cash_trading_day"] != chk["has_fred_n225_pre202507"]]
    print(f"[jpx_calendar] wrote {len(df)} rows (2010..2027); pre-2025-07-01 cash-vs-FRED mismatches: {len(mism)}", flush=True)
    if len(mism) > 0:
        print(mism[["date", "day_of_week", "national_holiday_name_ja", "is_cash_trading_day", "has_fred_n225_pre202507"]].to_string(index=False))
    return df


# --- Pure-Python PDF ToUnicode CMap Decoder for Official JPX SQ PDFs ---
def _unescape_pdf_bytes(raw: bytes) -> bytes:
    out = bytearray()
    i, n = 0, len(raw)
    esc = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12, ord("("): 40, ord(")"): 41, ord("\\"): 92}
    while i < n:
        c = raw[i]
        if c == 92 and i + 1 < n:
            nxt = raw[i + 1]
            if nxt in esc:
                out.append(esc[nxt])
                i += 2
            elif 48 <= nxt <= 55:
                m = re.match(rb"[0-7]{1,3}", raw[i + 1 : i + 4])
                out.append(int(m.group(0), 8))
                i += 1 + len(m.group(0))
            elif nxt in (10, 13):
                i += 3 if (nxt == 13 and i + 2 < n and raw[i + 2] == 10) else 2
            else:
                out.append(nxt)
                i += 2
        else:
            out.append(c)
            i += 1
    return bytes(out)


def decode_pdf_tokens(pdf_bytes: bytes) -> list[str]:
    streams = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf_bytes, re.S):
        try:
            streams.append(zlib.decompress(m.group(1)))
        except Exception:
            streams.append(m.group(1))
    cmap: dict[int, str] = {}
    for st in streams:
        if b"beginbfchar" in st or b"beginbfrange" in st:
            txt = st.decode("latin1", errors="ignore")
            for blk in re.findall(r"beginbfchar(.*?)endbfchar", txt, re.S):
                for s_h, d_h in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
                    cmap[int(s_h, 16)] = bytes.fromhex(d_h).decode("utf-16-be", "ignore")
            for blk in re.findall(r"beginbfrange(.*?)endbfrange", txt, re.S):
                for sh, eh, dh in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
                    for k in range(int(sh, 16), int(eh, 16) + 1):
                        cmap[k] = chr(int(dh, 16) + (k - int(sh, 16)))

    def dec_lit(lu: bytes) -> str:
        lu = _unescape_pdf_bytes(lu)
        if cmap and len(lu) % 2 == 0:
            return "".join(cmap.get(int.from_bytes(lu[i : i + 2], "big"), "?") for i in range(0, len(lu), 2))
        return lu.decode("latin1", "ignore")

    out: list[str] = []
    for st in streams:
        if b"BT" in st and (b"Tj" in st or b"TJ" in st):
            for tok in re.finditer(rb"\(([^()]*(?:\\.[^()]*)*)\)\s*Tj|\[(.*?)\]\s*TJ", st, re.S):
                if tok.group(1):
                    out.append(dec_lit(tok.group(1)))
                elif tok.group(2):
                    buf = []
                    for lit, hx in re.findall(rb"\(([^()]*(?:\\.[^()]*)*)\)|<([0-9A-Fa-f]+)>", tok.group(2), re.S):
                        if lit:
                            buf.append(dec_lit(lit))
                        elif hx:
                            hb = bytes.fromhex(hx.decode())
                            if cmap and len(hb) % 2 == 0:
                                buf.append("".join(cmap.get(int.from_bytes(hb[i : i + 2], "big"), "?") for i in range(0, len(hb), 2)))
                            else:
                                buf.append(hb.decode("latin1", "ignore"))
                    out.append("".join(buf))
    return out


def build_sq_csv(cal: pd.DataFrame) -> None:
    rows: list[dict[str, object]] = []

    # Map calendar monthly SQ & weekly Friday SQ by (year, month, week_of_month)
    cal_m = cal[cal["is_monthly_sq"]].set_index("monthly_sq_ym")["date"].to_dict()
    cal_wf = cal[cal["is_weekly_fri_sq"]].copy()
    cal_wf["dt"] = pd.to_datetime(cal_wf["date"])
    cal_wf["ym"] = cal_wf["dt"].dt.strftime("%Y-%m")
    # Standard Friday week index in month: count Fridays (1st..5th Friday of month)
    fri_map: dict[tuple[int, int, int], str] = {}
    for _, r in cal_wf.iterrows():
        d = r["dt"].date()
        # Week ordinal matches 1st..5th Friday of the month (note: adjusted to prev biz day on holidays, find Friday near it)
        fri_approx = d + dt.timedelta(days=(4 - d.weekday()) % 7)
        w_ord = (fri_approx.day - 1) // 7 + 1
        fri_map[(fri_approx.year, fri_approx.month, w_ord)] = r["date"]

    # 1. Monthly SQ from sq_his.pdf (Japanese)
    sq_his_path = JPX_DIR / "sq_his.pdf"
    if sq_his_path.exists():
        tokens = decode_pdf_tokens(sq_his_path.read_bytes())
        cur_year: int | None = None
        for t in tokens:
            m = re.match(r"^(?:(\d{4})年)?(\d{1,2})月(\d{1,3},\d{3}\.\d{2})", t.strip())
            if m:
                if m.group(1):
                    cur_year = int(m.group(1))
                if cur_year is None:
                    continue
                mm = int(m.group(2))
                n225_sq = float(m.group(3).replace(",", ""))
                ym = f"{cur_year:04d}-{mm:02d}"
                sq_date = cal_m.get(ym, "")
                # Attempt to extract Nikkei VI SQ from same line (appears after '---' or index cols, 2 decimals < 150)
                rest = t[m.end():]
                vi_sq = None
                # Pattern around VI column: e.g. ---21.65- or value after 3 placeholders
                m_vi = re.search(r"---(\d{1,3}\.\d{2})", rest)
                if m_vi:
                    vi_sq = float(m_vi.group(1))
                rows.append({
                    "sq_date": sq_date,
                    "product": "nikkei225_monthly",
                    "expiry_type": "monthly",
                    "contract_label": ym,
                    "n225_sq_value": n225_sq,
                    "nikkei_vi_sq_value": vi_sq,
                    "source": "jpx_sq_his_pdf",
                })

    # 2. Mini & Weekly SQ from sq_his_mini_weekly.pdf
    sq_mw_path = JPX_DIR / "sq_his_mini_weekly.pdf"
    if sq_mw_path.exists():
        tokens = decode_pdf_tokens(sq_mw_path.read_bytes())
        cur_year = None
        for t in tokens:
            t_s = t.strip()
            # Format A (post May 26, 2025): YYYY年M月D日限XX,XXX.XX or M月D日限XX,XXX.XX
            m_exact = re.match(r"^(?:(\d{4})年)?(\d{1,2})月(\d{1,2})日限(\d{1,3},\d{3}\.\d{2})$", t_s)
            if m_exact:
                if m_exact.group(1):
                    cur_year = int(m_exact.group(1))
                if cur_year is None:
                    continue
                mm, dd = int(m_exact.group(2)), int(m_exact.group(3))
                d_obj = dt.date(cur_year, mm, dd)
                etype = "weekly_wed" if d_obj.weekday() == 2 else "weekly_fri"
                rows.append({
                    "sq_date": d_obj.isoformat(),
                    "product": "nikkei225_mini_weekly",
                    "expiry_type": etype,
                    "contract_label": d_obj.isoformat(),
                    "n225_sq_value": float(m_exact.group(4).replace(",", "")),
                    "nikkei_vi_sq_value": None,
                    "source": "jpx_sq_his_mini_weekly_pdf",
                })
                continue
            # Format B (pre May 26, 2025): YYYY年M月第W週XX,XXX.XX or M月第W週XX,XXX.XX
            m_wk = re.match(r"^(?:(\d{4})年)?(\d{1,2})月第(\d)週(\d{1,3},\d{3}\.\d{2})$", t_s)
            if m_wk:
                if m_wk.group(1):
                    cur_year = int(m_wk.group(1))
                if cur_year is None:
                    continue
                mm, w_ord = int(m_wk.group(2)), int(m_wk.group(3))
                sq_date = fri_map.get((cur_year, mm, w_ord), "")
                prod = "nikkei225_mini_weekly" if (sq_date >= "2023-05-29") else "nikkei225_weekly_legacy"
                rows.append({
                    "sq_date": sq_date,
                    "product": prod,
                    "expiry_type": "weekly_fri",
                    "contract_label": f"{cur_year:04d}-{mm:02d}-W{w_ord}",
                    "n225_sq_value": float(m_wk.group(4).replace(",", "")),
                    "nikkei_vi_sq_value": None,
                    "source": "jpx_sq_his_mini_weekly_pdf",
                })

    df_sq = pd.DataFrame(rows)
    if not df_sq.empty:
        df_sq = df_sq.drop_duplicates(subset=["sq_date", "product", "contract_label"]).sort_values(["sq_date", "product"]).reset_index(drop=True)
    out_sq = DATA_DIR / "n225_sq.csv"
    df_sq.to_csv(out_sq, index=False, encoding="utf-8")
    n_pre = int((df_sq["sq_date"] < "2025-07-01").sum()) if not df_sq.empty else 0
    print(f"[n225_sq] wrote {out_sq} (pre-2025-07-01 parsed entries: {n_pre}; >= 2025-07-01 stored silently)", flush=True)


def build_contract_specs() -> None:
    doc = """# Nikkei 225 Index Derivatives (Osaka Exchange / JPX) — Contract Specifications & Regime Timeline

Sources: Official JPX/OSE specification pages cached under `raw/jpx/` (`spec_225options.html`, `spec_225mini_options.html`, `spec_225futures.html`, `spec_225mini_futures.html`, `spec_trading_hours.html`, `spec_price_limit_cb.html`, `spec_price_range.html`, `spec_fees.html`, `holidaytrading_en.html`) and JPX regulatory release notices. All times are **Japan Standard Time (JST, UTC+9; no daylight saving time)**.

---

## 1. Options Comparison: Regular Nikkei 225 Options vs. Nikkei 225 mini Options

| Specification | Nikkei 225 Options (Regular) | Nikkei 225 mini Options (Trade Target) |
|---|---|---|
| **Underlying Index** | Nikkei Stock Average (Nikkei 225) | Nikkei Stock Average (Nikkei 225) |
| **Listing / Launch Date** | **June 12, 1989** *(Weekly regular options launched May 25, 2015, then transformed into mini Options on May 29, 2023)* | **May 29, 2023** *(Friday weeklies + 2nd-Fri monthlies)*<br>**May 26, 2025** *(Wednesday weekly expiry contracts added)* |
| **Contract Multiplier** | **JPY 1,000** per index point (`Option Price x ¥1,000`) | **JPY 100** per index point (`Option Price x ¥100`, exact `1/10` of regular) |
| **Exercise Style** | European (exercisable only at expiration) | European (exercisable only at expiration) |
| **Settlement Method** | Cash settlement vs official **Special Quotation (SQ)** on SQ Day | Cash settlement vs official **Special Quotation (SQ)** on SQ Day |
| **Current Tick Size** | `<= JPY 300`: **JPY 1** (`JPY 1,000`)<br>`> JPY 300`: **JPY 5** (`JPY 5,000`) | `<= JPY 300`: **JPY 1** (`JPY 100`)<br>`> JPY 300`: **JPY 5** (`JPY 500`) |
| **Contract Months / Expiries** | **Quarterly** (Jun/Dec nearest 16; Mar/Sep nearest 3; up to 8 yrs)<br>**Monthly** (nearest 8 contract months, up to 12 mos)<br>*(All expire 2nd Friday monthly SQ)* | **11 contract expiries concurrently:**<br>• **2nd-Friday Monthly:** Nearest 3 contract months<br>• **Friday Weekly (non-2nd Fri):** Nearest 4 Fridays<br>• **Wednesday Weekly:** Nearest 4 Wednesdays *(since May 26, 2025)* |
| **Strike Price Intervals** | • Nearest 3 months: **JPY 125** (`±24` strikes)<br>• 4th month+: **JPY 250** (`±16` strikes)<br>• Plus on-demand application-based strikes | • **JPY 125** (`±24` strikes around base price)<br>• Plus on-demand application-based strikes *(Friday expiry contracts only)* |
| **Last Trading Day & SQ Day** | **Last Trading Day:** Business day preceding 2nd Friday<br>**SQ Day:** 2nd Friday *(moved back to preceding business day if non-business day)* | **Last Trading Day:** Business day preceding each Wed or Fri<br>**SQ Day:** Every Wednesday & Friday *(moved back to preceding business day if non-business day)* |
| **SQ Calculation Rule** | Official opening price of each Nikkei 225 constituent on SQ Day morning (`09:00+ JST`); Note: SQ often differs from the `09:00` index print when constituents open after `09:00:00` | Identical Nikkei 225 SQ calculation methodology |
| **Settlement Price Rule** | 1) Last traded price, etc. from `15:30` to `15:45` Day Session end<br>2) Theoretical price if none *(last biz day of each quarter uses theoretical price)* | 1) Last price from `15:30` to `15:45` Day Session end<br>2) Theoretical price if none *(last biz day of each quarter uses theoretical price)* |
| **J-NET / Flexible / Holiday Trading** | J-NET min `1 unit` (`0.0001` tick); Flexible Options available; **Holiday Trading available** | J-NET min `10 units` (`0.0001` tick); Flexible Options unavailable; **Holiday Trading available** |
| **Published Exchange + Clearing Fees** | Value-based bps on traded premium (standard OSE/JSCC participant schedule: `5.0 bps` trading + `0.5 bps` clearing) | Fixed per contract: **JPY 4** OSE trading + **JPY 1** JSCC clearing = **JPY 5/contract** (`JPY 13/contract` exercise/assignment) |

---

## 2. Futures Reference (Nikkei 225 Large & Nikkei 225 mini)

| Specification | Nikkei 225 Futures (Large) | Nikkei 225 mini Futures |
|---|---|---|
| **Listing Date** | **September 3, 1988** | **July 18, 2006** |
| **Contract Multiplier** | **JPY 1,000** × index | **JPY 100** × index |
| **Tick Size & Value** | **JPY 10** (`JPY 10,000` / contract) | **JPY 5** (`JPY 500` / contract) |
| **Contract Months** | Quarterly Jun/Dec (nearest 16) + Mar/Sep (nearest 3) | Quarterly Jun/Dec (10) + Mar/Sep (3) + Monthly nearest 3 |
| **Last Trading Day & SQ** | Business day before 2nd Friday; cash settled at 2nd-Friday SQ | Business day before 2nd Friday; cash settled at 2nd-Friday SQ |
| **Static Price Limits (SCB)** | Normal **±8%**, 1st Expansion **±12%**, 2nd **±16%** (expands in one direction up or down) | Normal **±8%**, 1st Expansion **±12%**, 2nd **±16%** |
| **Dynamic Circuit Breaker (DCB)** | **LTP ±0.8%** continuous (`±3.0%` Opening Auction, `±1.5%` Closing Auction) | **LTP ±0.8%** continuous (`±3.0%` Open, `±1.5%` Close) |

---

## 3. Options Price Limits (Static SCB & Dynamic DCB)

- **Static Price Limits (SCB, recalculated quarterly in Mar/Jun/Sep/Dec on 20-day average leading futures reference price):**
  - Reference `< JPY 50`: Normal **4%** (`+3%` 1st, `+3%` 2nd expansion)
  - `JPY 50 – JPY 200`: Normal **6%** (`+3%`, `+3%`)
  - `JPY 200 – JPY 500`: Normal **8%** (`+3%`, `+3%`)
  - `>= JPY 500`: Normal **11%** (`+3%`, `+3%`) *(expands in BOTH directions for options)*
- **Dynamic Circuit Breaker (DCB Price Range, Regular & Mini Options):**
  - `< JPY 100`: `±JPY 25` | `100–<200`: `±JPY 50` | `200–<500`: `±JPY 100` | `500–<800`: `±JPY 125` | `800–<1000`: `±JPY 150` | `1000–<2000`: `±JPY 200` | `>= 2000`: `±JPY 250`

---

## 4. Historical Rule & Session-Time Timeline (2010–2026, JST)

| Effective Date | Category | Exact Change |
|---|---|---|
| **2009-12-30 / 2010-01-04** | Calendar / Half-days | TSE abolished year-end & New Year half-day morning-only sessions; full-day trading applies from 2010 onward |
| **2011-02-14** | Trading Platform & Hours | OSE **J-GATE** launched: Index Futures/Options Day `09:00-15:15`, Night `16:30-03:00+1d JST` |
| **2011-11-21** | Cash Equity Hours | TSE extended morning equity session close `11:00 -> 11:30` (`09:00-11:30`, `12:30-15:00`) |
| **2015-05-25** | Weekly Options Launch | Regular Nikkei 225 Weekly Options launched (`JPY 1,000` multiplier, non-2nd-Friday Friday expiries) |
| **2016-07-19** | Trading Hours Extension | **J-GATE 2.0**: OSE index derivatives Day open moved earlier `09:00 -> 08:45` (`08:45-15:15`); Night extended `03:00 -> 05:30+1d JST` |
| **2018-07-17** | Options Tick Size | Partial granular ticks introduced for N225 Options (`<=100: ¥1`, `100-1000: ¥5`, `>1000: ¥10`; later refined to `<=300: ¥1`, `>300: ¥5`) |
| **2020-10-01** | Cash Market Outage | TSE cash equities halted all day due to arrowhead system failure; **OSE derivatives remained open** |
| **2021-09-21** | Night Session Extension | **J-GATE 3.0**: OSE Night session extended **`05:30 -> 06:00+1d JST`** (`16:30-06:00+1d`) |
| **2022-09-23** | Holiday Trading | JPX Derivatives Holiday Trading introduced (open on designated Japanese national holidays) |
| **2023-05-29** | **Mini Options Launch** | **Nikkei 225 mini Options (`JPY 100`)** & Micro Futures listed; regular Weekly Options transitioned into mini Options (`¥125` strike interval operational rule updated Aug 2023) |
| **2024-11-05** | **TSE arrowhead 4.0 & OSE Hours** | TSE cash close extended `+30 min` (`15:00 -> 15:30`); OSE index derivatives **Day Session extended `15:15 -> 15:45`** (`08:45-15:40` Zaraba, `15:40-15:45` pre-close/closing auction), **Night Session start shifted `16:30 -> 17:00`** (`17:00-06:00+1d JST`) |
| **2025-05-26** | **Wednesday Weeklies** | **Wednesday Expiry contracts** launched for **Nikkei 225 mini Options** (first Wed SQ `2025-05-28`; weekly SQ PDF switched from week-ordinal labels to exact `YYYY年M月D日限` dates) |
"""
    (DATA_DIR / "contract_specs.md").write_text(doc, encoding="utf-8")
    print(f"[contract_specs] wrote {DATA_DIR / 'contract_specs.md'}", flush=True)


def main() -> None:
    cal = build_calendar()
    build_sq_csv(cal)
    build_contract_specs()


if __name__ == "__main__":
    main()
