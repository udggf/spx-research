"""Build the SMALL NotebookLM pack: one digest of about 35,000 words (the big pack is about one million), plus one optional file with
every result section of the cycle log in full. Text only: no market data, no raw owner records.
  SPY_SPX_DIGEST            guide (newest HANDOVER_NOTEBOOKLM_*.md) + every heading of the cycle log (each carries its verdict) + the
                            inventory of tests before 26 Nov + the roadmap + the independent review + Antigravity's ideas + literature notes
  SPY_SPX_RESULTS_IN_FULL   every RESULT section of the cycle log, in order (optional second source)
Written as .txt and .pdf into NOTEBOOKLM_SMALL (git-ignored). Usage (laptop, light):  python build_notebooklm_small_v1.py"""
import glob, os, re, sys

AN = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(AN, "NOTEBOOKLM_SMALL"); os.makedirs(OUT, exist_ok=True)
sys.argv = sys.argv[:1]; sys.path.insert(0, AN)
import make_pdf_pack_v1 as pdf                                                   # noqa: E402

rd = lambda f: open(os.path.join(AN, f), encoding="utf-8", errors="replace").read().strip()   # noqa: E731
log = rd("CYCLE_LOG_0dte_v1.md"); secs = [s for s in re.split(r"(?m)^(?=## )", log) if s.startswith("## ")]
heads = [s.split("\n", 1)[0][3:].strip() for s in secs]; guide = sorted(glob.glob(os.path.join(AN, "HANDOVER_NOTEBOOKLM_*.md")))[-1]
ag = rd("AG_REPORT_2026-12-02_forward-books-audit_v1.md"); ag = ag[ag.index("# 2. Verdict on Claude's Three Candidates"):]
parts = [("PART 1. GUIDE: READ THIS FIRST", open(guide, encoding="utf-8").read().strip()),
         ("PART 2. EVERY ENTRY OF THE CYCLE LOG, IN ORDER, BY ITS HEADING (each heading states the test and its verdict; %d entries)" % len(heads), "\n".join("%d. %s" % (i + 1, h) for i, h in enumerate(heads))),
         ("PART 3. INVENTORY OF EVERY TEST BEFORE 26 NOVEMBER 2026 (one row per test, with its result)", rd("ZDTE_INVENTORY_2026-11-26.md")),
         ("PART 4. ROADMAP (what counts as one family of tests, and the process rules)", rd("ROADMAP_0dte_v1.md")),
         ("PART 5. INDEPENDENT REVIEW OF 1 DECEMBER 2026 (an outside reviewer's reading of the whole record)", rd("REVIEW_INDEPENDENT_2026-12-01_v1.md")),
         ("PART 6. ANTIGRAVITY'S VERDICT ON THREE CANDIDATES AND ITS OWN THREE IDEAS (2 December 2026)", ag),
         ("PART 7. LITERATURE NOTES (published results on same-day and next-day options, 26 November 2026)", rd("ZDTE_LITERATURE_2026-11-26.md"))]
digest = "\n\n".join("=" * 100 + "\n" + t + "\n" + "=" * 100 + "\n\n" + b for t, b in parts)
full = "EVERY RESULT SECTION OF THE CYCLE LOG, IN ORDER (%d sections). The digest lists all entries by heading; this file gives the result entries in full.\n\n" % sum(bool(re.search("RESULT|result", h)) for h in heads) + "\n\n".join(s.strip() for s, h in zip(secs, heads) if re.search("RESULT|result", h))
for name, text in (("SPY_SPX_DIGEST", digest), ("SPY_SPX_RESULTS_IN_FULL", full)):
    t = os.path.join(OUT, name + ".txt"); open(t, "w", encoding="utf-8", newline="\n").write(text + "\n"); n = pdf.make(t, os.path.join(OUT, name + ".pdf"))
    print(name, "| words", len(text.split()), "| pages", n, "| PDF MB", round(os.path.getsize(os.path.join(OUT, name + ".pdf")) / 1e6, 2))
for t, b in parts: print("   ", t[:60], "|", len(b.split()), "words")
