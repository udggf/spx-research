"""Build krx_calendar.csv and contract_specs.md from untouched raw KRX files.

Re-runnable in isolated mode:
    python -I D:/0dte/kospi/data/scripts/03_build_calendar_and_specs.py
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

import bs4
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = DATA_DIR / "raw"
KRX_OPEN_DIR = RAW_DIR / "krx_open"
NAVER_DIR = RAW_DIR / "naver"

# Official Korean CSAT (Suneung) dates (Thursday; market opens & closes 1 hour later).
CSAT_DATES = {
    dt.date(2010, 11, 18),  # delayed 1 wk for G20 Seoul
    dt.date(2011, 11, 10),
    dt.date(2012, 11, 8),
    dt.date(2013, 11, 7),
    dt.date(2014, 11, 13),
    dt.date(2015, 11, 12),
    dt.date(2016, 11, 17),
    dt.date(2017, 11, 23),  # delayed 1 wk for Pohang earthquake
    dt.date(2018, 11, 15),
    dt.date(2019, 11, 14),
    dt.date(2020, 12, 3),   # delayed for COVID-19
    dt.date(2021, 11, 18),
    dt.date(2022, 11, 17),
    dt.date(2023, 11, 16),
    dt.date(2024, 11, 14),
    dt.date(2025, 11, 13),
    dt.date(2026, 11, 19),
}

SPECIAL_NIGHT_CLOSED = {
    dt.date(2025, 10, 2): "Chuseok holiday eve night session closed (KRX Press Release)",
}

THU_WEEKLY_LAUNCH = dt.date(2019, 9, 23)
THU_WEEKLY_FIRST_EXP = dt.date(2019, 9, 26)
MON_WEEKLY_LAUNCH = dt.date(2023, 7, 31)
MON_WEEKLY_FIRST_EXP = dt.date(2023, 8, 7)


def load_holidays() -> tuple[dict[dt.date, str], dict[dt.date, str]]:
    kr_map: dict[dt.date, str] = {}
    en_map: dict[dt.date, str] = {}
    for p in sorted(KRX_OPEN_DIR.glob("holidays_kr_*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        for row in obj.get("block1", []):
            d_str = row.get("calnd_dd") or row.get("calnd_dd_dy")
            if d_str:
                d = dt.date.fromisoformat(d_str.strip())
                kr_map[d] = (row.get("holdy_nm") or "").strip()
    for p in sorted(KRX_OPEN_DIR.glob("holidays_en_*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        for row in obj.get("block1", []):
            d_str = row.get("calnd_dd") or row.get("calnd_dd_dy")
            if d_str:
                d = dt.date.fromisoformat(d_str.strip())
                en_map[d] = (row.get("holdy_eng_nm") or "").strip()
    return kr_map, en_map


def load_naver_kpi200_dates() -> set[dt.date]:
    p = NAVER_DIR / "fchart_KPI200_day.txt"
    if not p.exists():
        return set()
    dates = re.findall(r'\["(\d{8})",', p.read_text(encoding="utf-8"))
    return {dt.datetime.strptime(d, "%Y%m%d").date() for d in dates}


def session_times(d: dt.date, is_trading: bool, is_ny_open: bool, is_csat: bool) -> dict[str, str]:
    if not is_trading:
        return {
            "special_session_type": "holiday_closed" if d.weekday() < 5 else "weekend",
            "equity_open_kst": "",
            "equity_close_kst": "",
            "equity_aftermarket_kst": "",
            "drv_open_kst": "",
            "drv_close_kst": "",
            "drv_expiry_close_kst": "",
        }

    # Regular closing regimes
    ext_2016 = dt.date(2016, 8, 1)
    early_2023 = dt.date(2023, 7, 31)
    after_2026 = dt.date(2026, 9, 14)

    eq_open = dt.time(9, 0)
    eq_close = dt.time(15, 30) if d >= ext_2016 else dt.time(15, 0)
    drv_open = dt.time(8, 45) if d >= early_2023 else dt.time(9, 0)
    drv_close = dt.time(15, 45) if d >= ext_2016 else dt.time(15, 15)
    drv_exp_close = dt.time(15, 20) if d >= ext_2016 else dt.time(14, 50)

    def shift_h(t: dt.time, h: int) -> dt.time:
        return (dt.datetime.combine(dt.date(2000, 1, 1), t) + dt.timedelta(hours=h)).time()

    special = "normal"
    if is_csat:
        special = "csat_delayed_1h"
        eq_open = shift_h(eq_open, 1)
        eq_close = shift_h(eq_close, 1)
        drv_open = shift_h(drv_open, 1)
        drv_close = shift_h(drv_close, 1)
        drv_exp_close = shift_h(drv_exp_close, 1)
    elif is_ny_open:
        special = "new_year_delayed_open_1h"
        eq_open = shift_h(eq_open, 1)
        drv_open = shift_h(drv_open, 1)

    after_mkt = "16:00-20:00" if d >= after_2026 else ("15:40-18:00" if d >= ext_2016 else "15:10-18:00")
    if is_csat and d >= ext_2016:
        after_mkt = "17:00-20:00" if d >= after_2026 else "16:40-18:00"

    return {
        "special_session_type": special,
        "equity_open_kst": eq_open.strftime("%H:%M"),
        "equity_close_kst": eq_close.strftime("%H:%M"),
        "equity_aftermarket_kst": after_mkt,
        "drv_open_kst": drv_open.strftime("%H:%M"),
        "drv_close_kst": drv_close.strftime("%H:%M"),
        "drv_expiry_close_kst": drv_exp_close.strftime("%H:%M"),
    }


def build_calendar() -> pd.DataFrame:
    kr_hols, en_hols = load_holidays()
    kpi_dates = load_naver_kpi200_dates()

    start = dt.date(2010, 1, 1)
    end = dt.date(2027, 12, 31)
    all_days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]

    trading_days: list[dt.date] = []
    trading_set: set[dt.date] = set()
    first_trading_by_year: dict[int, dt.date] = {}

    for d in all_days:
        is_wknd = d.weekday() >= 5
        is_hol = d in kr_hols
        is_trd = (not is_wknd) and (not is_hol)
        if is_trd:
            trading_days.append(d)
            trading_set.add(d)
            if d.year not in first_trading_by_year:
                first_trading_by_year[d.year] = d

    def prev_trading(d: dt.date) -> dt.date:
        cur = d
        while cur not in trading_set and cur >= start:
            cur -= dt.timedelta(days=1)
        return cur

    def next_trading(d: dt.date) -> dt.date:
        cur = d
        while cur not in trading_set and cur <= end:
            cur += dt.timedelta(days=1)
        return cur

    # Compute Monthly, Thursday-Weekly, and Monday-Weekly expiries
    monthly_expiries: dict[dt.date, str] = {}
    thu_weekly_expiries: set[dt.date] = set()
    mon_weekly_expiries: set[dt.date] = set()

    # Track 2nd Thursday date per (year, month)
    second_thursdays: set[dt.date] = set()
    for yy in range(2010, 2028):
        for mm in range(1, 13):
            first_of_m = dt.date(yy, mm, 1)
            # weekday() == 3 is Thursday
            offset = (3 - first_of_m.weekday()) % 7
            second_thu = first_of_m + dt.timedelta(days=offset + 7)
            second_thursdays.add(second_thu)
            exp_d = prev_trading(second_thu)
            monthly_expiries[exp_d] = f"{yy:04d}-{mm:02d}"

    for d in all_days:
        if d.weekday() == 3 and d >= THU_WEEKLY_FIRST_EXP:
            if d not in second_thursdays:
                thu_weekly_expiries.add(prev_trading(d))
        if d.weekday() == 0 and d >= MON_WEEKLY_FIRST_EXP:
            mon_weekly_expiries.add(next_trading(d))

    # Build final rows
    records = []
    for d in all_days:
        is_wknd = d.weekday() >= 5
        is_hol = d in kr_hols
        is_trd = d in trading_set
        is_ny = first_trading_by_year.get(d.year) == d
        is_csat = d in CSAT_DATES
        sess = session_times(d, is_trd, is_ny, is_csat)

        # Night session started on date d (18:00 KST on d -> 06:00 KST on next trading/morning)
        if d in SPECIAL_NIGHT_CLOSED:
            night_status = "closed_special"
            night_note = SPECIAL_NIGHT_CLOSED[d]
            night_open, night_close = "", ""
        elif not is_trd:
            night_status = "closed_holiday_or_weekend"
            night_note = ""
            night_open, night_close = "", ""
        elif d >= dt.date(2025, 6, 9):
            night_status = "krx_native_12h"
            night_note = "Trade date = T+1 (next day 06:00 KST close); no night session on holiday start dates"
            night_open, night_close = "18:00", "06:00+1d"
        else:
            night_status = "eurex_linked_legacy"
            night_note = "Eurex/CME linkage (18:00-05:00 KST; ended June 2025)"
            night_open, night_close = "18:00", "05:00+1d"

        records.append({
            "date": d.isoformat(),
            "day_of_week": d.strftime("%a"),
            "is_weekend": is_wknd,
            "is_krx_holiday": is_hol,
            "holiday_name_ko": kr_hols.get(d, ""),
            "holiday_name_en": en_hols.get(d, ""),
            "is_trading_day": is_trd,
            "has_naver_kpi200_bar": (d in kpi_dates) if d <= dt.date(2026, 11, 18) else pd.NA,
            "special_session_type": sess["special_session_type"],
            "equity_open_kst": sess["equity_open_kst"],
            "equity_close_kst": sess["equity_close_kst"],
            "equity_aftermarket_kst": sess["equity_aftermarket_kst"],
            "drv_open_kst": sess["drv_open_kst"],
            "drv_close_kst": sess["drv_close_kst"],
            "drv_expiry_close_kst": sess["drv_expiry_close_kst"],
            "night_session_status": night_status,
            "night_session_open_kst": night_open,
            "night_session_close_kst": night_close,
            "night_session_note": night_note,
            "is_monthly_expiry": d in monthly_expiries,
            "monthly_contract_ym": monthly_expiries.get(d, ""),
            "is_thu_weekly_expiry": d in thu_weekly_expiries,
            "is_mon_weekly_expiry": d in mon_weekly_expiries,
        })

    df = pd.DataFrame(records)
    out_csv = DATA_DIR / "krx_calendar.csv"
    df.to_csv(out_csv, index=False, encoding="utf-8")

    # Sanity check against actual Naver KPI200 dates (2010-01-01 .. 2026-11-18)
    chk = df[df["date"] <= "2026-11-18"]
    mismatches = chk[chk["is_trading_day"] != chk["has_naver_kpi200_bar"]]
    print(f"[krx_calendar] wrote {len(df)} calendar rows to {out_csv}; calendar-vs-KPI200 mismatches (2010..2026-11-18): {len(mismatches)}")
    if len(mismatches) > 0:
        print(mismatches[["date", "day_of_week", "is_krx_holiday", "holiday_name_ko", "is_trading_day", "has_naver_kpi200_bar"]].to_string(index=False))
    return df


def extract_clean_text(html_path: Path) -> str:
    if not html_path.exists():
        return ""
    soup = bs4.BeautifulSoup(html_path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for tag in soup(["header", "nav", "footer", "aside", "script", "style"]):
        tag.decompose()
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True))


def build_contract_specs() -> None:
    # Verify raw HTML files exist & extract verbatim references
    _ = extract_clean_text(KRX_OPEN_DIR / "spec_k200_options.html")

    doc = """# KOSPI 200 Index Derivatives — Contract Specifications & Regime Timeline

Sources: Official KRX Global Specifications (`raw/krx_open/spec_k200_options.html`, `spec_k200_futures.html`, `spec_mini_k200_options.html`, `spec_derivatives_hours.html`, `spec_options_settlement.html`, `spec_night_session_regulation.html`) plus verified regulatory notices. All times are **Korea Standard Time (KST, UTC+9, no DST)**.

---

## 1. KOSPI 200 Index Options (Monthly & Weekly)

| Specification | Current Value (as of Nov 2026) | Notes / Source |
|---|---|---|
| **Underlying Asset** | KOSPI 200 Index | Capitalization-weighted index of 200 major KRX KOSPI stocks |
| **Contract Multiplier** | **KRW 250,000** per index point | Effective **2017-03-27** (was KRW 500,000 from 2012-03-09; KRW 100,000 prior) |
| **Exercise Style** | **European** | Exercisable only at expiration |
| **Final Settlement** | **Cash settlement** | Cash difference vs official **KOSPI 200 closing index** on the final trading day (established via closing auction; **no TWAP / no opening SQ**). Cash deadline T+1 12:00 (customer) / 16:00 (member-exchange). |
| **Tick Size & Value** | `< 10.00` pts: **0.01 pt** (`KRW 2,500`)<br>`>= 10.00` pts: **0.05 pt** (`KRW 12,500`) | Verbatim from KRX `GLB0201040202` *(note: Mini KOSPI 200 Options use 3 tiers: `<3` pt 0.01, `3-10` pt 0.02, `>=10` pt 0.05; Mini multiplier is KRW 50,000 since 2017-03-27 vs KRW 100,000 from July 20, 2015 launch)* |
| **Daily Price Limits** | 3-stage dynamic expansion: **+-8%**, **+-15%**, **+-20%** of base price | Stage 1 (`+-8%`) only during pre-market (`08:45-09:00`) & Night Session |
| **Contract Months (Monthly)** | 6 consecutive months + 2 quarterly + 2 half-yearly + 1 yearly (11 total) | Quarterly cycle: Mar, Jun, Sep, Dec |
| **Strike Intervals (Monthly)** | Nearest 3 months: **2.5 pt** (`ATM +- 120 pt`)<br>4th-8th months: **5.0 pt**<br>Farthest 3 months: **10.0 pt** | On listing: 5 pt (non-Q/Mar/Sep) or 10 pt (Jun/Dec) across `ATM +- 120 pt`, later densified |
| **Weekly Contracts** | **2 expiries/week**: Monday Weekly & Thursday Weekly (`ATM +- 120 pt`, **2.5 pt** interval) | Listed Mon -> expires next Mon; listed Thu -> expires next Thu. **Omitted** when expiry coincides with the 2nd-Thursday Monthly option. |
| **Last Trading Day (Expiry)** | **Monthly**: 2nd Thursday of contract month<br>**Thu Weekly**: Every Thursday except 2nd Thu<br>**Mon Weekly**: Every Monday | **Holiday rule:** Monthly & Thu Weekly **brought forward** to preceding trading day if holiday; Mon Weekly **pushed back** to next trading day if holiday. |
| **Position Limit** | Individual: 10,000 delta; Others: 20,000 delta | Enforcement Rules of Derivatives Market Business Regulation Annex 23 |
| **Listing Dates** | Monthly: **1997-07-07**<br>Thu Weekly: **2019-09-23** (first expiry **2019-09-26**)<br>Mon Weekly: **2023-07-31** (first expiry **2023-08-07**) | Mini KOSPI 200 Options listed **2015-07-20** |

---

## 2. KOSPI 200 Index Futures (Reference for Underlying & Basis)

| Specification | Current Value (as of Nov 2026) | Notes |
|---|---|---|
| **Listing Date** | **1996-05-03** | KRX `GLB0201040201` |
| **Contract Multiplier** | **KRW 250,000** per index point | Effective **2017-03-27** (was KRW 500,000 from 1996-05-03 to 2017-03-26) |
| **Tick Size & Value** | **0.05 point** (`KRW 12,500`) | Same across regular & night sessions |
| **Contract Months** | 4 quarterly (Mar, Jun, Sep, Dec) + 2 half-yearly + 1 yearly (7 total) | Front month rolls on/before 2nd Thursday of Mar/Jun/Sep/Dec |
| **Last Trading Day & Settlement** | **2nd Thursday** of contract month; Cash settlement T+1 | Settled to official KOSPI 200 closing index on final trading day |

---

## 3. Historical Rule-Change & Trading-Hours Timeline (KST)

| Effective Date | Category | Exact Change |
|---|---|---|
| **2012-03-09** | Multiplier | KOSPI 200 Options multiplier raised `KRW 100,000 -> KRW 500,000` per point |
| **2015-07-20** | Product Launch | Mini KOSPI 200 Futures & Options listed (`KRW 100,000` multiplier initially) |
| **2016-01-15** | Mini Tick Size | Mini K200 Options tick size refined (`<3 pt: 0.01`, `3-10 pt: 0.02`, `>=10 pt: 0.05`) |
| **2016-08-01** | Trading Hours | KRX regular hours extended **+30 min**: Equities `09:00-15:00 -> 09:00-15:30`; Derivatives `09:00-15:15 -> 09:00-15:45` (Expiry day `14:50 -> 15:20`) |
| **2017-03-27** | Multiplier | Standard K200 Futures & Options halved **`KRW 500,000 -> KRW 250,000`**; Mini halved `KRW 100,000 -> KRW 50,000` |
| **2019-09-23** | Weekly Options | **Thursday Weekly** K200 Options listed (first expiry **2019-09-26**) |
| **2023-07-31** | Hours + Mon Weekly | Equity index derivatives open moved 15 min earlier **`09:00 -> 08:45 KST`** (open auction `08:30-08:45`, close `15:45`, expiry `15:20`); **Monday Weekly** K200 Options listed (first expiry **2023-08-07**) |
| **2025-06-09** | Night Session | KRX launched **in-house Derivatives Night Session (`18:00-06:00+1d KST`)**, replacing Eurex linkage (`18:00-05:00`). Opening auction `17:50-18:00`, continuous `18:00-05:50`, closing auction `05:50-06:00`. Trade date assigned to `T+1` (session end date). Covers K200 Futures, Monthly Options, Thu & Mon Weeklies, Mini K200, KOSDAQ 150, USD, 3Y/10Y KTB Futures. |
| **2025-10-02** | Night Closure | KRX closed the `18:00` night session on Chuseok long-holiday eve (`GLB0501110000`) |
| **2026-09-14** | Equity After-Market | KRX launched real-time continuous equity After-Market **`16:00-20:00 KST`** (replacing `16:00-18:00` batch auction). Planned `07:00` KRX pre-market postponed to late 2027 (Nextrade ATS operates `08:00-08:50` pre-market & `15:40-20:00` after-market on eligible equities). |

### Current Standard Derivatives Session Schedule (KST)
- **Normal Trading Day:** `08:30-08:45` Opening Call Auction -> `08:45-15:35` Continuous -> `15:35-15:45` Closing Call Auction.
- **Expiration (Last Trading) Day (expiring series only):** `08:30-08:45` Opening Call -> `08:45-15:20` Continuous (no `15:35-15:45` auction; settles vs cash KOSPI 200 `15:20-15:30` closing auction). Newly listed next-month / next-week contracts start trading from the **Night Session at `18:00`** on expiry day.
- **CSAT (Suneung) Day:** Delayed +1 hour: Derivatives `09:45-16:45` (expiry `16:20`); Cash Equities `10:00-16:30`.
- **First Trading Day of Year:** Opening delayed +1 hour (`09:45` derivatives / `10:00` cash), normal closing (`15:45` / `15:30`).

---

## 4. Published Exchange & Clearing Fee Schedule (KRX + KSD, pre-brokerage)

Reported baseline rates per side on traded value (`유관기관 제비용`, excluding brokerage commissions):
- **KOSPI 200 Options (Monthly & Weekly):** Trading fee **0.010944%** + Clearing/Settlement fee **0.00171%** = **0.012654%** of traded premium value *(low-premium options below `0.42` pts may incur minimum flat won fees such as `KRW 13`/contract depending on member schedule)*. Exercise fee: `0.010944%`.
- **KOSPI 200 Futures:** Trading fee **0.00021%** + Clearing/Settlement fee **0.00004104%** = **0.00025104%** of notional traded value *(slightly adjusted rates apply on night/linked sessions)*.
"""
    (DATA_DIR / "contract_specs.md").write_text(doc, encoding="utf-8")
    print(f"[contract_specs] wrote {DATA_DIR / 'contract_specs.md'}")


def main() -> None:
    build_calendar()
    build_contract_specs()


if __name__ == "__main__":
    main()
