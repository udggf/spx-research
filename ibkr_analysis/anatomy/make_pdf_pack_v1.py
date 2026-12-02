"""Turn the NotebookLM pack's text files into plain PDFs, with no extra software: a small PDF writer (Courier 8 pt, A4, wrapped at 108 characters).
Characters the standard PDF fonts cannot show are replaced by plain equivalents (for example the arrow becomes "->").
Usage (laptop, light):  python make_pdf_pack_v1.py            reads NOTEBOOKLM_PACK_BIG/*.txt, writes NOTEBOOKLM_PACK_PDF/*.pdf"""
import glob, os, sys, textwrap, zlib

AN = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(AN, sys.argv[1] if len(sys.argv) > 1 else "NOTEBOOKLM_PACK_BIG"); OUT = os.path.join(AN, "NOTEBOOKLM_PACK_PDF")
W, HGT, M, FS, LEAD, COLS = 595, 842, 36, 8, 10, 108; ROWS = (HGT - 2 * M) // LEAD
SUB = {"→": "->", "←": "<-", "≥": ">=", "≤": "<=", "≈": "~", "−": "-", "≠": "!=", "√": "sqrt", "σ": "sigma", "μ": "mu", "Δ": "Delta", "✓": "[ok]",
       "✗": "[x]", "│": "|", "─": "-", "█": "#", " ": " ", "‑": "-", "↔": "<->", "⇒": "=>", "↑": "^", "↓": "v", "≡": "==", "∞": "inf", "α": "alpha", "β": "beta",
       "λ": "lambda", "ρ": "rho", "τ": "tau", "θ": "theta", "∑": "sum", "∈": " in ", "﻿": "", "\t": "    "}


def enc(s):
    out = []
    for ch in s:
        ch = SUB.get(ch, ch)
        try:
            out.append(ch.encode("cp1252"))
        except UnicodeEncodeError:
            out.append(b"?")
    return b"".join(out).replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def lines_of(text):
    for raw in text.split("\n"):
        raw = raw.rstrip()
        if len(raw) <= COLS: yield raw; continue
        yield from textwrap.wrap(raw, COLS, replace_whitespace=False, drop_whitespace=False, break_long_words=True, break_on_hyphens=False) or [""]


def make(txt, pdf):
    L = list(lines_of(open(txt, encoding="utf-8", errors="replace").read())); pages = [L[i:i + ROWS] for i in range(0, len(L), ROWS)] or [[""]]
    objs = [None, None, b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>"]      # 1 catalog, 2 pages, 3 font
    kids = []
    for pg in pages:
        body = b"BT /F1 %d Tf %d TL %d %d Td\n" % (FS, LEAD, M, HGT - M - FS) + b"".join(b"(" + enc(x) + b") Tj T*\n" for x in pg) + b"ET"
        z = zlib.compress(body, 6); objs.append(b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(z) + z + b"\nendstream"); cid = len(objs)
        objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>" % (W, HGT, cid)); kids.append(len(objs))
    objs[0] = b"<< /Type /Catalog /Pages 2 0 R >>"; objs[1] = b"<< /Type /Pages /Count %d /Kids [%s] >>" % (len(kids), b" ".join(b"%d 0 R" % k for k in kids))
    with open(pdf, "wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"); offs = []
        for i, o in enumerate(objs, 1):
            offs.append(f.tell()); f.write(b"%d 0 obj\n" % i + o + b"\nendobj\n")
        x = f.tell(); f.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % a for a in offs))
        f.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x))
    return len(pages)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for t in sorted(glob.glob(os.path.join(SRC, "*.txt"))):
        p = os.path.join(OUT, os.path.basename(t)[:-4] + ".pdf"); n = make(t, p); print(os.path.basename(p), "| pages", n, "| MB", round(os.path.getsize(p) / 1e6, 1), flush=True)
