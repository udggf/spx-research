#!/usr/bin/env python3
"""Reads the saved public page "List of S&P 500 companies" (path given as argument; downloaded data, treated as untrusted text) and writes the table of
changes (effective date, added ticker / name, removed ticker / name, reason) as CSV. Standard library parser, rowspan / colspan handled.
train2:  cd ~/mm/ag_work && ~/mm/venv/bin/python -I spchg_parse_v1.py cid/spchg/sp500_wiki.html cid/spchg/changes_raw.csv"""
import sys, csv, re
from html.parser import HTMLParser


class Tables(HTMLParser):
    def __init__(self):
        super().__init__(); self.tables = []; self.t = None; self.row = None; self.cell = None; self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table": self.t = []; self.pending = {}
        elif tag == "tr" and self.t is not None: self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = dict(text=[], rs=int(re.sub(r"\D", "", a.get("rowspan", "1")) or 1), cs=int(re.sub(r"\D", "", a.get("colspan", "1")) or 1))
        elif tag in ("sup", "style", "script") and self.cell is not None: self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("sup", "style", "script") and self.skip: self.skip -= 1
        elif tag in ("td", "th") and self.cell is not None: self.row.append(self.cell); self.cell = None
        elif tag == "tr" and self.row is not None and self.t is not None:
            out = []; cells = list(self.row); col = 0
            while cells or col in self.pending:
                if col in self.pending:                                                                # a cell carried down from a rowspan above
                    txt, left = self.pending[col]; out.append(txt)
                    if left > 1: self.pending[col] = (txt, left - 1)
                    else: del self.pending[col]
                    col += 1; continue
                c = cells.pop(0); txt = " ".join("".join(c["text"]).split())
                for _ in range(c["cs"]):
                    out.append(txt)
                    if c["rs"] > 1: self.pending[col] = (txt, c["rs"] - 1)
                    col += 1
            self.t.append(out); self.row = None
        elif tag == "table" and self.t is not None: self.tables.append(self.t); self.t = None

    def handle_data(self, data):
        if self.cell is not None and not self.skip: self.cell["text"].append(data)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]; p = Tables(); p.feed(open(src, encoding="utf8").read())
    ch = [t for t in p.tables if t and any("Added" in " ".join(r) for r in t[:2]) and any("Removed" in " ".join(r) for r in t[:2])]
    assert len(ch) == 1, f"expected one changes table, found {len(ch)}"
    rows = [r for r in ch[0] if len(r) >= 6 and re.search(r"\d{4}", r[0])]
    with open(dst, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow(["date", "add_tk", "add_name", "rem_tk", "rem_name", "reason"]); w.writerows([r[:6] for r in rows])
    print("tables", len(p.tables), "change rows", len(rows)); print(rows[0]); print(rows[-1])
