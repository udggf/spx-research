"""Night guard for the live crypto pilot (owner 10 Dec 2026: "safety guardrails ... during night when I am sleeping and you away"; "make sure it
doesnt cause issue though and must alert via discord if it stop things"). VPS cron, every 5 minutes, as weatherbot.

It can only STOP trading (create data/newrule_live/HALT, which the pilot checks before every order); it never starts, restarts or changes
anything else. Reads: the pilot's ledger, its decision files, the public wallet balance, unit state. Never reads pilot.env, ipc.env, tokens
or keys; the Discord webhook is read from <root>/discord_webhook.txt and never printed (errors print the exception type only).

Alert only (no stop: a dead bot or signer cannot trade anyway; restarting is the owner's switch):
  - ct-newrule not active; signer not running; no decision record written for 35 min.
  - any order that failed or whose result is unknown (POST_UNKNOWN, FILL_UNKNOWN, SENT_CANCEL_FAILED, REFUSED, ERROR other than the
    vault's normal daily-cap refusal), once per order.
STOP and alert:
  - failed / unknown orders in 2 or more different 15-minute windows within the last 60 minutes (a repeating fault or an outage; a single
    slow window like 10 Dec 06:30 is alert only; Polymarket's announced maintenance hours, MAINT, never stop it).
  - wallet value (public pUSD cash + stakes of bets not yet settled) below FLOOR_USD on two checks in a row; a $0 reading never counts.
    After the owner removes a wallet stop, the floor drops to $5 under the value then, until the value is back above FLOOR_USD + 20.
Also alerts if its own checks fail or the ledger cannot be read. Reviewed 10 Dec 2026 (independent): fixes 1-6 applied.
Repeats of the same alert are held back for 6 h. A stop alert that Discord did not accept is retried every run until it is accepted.
After the owner removes HALT, only orders after that moment are counted again.

    python3 ops_guard_v1.py            # one check (cron)
    python3 ops_guard_v1.py --dry      # print what it would do; no stop file, no Discord (add --since-hours N to count older orders)
    python3 ops_guard_v1.py --test     # one Discord test message
Resume trading after a stop:  rm /home/weatherbot/crypto_lab/data/newrule_live/HALT
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path("/home/weatherbot/crypto_lab")
LIVE = ROOT / "data" / "newrule_live"; HALT = LIVE / "HALT"
STATE = ROOT / "data" / "ops_guard" / "state.json"; LOG = ROOT / "logs" / "ops_guard.log"
FLOOR_USD = 40.0                 # wallet value (cash + stakes of open bets) below this, twice in a row, stops trading. 10 Dec: ~$93; the
                                 # pilot's $30 budget (counted from its start, settled +$15.60) allows losses down to about $57, so a
                                 # value under $40 means something the trades do not explain. Review fix 1-2 (10 Dec): was $55 on cash alone.
MAINT = [(datetime(2026, 12, 18, 1, 0), datetime(2026, 12, 18, 2, 10)), (datetime(2026, 12, 29, 1, 0), datetime(2026, 12, 29, 2, 10))]
                                 # Polymarket maintenance (AEST): failed orders in these windows are alerted but never stop trading
STALE_MIN = 35                   # two 15-minute windows without a decision record
BURST_WINDOWS, BURST_S = 2, 3600
REPEAT_S = 6 * 3600
BAD = ("POST_UNKNOWN", "FILL_UNKNOWN", "SENT_CANCEL_FAILED", "REFUSED", "ERROR")
AEST = timezone(timedelta(hours=10))
DRY = "--dry" in sys.argv


def now_s() -> str:
    return datetime.now(AEST).strftime("%d %b %H:%M")


def log(msg: str) -> None:
    if DRY:
        print("LOG:", msg); return
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{now_s()} {msg}\n")


def discord(msg: str) -> bool:
    """True if Discord accepted the post. The webhook URL is never printed."""
    if DRY:
        print("WOULD POST:", msg); return True
    try:
        url = (ROOT / "discord_webhook.txt").read_text().strip()
        req = urllib.request.Request(url, data=json.dumps({"content": msg[:1900]}).encode(),
                                     headers={"Content-Type": "application/json", "User-Agent": "ops-guard/1"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return 200 <= r.status < 300
    except Exception as e:  # noqa: BLE001
        log(f"discord post failed: {type(e).__name__}"); return False


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except Exception:  # noqa: BLE001
        return {}


def save_state(st: dict) -> None:
    if DRY:
        return
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp"); tmp.write_text(json.dumps(st)); os.replace(tmp, STATE)


def unit_active(u: str) -> bool | None:
    """None if the check itself failed (review fix 3: a hung check must not end the run before the order and wallet checks)."""
    try:
        env = dict(os.environ, XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}")
        r = subprocess.run(["systemctl", "--user", "is-active", u], capture_output=True, text=True, env=env, timeout=20)
        return r.stdout.strip() == "active"
    except Exception:  # noqa: BLE001
        return None


def signer_running() -> bool | None:
    try:   # the full command line, so this program's own shell or an ssh session never matches (review fix 6)
        return subprocess.run(["pgrep", "-f", "/etc/polymarket/signer_daemon.py --host"], capture_output=True, timeout=20).returncode == 0
    except Exception:  # noqa: BLE001
        return None


def decisions_age_min() -> float | None:
    fs = sorted((ROOT / "data" / "newrule_paper").glob("decisions_*.jsonl"), key=lambda p: p.stat().st_mtime)
    return (time.time() - fs[-1].stat().st_mtime) / 60 if fs else None


def wallet() -> float | None:
    try:
        sys.path.insert(0, str(ROOT / "pkg_v5" / "crypto_touch" / "lab"))
        import today_discord  # noqa: PLC0415  public pUSD balance of the public funder address, no key
        return today_discord.wallet_usd()
    except Exception:  # noqa: BLE001
        return None


def in_maint(t0: float) -> bool:
    t = datetime.fromtimestamp(t0, AEST).replace(tzinfo=None)
    return any(a <= t <= b for a, b in MAINT)


def read_ledger() -> list | None:
    """The pilot's live rows, or None if the ledger cannot be read (review fix 4: reported, not just logged)."""
    try:
        return [r for r in csv.DictReader(open(LIVE / "intents.csv", newline="", encoding="utf-8")) if r.get("mode") == "live"]
    except Exception as e:  # noqa: BLE001
        log(f"ledger read failed: {type(e).__name__}"); return None


def bad_rows(rows: list, since: float) -> list:
    out = []
    for r in rows:
        try:   # one malformed row must not drop the rows after it
            if float(r.get("t0") or 0) <= since:
                continue
            st, why = r.get("status") or "", r.get("reason") or ""
            if st in BAD and not (st == "ERROR" and "Daily BUY cap" in why):
                out.append(r)
        except (TypeError, ValueError):
            continue
    return out


def open_stakes(rows: list) -> float:
    """Dollars in bets placed in the last 45 min and not yet settled: not in the wallet's cash, still the wallet's money."""
    s = 0.0
    for r in rows:
        try:
            if float(r["t0"]) > time.time() - 2700 and (r.get("pnl") or "") == "" and r.get("status") in ("PENDING", "SENT", "FILLED", "PARTIAL", "POST_UNKNOWN", "FILL_UNKNOWN"):
                s += float(r.get("fill_usd") or r.get("stake") or 0)
        except (TypeError, ValueError, KeyError):
            continue
    return s


def stop(st: dict, why: str) -> None:
    """Create the stop file (never removed by this program) and queue a stop alert until Discord accepts it."""
    if DRY:
        print("WOULD STOP:", why); return
    if not HALT.exists():
        HALT.write_text(f"ops_guard: {why} at {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n")
        st["halt_by_guard"] = True; log(f"STOP: {why}")
    st.setdefault("pending", []).append(
        f"🛑 **Crypto bot STOPPED by the night guard** ({now_s()} Brisbane): {why}.\n"
        f"No new orders until you remove the stop file. To resume, in Termius as weatherbot:\n"
        f"`rm /home/weatherbot/crypto_lab/data/newrule_live/HALT`")


def alert(st: dict, key: str, msg: str) -> None:
    last = st.setdefault("sent", {}).get(key, 0)
    if time.time() - last >= REPEAT_S and discord(f"⚠️ **Crypto night guard** ({now_s()} Brisbane): {msg}"):
        st["sent"][key] = time.time(); log(f"ALERT {key}: {msg}")


def main() -> None:
    st = load_state()
    if "--test" in sys.argv:
        ok = discord(f"✅ Crypto night guard test ({now_s()} Brisbane): alerts reach this channel. No action taken.")
        print("discord accepted" if ok else "discord did NOT accept (see logs/ops_guard.log)"); return
    st.setdefault("count_from", time.time())           # first run: earlier rows (e.g. 10 Dec 06:30) are not counted
    if DRY and "--since-hours" in sys.argv:            # test only: count rows from N hours ago (nothing is written in --dry)
        st["count_from"] = time.time() - 3600 * float(sys.argv[sys.argv.index("--since-hours") + 1])
    if st.get("halt_by_guard") and not HALT.exists():   # the owner removed the stop file: count only orders after this moment
        st.update(halt_by_guard=False, count_from=time.time(), low=0); log("stop file removed by the owner: counting restarts")
        if st.get("last_value") is not None:            # a wallet stop the owner overrode: don't stop again at once on the same level
            st["floor"] = min(FLOOR_USD, float(st["last_value"]) - 5)
        discord(f"▶️ Crypto night guard ({now_s()} Brisbane): stop file removed, trading allowed again; counting restarts now.")

    ua = unit_active("ct-newrule")
    if ua is False:
        alert(st, "bot_down", "the live bot (ct-newrule) is NOT running: no orders are being placed. Restart is your switch (go_live_newrule.sh).")
    sr = signer_running()
    if sr is False:
        alert(st, "signer_down", "the signer is NOT running: orders cannot be sent.")
    if ua is None or sr is None:
        alert(st, "check_failed", "the guard could not check the bot or the signer (a system command hung).")
    try:
        age = decisions_age_min()
    except Exception:  # noqa: BLE001
        age = None
    if age is None or age > STALE_MIN:
        alert(st, "stale", f"no decision record for {'ever' if age is None else f'{age:.0f} min'}: the bot may be frozen.")

    led = read_ledger()
    if led is None:
        alert(st, "ledger", "the bot's ledger (data/newrule_live/intents.csv) cannot be read: order checks are blind until it is back.")
        led = []
    rows = bad_rows(led, float(st["count_from"]))
    seen = set(st.get("seen", []))
    new = [r for r in rows if f"{r['t0']}-{r['coin']}" not in seen]
    for t0 in sorted({r["t0"] for r in new}):          # one message per window
        grp = [r for r in new if r["t0"] == t0]; t = datetime.fromtimestamp(float(t0), AEST).strftime("%H:%M")
        what = ", ".join(f"{r['coin']} {r.get('side')} {r['status']}" for r in grp)
        if discord(f"⚠️ **Crypto night guard** ({now_s()} Brisbane): window {t}: {what} ({(grp[0].get('reason') or '')[:100]}). "
                   f"Alert only; trading continues unless it repeats in another window within the hour."):
            seen.update(f"{r['t0']}-{r['coin']}" for r in grp); log(f"ALERT window {t}: {what}")
    st["seen"] = sorted(seen)[-500:]
    recent = {int(float(r["t0"])) // 900 for r in rows if float(r["t0"]) > time.time() - BURST_S and not in_maint(float(r["t0"]))}
    if len(recent) >= BURST_WINDOWS and not HALT.exists():
        stop(st, f"failed or unknown orders in {len(recent)} different windows within the last hour (a repeating fault or an outage)")

    w = wallet()
    floor = float(st.get("floor", FLOOR_USD))
    if w is not None and w > 0:                          # review fix 1: a $0 reading (node error) never counts
        v = w + open_stakes(led); st["last_value"] = round(v, 2)
        st["low"] = st.get("low", 0) + 1 if v < floor else 0
        if "floor" in st and v >= FLOOR_USD + 20:        # recovered well above the normal floor: back to the normal floor
            st.pop("floor")
        if st["low"] >= 2 and not HALT.exists():         # two low readings in a row (5 min apart)
            stop(st, f"wallet value ${v:.2f} (cash ${w:.2f} + open bets) is below the ${floor:.0f} floor twice in a row")
    w_txt = w
    if HALT.exists() and not st.get("halt_by_guard"):
        alert(st, "halt_other", "trading is stopped by a stop file the guard did not write: " + HALT.read_text()[:160].strip())

    pend = []
    for m in st.get("pending", []):
        if not discord(m):
            pend.append(m)
    st["pending"] = pend
    save_state(st)
    if DRY:
        print(f"bot {ua} signer {sr} decisions {age and round(age)} min, bad rows counted {len(rows)}, "
              f"windows in last hour {len(recent)}, wallet {w_txt}, value {st.get('last_value')}, floor {floor}, HALT {HALT.exists()}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001 - the guard must never crash loudly or touch anything on its own failure
        log(f"guard error: {type(e).__name__}")
