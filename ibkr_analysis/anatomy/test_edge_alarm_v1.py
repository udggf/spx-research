"""Offline test of the edge-loss alarm in newrule_live_exec.py (8 Dec 2026). Temp ledger only; no network, no order, no key.
  python test_edge_alarm_v1.py   (with the new live_exec copied beside it as live_exec_test.py)"""
import asyncio, csv, math, sys, tempfile
from pathlib import Path
import live_exec_test as LE

ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)


# 1. the CUSUM itself
rows = [dict(mode="live", t0=str(1000 + i), coin="BTC", pnl="-3") for i in range(12)]
check("12 losses in a row reach the alarm (12 x 0.1744 = 2.09)", LE.edge_cusum(rows) >= 2.0)
check("11 losses stay under it", LE.edge_cusum(rows[:11]) < 2.0)
mixed = [dict(mode="live", t0=str(1000 + i), coin="BTC", pnl=("3" if i % 5 < 3 else "-3")) for i in range(100)]   # 60% won
check("60% won over 100 results stays low", LE.edge_cusum(mixed) < 1.0)
check("rows before after_t0 are ignored", LE.edge_cusum(rows, after_t0=1011) < 0.2)
check("unsettled and paper rows are ignored", LE.edge_cusum(rows + [dict(mode="live", t0="2000", coin="X", pnl=""), dict(mode="dry-run", t0="2001", coin="Y", pnl="-3")]) == LE.edge_cusum(rows))

# 2. the order path: an executor on a temp ledger, built without its live constructor (no client, nothing sent)
d = Path(tempfile.mkdtemp())
with open(d / "intents.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=LE.COLS); w.writeheader()
    for r in rows: w.writerow({**{k: "" for k in LE.COLS}, **r, "status": "FILLED"})
ex = object.__new__(LE.SignerExecutor); ex.ledger = LE.Ledger(d); ex.read_book = None; ex.client = None; ex.sent = set(); ex.strategy = "newrule"
ex._lock_dir = d / "locks"; ex._lock_dir.mkdir()
it = LE.Intent(t0=5000, coin="ETH", side="UP", token="t", stake=3.0, limit=0.5, best_ask_decision=0.49)
row = asyncio.run(ex.submit(it))
check("order BLOCKED by the alarm", row.get("status") == "BLOCKED" and "edge-loss alarm" in row.get("reason", ""))
check("HALT written", (d / "HALT").exists() and "edge-loss alarm" in (d / "HALT").read_text())
check("EDGE_ALARM_FROM holds the last settled window", (d / "EDGE_ALARM_FROM").read_text().strip() == "1011")
row2 = asyncio.run(ex.submit(LE.Intent(t0=5900, coin="ETH", side="UP", token="t", stake=3.0, limit=0.5, best_ask_decision=0.49)))
check("while HALT stays, orders stay blocked", row2.get("status") == "BLOCKED" and "HALT" in row2.get("reason", ""))
(d / "HALT").unlink()
try:
    row3 = asyncio.run(ex.submit(LE.Intent(t0=6800, coin="ETH", side="UP", token="t", stake=3.0, limit=0.5, best_ask_decision=0.49)))
    passed = not (row3.get("status") == "BLOCKED" and "edge-loss" in row3.get("reason", ""))
except Exception as e:  # the path went on to the vault (client None): the alarm did not block, which is what this checks
    passed = True; print(f"   (went past the alarm to the send step: {type(e).__name__})")
check("after the owner removes HALT the alarm restarts and does not block at once", passed)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
