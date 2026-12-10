"""Report of the newrule_paper dry-run book (VPS):  ../venv/bin/python newrule_paper_report.py ~/crypto_lab/data/newrule_paper
Per rule: trades, win rate, average real fill price, mean result per $1 (fill at the walked real asks + fee), and real ask minus the fitted price."""
import glob, json, math, sys
from pathlib import Path

d = Path(sys.argv[1]).expanduser()
O = {}
for line in open(d / "outcomes.jsonl") if (d / "outcomes.jsonl").exists() else []:
    r = json.loads(line); O[(r["coin"], r["t0"])] = r["up"]
R = [json.loads(l) for f in sorted(glob.glob(str(d / "decisions_*.jsonl"))) for l in open(f) if l.strip()]
dec = [r for r in R if "side" in r and "skip" not in r]
print(f"windows {len(R)}, decided {len(dec)}, skipped {len(R) - len(dec)}, settled {sum(1 for r in dec if (r['coin'], r['t0']) in O)}")
gap = [r["best_ask"] - r["fitted_price"] for r in dec if r.get("best_ask")]
if gap: print(f"real best ask minus fitted price, all decided windows: mean {sum(gap) / len(gap):+.4f} (n {len(gap)})")
for rule in ("take_m05", "take_m03", "take_ask_m05"):
    T = [r for r in dec if r.get(rule) and r.get("fill_shares", 0) > 0 and (r["coin"], r["t0"]) in O]
    if not T: print(rule, "no settled trades yet"); continue
    res = []
    for r in T:
        win = (O[(r["coin"], r["t0"])] == 1) == (r["side"] == "Up"); cost = r["fill_usd"] + r["fill_fee"]
        res.append(((r["fill_shares"] if win else 0) - cost) / cost)
    n = len(res); mu = sum(res) / n; sd = math.sqrt(sum((x - mu) ** 2 for x in res) / (n - 1)) if n > 1 else float("nan")
    px = sum(r["fill_usd"] / r["fill_shares"] for r in T) / n; fit = sum(r["fitted_price"] for r in T) / n
    print(f"{rule}: {n} trades, won {sum(1 for x in res if x > 0) / n:.1%}, avg fill {px:.3f} (fitted {fit:.3f}), mean {mu:+.2%} a trade"
          + (f", t {mu / sd * math.sqrt(n):.2f}" if n > 2 and sd > 0 else "")
          + f", BTC {sum(1 for r in T if r['coin'] == 'BTC')}, ETH {sum(1 for r in T if r['coin'] == 'ETH')}")
