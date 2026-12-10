"""Descriptive look at the live 15m pilot's settled trades (owner 10 Dec: "analyse failure"). Read-only; decides nothing.
Joins the pilot ledger (with the exchange-confirmed rows) to the decision records by coin + window."""
import glob, json, sys, datetime as dt
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, "/home/weatherbot/crypto_lab/pkg_v5/crypto_touch/lab")
import today_discord as T

ROOT = Path("/home/weatherbot/crypto_lab")
rows = [r for r in T._ledger(ROOT) if r.get("pnl") not in ("", None)]
dec = {}
for f in sorted(glob.glob(str(ROOT / "data/newrule_paper/decisions_*.jsonl"))):
    for l in open(f):
        try:
            d = json.loads(l)
        except Exception:
            continue
        dec[(d["coin"], int(d["t0"]))] = d

recs = []
for r in rows:
    d = dec.get((r["coin"], int(float(r["t0"]))))
    if not d:
        continue
    o = d.get("order") or {}; m = o.get("models") or {}; side = (r.get("side") or "").capitalize()
    f = d.get("feats") or {}
    sg = 1 if side == "Up" else -1
    ok = [k for k in ("S1-base", "M2") if (m.get(k) or {}).get("ok")]
    price = float(r.get("fill_avg") or 0) or float(r.get("limit") or 0)
    recs.append(dict(
        day=dt.datetime.fromtimestamp(float(r["t0"]), T.AEST).strftime("%d %b"),
        hour=dt.datetime.fromtimestamp(float(r["t0"]), T.AEST).hour,
        coin=r["coin"], side=side, pnl=float(r["pnl"]), won=float(r["pnl"]) > 0, price=price,
        cleared="both" if len(ok) == 2 else (ok[0] if ok else "?"),
        m3v1="agrees" if (m.get("M3") or {}).get("side") == side else "disagrees",
        m3v2="agrees" if (d.get("side5") or "") == side else "disagrees",
        headroom=round((float(o.get("cap") or 0) - price) * 100),
        r15=("with" if sg * float(f.get("r15m", 0)) > 0 else "against"),
        r60=("with" if sg * float(f.get("r60m", 0)) > 0 else "against"),
        r240=("with" if sg * float(f.get("r240m", 0)) > 0 else "against"),
        vol=float(f.get("rv60", 0)),
    ))

print(f"joined {len(recs)} of {len(rows)} settled live trades")
vols = sorted(x["vol"] for x in recs); vmed = vols[len(vols) // 2] if vols else 0
for x in recs:
    x["volband"] = "calm (below median)" if x["vol"] < vmed else "busy (median+)"
    x["hblock"] = f"{x['hour'] // 6 * 6:02d}-{x['hour'] // 6 * 6 + 6:02d}"
    x["pband"] = "<0.48" if x["price"] < 0.48 else ("0.48-0.52" if x["price"] <= 0.52 else ">0.52")
    x["today"] = "10 Dec" if x["day"] == "10 Dec" else "7-9 Dec"


def show(key):
    print(f"\n-- by {key}  (today 10 Dec | 7-9 Dec | all)")
    g = defaultdict(lambda: defaultdict(list))
    for x in recs:
        g[x[key]][x["today"]].append(x); g[x[key]]["all"].append(x)
    for k in sorted(g):
        out = []
        for p in ("10 Dec", "7-9 Dec", "all"):
            v = g[k][p]
            out.append(f"{len(v):3d} won {sum(y['won'] for y in v) / len(v):4.0%} {sum(y['pnl'] for y in v):+7.2f}" if v else "  -")
        print(f"   {str(k):22s} " + " | ".join(out))


for k in ("coin", "side", "cleared", "m3v1", "m3v2", "r15", "r60", "r240", "volband", "hblock", "pband"):
    show(k)
print("\n-- today's trades in order")
for x in sorted((x for x in recs if x["day"] == "10 Dec"), key=lambda x: x["hour"]):
    print(f"   {x['hour']:02d}h {x['coin']} {x['side']:4s} {x['price']:.3f} {'W' if x['won'] else 'L'} {x['pnl']:+.2f} cleared {x['cleared']:7s} "
          f"M3v1 {x['m3v1']:9s} M3v2 {x['m3v2']:9s} r15 {x['r15']:7s} r60 {x['r60']:7s} r240 {x['r240']}")
