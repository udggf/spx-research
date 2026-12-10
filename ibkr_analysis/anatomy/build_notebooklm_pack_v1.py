"""Build the NotebookLM pack: every design, pre-registration, decision, review and result TEXT of the SPY / SPX research, no market data and no raw
owner records. NotebookLM takes at most 50 sources and no JSON, so documents are merged by kind into a few markdown files (each document keeps a
header with its file name and date). Re-run any time: it rebuilds the folder and the zip from what is on disk.
Left out by NAME, never opened: anything with LOCAL_ONLY, owner_ / OWNER_ raw files, owner profile and strengths reports, trading_strategy*,
STRATEGY_V3*, paper_bots, answer / playback databases, csv / parquet / pkl / zip / images, book texts.
Usage (laptop, light):  python build_notebooklm_pack_v1.py"""
import ast, glob, json, os, re, shutil, time, zipfile

ROOT = r"D:\0dte"; AN = os.path.join(ROOT, "ibkr_analysis", "anatomy"); OUT = os.path.join(AN, "NOTEBOOKLM_PACK"); MAXB = 1_300_000
BAD = re.compile(r"LOCAL_ONLY|^owner_|^OWNER_|owner-strengths|owner_profile|trading_strategy|STRATEGY_V3|real_trades|ibkr_positions|answers|playback_db|replay_desk_code", re.I)
used = set(); manifest = []; flagged = []


def ok(path):
    return not BAD.search(os.path.basename(path)) and "paper_bots" not in path and "LOCAL_ONLY" not in path


def read(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except Exception as e:
        return f"[could not read: {type(e).__name__}]"


def merge(name, title, files, render=None):
    files = [f for f in files if ok(f) and os.path.abspath(f) not in used and os.path.isfile(f)]
    if not files: return
    parts = [[]]; size = 0
    for f in files:
        used.add(os.path.abspath(f)); body = (render or read)(f)
        if body is None: continue
        if re.search(r"owner|desk|replay|playback", os.path.basename(f), re.I): flagged.append(f"{name}: {os.path.relpath(f, ROOT)}")
        blk = f"\n\n---\n\n## FILE: {os.path.relpath(f, ROOT)}  (last changed {time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(f)))})\n\n{body.strip()}\n"
        if size + len(blk) > MAXB and parts[-1]: parts.append([]); size = 0
        parts[-1].append(blk); size += len(blk)
    for i, p in enumerate(parts):
        fn = f"{name}{'' if len(parts) == 1 else f'_part{i + 1}'}.md"
        open(os.path.join(OUT, fn), "w", encoding="utf-8", newline="\n").write(f"# {title}{'' if len(parts) == 1 else f' (part {i + 1} of {len(parts)})'}\n\n{len(p)} documents merged, each under its own FILE heading.\n" + "".join(p))
        manifest.append((fn, len(p), sum(len(x) for x in p)))


def g(pattern, base=AN):
    return sorted(glob.glob(os.path.join(base, pattern)))


def docstring(f):
    try:
        d = ast.get_docstring(ast.parse(read(f)))
    except Exception:
        d = None
    return ("```\n" + d + "\n```") if d else None


def js(f):
    if os.path.getsize(f) > 150_000: return None
    try:
        return "```json\n" + json.dumps(json.load(open(f, encoding="utf-8")), indent=1)[:120_000] + "\n```"
    except Exception:
        return None


if os.path.isdir(OUT): shutil.rmtree(OUT, ignore_errors=True); time.sleep(1)      # Windows can hold the folder for a moment (or while a shell sits in it)
os.makedirs(OUT, exist_ok=True)
for old in glob.glob(os.path.join(OUT, "*")): os.remove(old)
used.update(os.path.abspath(f) for f in glob.glob(os.path.join(AN, "HANDOVER_NOTEBOOKLM_*.md")))      # the guide goes in once, as its own file
log = os.path.join(AN, "CYCLE_LOG_0dte_v1.md"); merge("01_CYCLE_LOG", "Cycle log: every cycle's design, result and decision, in order", [log])
heads = [f"{i + 1}. {ln[3:].strip()}" for i, ln in enumerate(x for x in read(log).split("\n") if x.startswith("## "))]
open(os.path.join(OUT, "02_CYCLE_LOG_INDEX.md"), "w", encoding="utf-8", newline="\n").write("# Index of the cycle log: every section heading, in order\n\n" + "\n".join(heads) + "\n"); manifest.append(("02_CYCLE_LOG_INDEX.md", len(heads), 0))
merge("03_PREREG", "Pre-registrations (designs written before results), by date", g("PREREG_2*.md") + g("DRAFT_PREREG*.md"))
merge("04_PREREG_STAGES", "Pre-registrations of the staged SPY learner work", g("PREREG_STAGE*.md"))
merge("05_LAYERS_0-9", "Trade-anatomy layers 0-9: definitions, reports and results", g("layer*.md") + g("layer*.txt") + g("LAYER*.md"))
merge("06_AUDITS_REVIEWS", "Audits and independent reviews", g("AUDIT*.md") + g("REVIEW*.md") + g("CLAUDE_CHECK*.md") + g("AG_REPORT*.md"))
merge("07_PLANS_STRATEGY_INVENTORIES", "Plans, strategy definitions, inventories and literature notes", g("PLAN*.md") + g("SPEC*.md") + g("STRATEGY_2026-11-25*.md") + g("ZDTE*.md") + g("SETUPS_EXTRACT*") + g("REPORT*.md") + g("DIAG*.md") + g("MORNING*.md") + g("NOTES*.md") + g("VISUAL*.md"))
merge("08_BRIEFS_PROMPTS_HANDOVERS", "Briefs, prompts and handovers between sessions", g("PROMPT*.md") + g("BRIEF*.md") + g("ag_HANDOVER*.md"))
merge("09_ANTIGRAVITY_LINE", "Antigravity's line: its designs, results and notes", g("ag_*.md") + g("ag_*.txt"))
merge("10_OTHER_NOTES_AND_SUMMARIES", "Other notes, summaries and counts in the anatomy folder", g("*.md") + g("*.txt"))
merge("11_RUN_OUTPUTS", "Printed outputs of the test scripts", g("*.out"))
merge("12_RESULT_FILES", "Result files of the cycles (summary statistics, no market data)", g("cycle*results*.json") + g("*_results_v*.json") + g("*results*.json"), js)
merge("13_SCRIPT_RULES", "The rule text at the top of every test script (what each test does)", g("*.py"), docstring)
for name, title, base, pats in (
        ("14_TWO_TIER", "Earlier two-tier research: designs and notes", os.path.join(ROOT, "two_tier"), ("*.md", "research/*.md", "research/*.txt", "research_notes/*.md", "ml/*.md", "ml/*.txt", "audit_antigravity/*.md")),
        ("15_SPY_BACKTESTS", "Earlier SPY backtest notes", os.path.join(ROOT, "ibkr_analysis", "spy_bt"), ("*.md", "*.txt")),
        ("16_TRAIN2_OPTION_LAB", "Option lab on the server: designs, notes and outputs", os.path.join(ROOT, "train2", "opt_lab"), ("*.md", "*.txt", "*/*.md", "*/*.txt")),
        ("17_TRAIN2_MM", "Server research folder: designs, notes and outputs", os.path.join(ROOT, "train2", "mm"), ("*.md", "*.txt", "*/*.md", "*/*.txt")),
        ("18_FORWARD_PAPER", "Forward-paper records: their pre-registrations", os.path.join(ROOT, "train2"), ("fwd*/*.md", "fwd*/*.txt", "spy_fwd/*.md", "spy_fwd/*.txt")),
        ("19_OTHER_SMALL", "Other small folders (A100 search, stage 2 bundle, minute matrix, guardrails)", ROOT, ("train2/a100_v1/*.md", "train2/a100_v1/*.txt", "train2/stage2_bundle/*.md", "train2/stage2_bundle/*.txt", "ibkr_analysis/minute_matrix/*.md", "ibkr_analysis/minute_matrix/*.txt", "ibkr_analysis/guardrails/*.md"))):
    merge(name, title, [f for p in pats for f in g(p, base)])
readme = ["# Start here: what this pack is", "",
          "This pack holds the written record of a search for a short-dated SPY / SPX option strategy: every design written before its result (pre-registration), every result, every review and every decision. It holds no market data and no raw trade records.", "",
          "## How to read it", "- `01_CYCLE_LOG` is the spine: each cycle's design, result and decision in time order. `02_CYCLE_LOG_INDEX` lists its section headings.", "- Every other file is a bundle of documents of one kind; each document sits under a `## FILE:` heading with its original name and date.", "- Terms: a cycle = one test with its rule written first; pre-registration = the design and pass / fail rule committed before the result; scoreboard = trades a year x (mean / swing) squared.", "",
          "## Files", "| File | Documents | Size (KB) |", "|---|---|---|"] + [f"| {a} | {b} | {c // 1024} |" for a, b, c in manifest] + ["",
          "## Left out on purpose", "- Market data, quote files, model files, images, zips.", "- Raw records of the owner's own trades and desk answers, his own strategy and process notes, his profile report, the paper-bot code.", "- Unrelated folders (other markets and projects) and book texts.", "",
          "## Contains personal results, in summary form", "- The cycle log and some pre-registrations report TOTALS of the owner's own trading (for example cycle 28 and the copy / imitation line). Remove `01_CYCLE_LOG` sections on those cycles before uploading if that should stay private.", "- Documents included whose NAME mentions the owner, the desks or the replays (tests of his rule or calls; summary figures only). Delete any of them from its bundle if it should stay private:"] + [f"  - {x}" for x in flagged] + ["",
          "## Questions worth asking the notebook", "1. Which tests failed for the same underlying reason, and what does that reason rule out that was never tested?", "2. Which results were read on the same data they were found on, and never checked on a later or earlier period?", "3. Which effects were strong before about 2021 and weak after? Is there a common cause?", "4. Which two findings, taken together, suggest a test that was not run?", "5. Which assumptions (costs, entry time, exit time, what counts as a pass) changed between early and late cycles, and would any early verdict flip under the later rules?", "6. What does the record say the surviving lead depends on, and what would break it?", "7. Which kinds of input or instrument were never tried at all?", ""]
open(os.path.join(OUT, "00_START_HERE.md"), "w", encoding="utf-8", newline="\n").write("\n".join(readme))
ho = sorted(glob.glob(os.path.join(AN, "HANDOVER_NOTEBOOKLM_*.md")))            # the hand-written guide for the notebook: the newest version goes in first
if ho: shutil.copyfile(ho[-1], os.path.join(OUT, "00_HANDOVER_READ_FIRST.md"))
zp = OUT + ".zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(OUT)): z.write(os.path.join(OUT, f), f)
print("files", len(os.listdir(OUT)), "| documents merged", sum(b for _, b, _ in manifest[:1] + manifest[2:]), "| pack MB", round(sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) / 1e6, 1), "| zip MB", round(os.path.getsize(zp) / 1e6, 1))
for a, b, c in manifest: print(f"  {a:44s} {b:4d} docs {c // 1024:6d} KB")
