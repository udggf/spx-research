"""Read-only takeover checks: scorer fails closed on bad inputs; recorder database state."""
import json, math, sqlite3, sys, inspect
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

WT = r"C:\Users\ZheZheng Xin\.gemini\antigravity\worktrees\0dte-workbench\read_github_repository"
sys.path.insert(0, WT)
from core.decision import ensemble as E

print("ensemble.py public names:", [n for n in dir(E) if not n.startswith("_")][:30])
model = json.load(open(WT + r"\agent\ensemble_spy.json"))
feats = model.get("features") or model.get("feature_names")
print("features:", feats)
fn = getattr(E, "score_vector", None)
print("score_vector signature:", inspect.signature(fn) if fn else None)
if fn:
    params = list(inspect.signature(fn).parameters)
    def call(vec):
        try:
            if params[0] in ("model", "m", "bundle"):
                return fn(model, vec)
            return fn(vec, model)
        except Exception as exc:  # noqa: BLE001
            return f"raises {type(exc).__name__}: {exc}"
    base = [0.0] * len(feats)
    print("zero vector ->", call(base))
    for bad in (float("nan"), float("inf"), None):
        for i in (0, len(feats) - 1):
            v = list(base); v[i] = bad
            print(f"  feature {i} = {bad!r} ->", call(v))

db = sqlite3.connect(r"file:D:\0dte\market_data\vps_options_10pct.db?mode=ro", uri=True)
cur = db.cursor()
tabs = [r[0] for r in cur.execute("select name from sqlite_master where type='table'")]
print("\nrecorder tables:", tabs)
for t in tabs:
    cols = [r[1] for r in cur.execute(f"pragma table_info({t})")]
    n = cur.execute(f"select count(*) from {t}").fetchone()[0]
    print(f" {t}: {n} rows; cols {cols}")
t = [x for x in tabs if "option" in x][0]
cols = [r[1] for r in cur.execute(f"pragma table_info({t})")]
tscol = "received_ts_utc" if "received_ts_utc" in cols else "ts_utc"
ET = ZoneInfo("America/New_York")
for row in cur.execute(f"select {tscol}, count(*), count(distinct symbol) from {t} group by 1 order by 1"):
    ts = row[0]
    try:
        when = datetime.fromtimestamp(int(ts), timezone.utc).astimezone(ET).strftime("%Y-%m-%d %H:%M:%S ET")
    except Exception:  # noqa: BLE001
        when = str(ts)
    print("  snapshot", when, "rows", row[1], "symbols", row[2])
if "feed_ts_utc" in cols:
    print("  feed_ts sample:", cur.execute(f"select symbol, feed_ts_utc, {tscol}, is_delayed from {t} limit 3").fetchall())
print("  symbols:", cur.execute(f"select symbol, count(*) from {t} group by 1").fetchall())
