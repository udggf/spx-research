"""Discord posts for the new-rule LIVE pilot (owner 7 Dec 2026: "discord bot didnt show"). VPS ~/crypto_lab/pkg_nr1. Outbound only.
discord_notify.py reads data/live_pilot (the old head-start pilot); the new pilot's ledger is data/newrule_live/intents.csv, so nothing was posted.
This posts, through the same channel webhook (<root>/discord_webhook.txt, read here, never printed or logged): each real order's result, each
settlement, and the stop file. Reads only; touches no order path.   python -u newrule_discord.py --root ~/crypto_lab [--dry]   (--dry prints, posts nothing)"""
import argparse, csv, json, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

NAME = "Crypto LIVE new rule - real money"; POLL = 3.0; AEST = timezone(timedelta(hours=10))
IN_FLIGHT = ("", "PENDING", "SENT"); UNKNOWN = ("FILL_UNKNOWN", "POST_UNKNOWN", "SENT_CANCEL_FAILED")
when = lambda t0: datetime.fromtimestamp(int(t0), AEST).strftime("%a %d %b %H:%M")  # noqa: E731
cents = lambda p: f"{float(p) * 100:.0f}c"  # noqa: E731
money = lambda v: f"+${v:,.2f}" if v >= 0 else f"-${abs(v):,.2f}"  # noqa: E731


def post(url, text):
    for _ in range(3):
        try:
            r = httpx.post(url, json={"content": text[:1900], "username": NAME}, timeout=15.0)
            if r.status_code == 429: time.sleep(float(r.json().get("retry_after", 2))); continue
            return r.status_code in (200, 204)
        except Exception:  # noqa: BLE001
            time.sleep(2)
    return False


def order_text(r):
    head = f"**{r['coin']} {r['side']}**"; st = r.get("status") or "?"; sh = float(r.get("fill_shares") or 0)
    if sh > 0 and st not in UNKNOWN:
        return (f"LIVE order filled (real money, new rule) - {when(r['t0'])} window\n{head}: {sh:.2f} shares at {cents(r['fill_avg'])} = "
                f"**${float(r.get('fill_usd') or 0):.2f}** (ask at decision {cents(r['best_ask_decision'])}, limit {cents(r['limit'])})")
    if st == "NOT_FILLED": return f"LIVE order not filled (new rule) - {when(r['t0'])} window\n{head}: limit {cents(r['limit'])}, nothing spent"
    if st in UNKNOWN: return f"LIVE order needs a wallet check (`{st}`, new rule) - {when(r['t0'])} window\n{head}: counted at the full ${float(r.get('stake') or 0):.2f} until checked"
    return f"LIVE order not sent (`{st}`, new rule) - {when(r['t0'])} window\n{head}: {str(r.get('reason') or 'no reason recorded')[:160]}"


def events(root, st):
    f = root / "data" / "newrule_live" / "intents.csv"; ev = []
    rows = list(csv.DictReader(open(f, newline="", encoding="utf-8"))) if f.exists() else []
    for r in rows:
        k = f"{r['coin']}-{r['t0']}"
        if (r.get("status") or "") not in IN_FLIGHT and k not in st["seen"]: st["seen"].append(k); ev.append(order_text(r))
        if r.get("pnl") not in ("", None) and k not in st["settled"]:
            st["settled"].append(k); done = [x for x in rows if x.get("pnl") not in ("", None)]; tot = sum(float(x["pnl"]) for x in done); won = sum(float(x["pnl"]) > 0 for x in done)
            p = float(r["pnl"]); ev.append(f"{'WON' if p > 0 else 'LOST'} {money(p)} - {r['coin']} {r['side']}, {when(r['t0'])} window (new rule, real money)\nPilot so far: {won} won of {len(done)}, **{money(tot)}**")
    halt = (root / "data" / "newrule_live" / "HALT").exists()
    if halt != st["halt"]: st["halt"] = halt; ev.append("New-rule pilot: stop file is present, no new real orders." if halt else "New-rule pilot: stop file removed.")
    return ev


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", required=True); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    root = Path(a.root).expanduser(); wf = root / "discord_webhook.txt"; sf = root / "data" / "health" / ("newrule_discord_state_dry.json" if a.dry else "newrule_discord_state.json")
    st = json.loads(sf.read_text()) if sf.exists() else dict(seen=[], settled=[], halt=False)
    print(f"newrule_discord started {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}Z {'(dry: prints only)' if a.dry else ''}; webhook file present: {wf.exists()}", flush=True)
    while True:
        try:
            before = json.dumps(st, sort_keys=True); ev = events(root, st); ok = True
            for t in ev:
                if a.dry: print("WOULD POST:", t.replace("\n", " | "), flush=True)
                elif wf.exists(): ok = post(wf.read_text().strip(), t) and ok; time.sleep(0.6)
            if not ok: st = json.loads(before); print(f"{datetime.now(timezone.utc):%H:%M:%S} post failed; will retry", flush=True)
            elif json.dumps(st, sort_keys=True) != before: sf.write_text(json.dumps(st))
            if a.dry: return
        except Exception as exc:  # noqa: BLE001
            print(f"{datetime.now(timezone.utc):%H:%M:%S} notify error: {type(exc).__name__}", flush=True)
        time.sleep(POLL)


if __name__ == "__main__":
    main()
