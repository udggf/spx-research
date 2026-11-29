"""Task 3(b): Build batch3\\spy_dividends.csv from official SSGA spdr-etf-historical-distributions.xlsx."""
from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

BATCH3_DIR = Path(r"D:\0dte\market_data\hf_gemini\batch3")
RAW_DIR = BATCH3_DIR / "raw"
OUT_CSV = BATCH3_DIR / "spy_dividends.csv"
SSGA_URL = "https://www.ssga.com/library-content/products/fund-data/etfs/us/spdr-etf-historical-distributions.xlsx"
HEADERS = {"User-Agent": "research-client/1.0"}


def read_dividend_sheet(xlsx_path: Path) -> list[list[str]]:
    ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_path, "r") as z:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root_ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root_ss.findall("main:si", ns):
                shared_strings.append("".join(t.text or "" for t in si.findall(".//main:t", ns)))
        s_root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        rows_data: list[list[str]] = []
        for row in s_root.findall(".//main:sheetData/main:row", ns):
            r_vals: list[str] = []
            for c in row.findall("main:c", ns):
                t_attr = c.attrib.get("t", "")
                v_el = c.find("main:v", ns)
                is_el = c.find("main:is", ns)
                val = ""
                if t_attr == "s" and v_el is not None and v_el.text is not None:
                    idx = int(v_el.text)
                    val = shared_strings[idx] if 0 <= idx < len(shared_strings) else v_el.text
                elif t_attr == "inlineStr" and is_el is not None:
                    val = "".join(t.text or "" for t in is_el.findall(".//main:t", ns))
                elif v_el is not None and v_el.text is not None:
                    val = v_el.text
                r_vals.append(val.strip())
            if any(r_vals):
                rows_data.append(r_vals)
        return rows_data


def main() -> None:
    BATCH3_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    tmp_xlsx = RAW_DIR / "spdr-etf-historical-distributions.xlsx"
    req = urllib.request.Request(SSGA_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp_xlsx, "wb") as f:
        f.write(resp.read())

    try:
        rows = read_dividend_sheet(tmp_xlsx)
    finally:
        if tmp_xlsx.exists():
            tmp_xlsx.unlink()

    header = rows[0]
    print("Header:", header)
    spy_rows: list[dict] = []
    for r in rows[1:]:
        if len(r) < 7:
            continue
        if r[1] == "SPY":
            ex_dt = pd.to_datetime(r[3]).strftime("%Y-%m-%d")
            if "2018-01-01" <= ex_dt <= "2026-01-14":
                amt = float(r[6])
                spy_rows.append({
                    "ex_date": ex_dt,
                    "amount": f"{amt:.6f}",
                    "source_url": SSGA_URL,
                })

    df = pd.DataFrame(spy_rows).sort_values("ex_date").reset_index(drop=True)
    df.to_csv(OUT_CSV, index=False)
    print(f"Saved {OUT_CSV}: {len(df)} rows | first={df['ex_date'].iloc[0]} | last={df['ex_date'].iloc[-1]}")
    df["year"] = df["ex_date"].str.slice(0, 4)
    print("Counts per year:\n", df["year"].value_counts().sort_index().to_dict())
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
