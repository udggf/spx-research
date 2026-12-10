"""PREREG_2026-12-08_crypto-5m-and-1h-first-read_v1.md: R5 (5-minute recorder's paper ledger) and R1h (real-ask rule on the hourly recorder's p_hat).
VPS ~/crypto_lab/data, read-only."""
import collections, csv, glob, json, math, statistics as st

P = list(csv.DictReader(open("hs5m_paper/paper_updown.csv")))
print(collections.Counter(r["status"] for r in P))
D = [r for r in P if r["pnl"] not in ("", None) and float(r["usd"] or 0) > 0]


def rd(rows, lab):
    if len(rows) < 2: print(lab, "too few:", len(rows)); return
    ret = [float(r["pnl"]) / float(r["usd"]) for r in rows]; m = st.mean(ret); s = st.stdev(ret)
    won = sum(float(r["pnl"]) > 0 for r in rows) / len(rows); ask = st.mean(float(r["ask"]) for r in rows)
    print(f"{lab}: trades {len(rows)}, won {won:.0%}, mean ask {ask:.3f}, {m:+.1%} a trade, total per $1 {sum(ret):+.1f}, t {m / s * math.sqrt(len(ret)):.2f}")


rd(D, "R5 all"); rd([r for r in D if int(r["t0"]) < 1796342400], "R5 before 4 Dec"); rd([r for r in D if int(r["t0"]) >= 1796342400], "R5 from 4 Dec")
for w0, w1, nm in ((0, 1795305600, "to 23 Nov"), (1795305600, 1795910400, "23 - 30 Nov"), (1795910400, 2e9, "from 30 Nov")):
    rd([r for r in D if w0 <= int(r["t0"]) < w1], f"  week {nm}")

O = {(o["t0"], o["coin"]): o["outcome_up"] for o in map(json.loads, open("hourly_book/outcomes.jsonl"))}
H = [json.loads(l) for f in sorted(glob.glob("hourly_book/hourly_*.jsonl")) for l in open(f)]
ex = next(r for r in H if r.get("books")); print("hourly book sides:", list(ex["books"].keys()))
T = []; n_ok = 0
for r in H:
    b = r.get("books") or {}; o = O.get((r["t0"], r["coin"]))
    if not b or o is None or r.get("p_hat") is None: continue
    n_ok += 1; up = r["p_hat"] >= 0.5; side = "Up" if up else "Down"; ps = r["p_hat"] if up else 1 - r["p_hat"]
    dsnap = b.get("D") or {}; bk = dsnap.get("up" if up else "dn") or dsnap.get("up" if up else "down") or {}
    a = bk.get("asks") or []
    if not a: continue
    ask = a[0][0]; fee = 0.01 * ask * (1 - ask)
    if ps >= ask + fee + 0.03 and ask <= 0.60:
        won = (o == 1) == up; T.append((r["coin"], won / (ask + fee) - 1, ask, won))
print("hourly rows with book and outcome:", n_ok)
if len(T) > 1:
    ret = [x[1] for x in T]; m = st.mean(ret); s = st.stdev(ret)
    print(f"R1h: trades {len(T)}, won {sum(x[3] for x in T) / len(T):.0%}, mean ask {st.mean(x[2] for x in T):.3f}, {m:+.1%} a trade, total {sum(ret):+.1f}, t {m / s * math.sqrt(len(ret)):.2f}")
    for c in ("BTC", "ETH"):
        rr = [x[1] for x in T if x[0] == c]; print(f"  {c}: {len(rr)} trades" + (f", {st.mean(rr):+.1%} a trade" if rr else ""))
else:
    print("R1h trades:", len(T))
