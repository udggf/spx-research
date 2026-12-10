"""Night guard v2 for the live crypto pilot (owner 10 Dec 2026: "safety guardrails ... during night when I am sleeping and you away"; "make sure
it doesnt cause issue though and must alert via discord if it stop things"). VPS cron, every 5 minutes, as weatherbot.

v2 (owner 10 Dec: "only report when there's [an error] or fixes that need to be made ... all errors need to be alerted to me first ... if it's
not gonna have a big impact, it can fix it directly"; approved auto-fix: "Restart recorders & Discord bots" only):
  - every alert says WHY it probably happened and WHAT TO DO, with the exact Termius command (PLAY below). No daily report: silent when fine.
  - AUTO-FIX (approved, no money involved): a stopped recorder or crypto Discord bot (AUTO_UNITS) is announced, restarted with its saved
    command (ops_unit_cmds_20261209.txt), and the result posted; at most 3 restarts an hour per unit, then alert only.
  - new alerts: the vault's daily buy cap refused an order (with the command to raise it), the VPS disk over 90%.
  - the live bot, the signer, caps, stakes and every stop stay the owner's: alert only.
  - to stop a recorder on purpose without the guard restarting it: touch /home/weatherbot/crypto_lab/data/ops_guard/PAUSE_AUTOFIX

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

    python3 ops_guard_v2.py            # one check (cron)
    python3 ops_guard_v2.py --dry      # print what it would do; no stop file, no restart, no Discord (--since-hours N counts older orders)
    python3 ops_guard_v2.py --test     # one Discord test message
Resume trading after a stop:  rm /home/weatherbot/crypto_lab/data/newrule_live/HALT
"""
from __future__ import annotations

import csv
import json
import os
import re
import shutil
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
AUTO_UNITS = ("ct-discord", "ct-discordbot", "ct-book5m1h", "ct-newrule-late", "ct-newrule-after", "ct-inwindow", "ct-liqrec")
CMDS = ROOT / "ops_unit_cmds_20261209.txt"
MAX_RESTARTS_H = 3
DISK_PCT = 90
H = "/home/weatherbot/crypto_lab"; RM_HALT = f"`rm {H}/data/newrule_live/HALT`"; QUIET = "2-12 min after :00 / :15 / :30 / :45"
PLAY = {   # why it probably happened / what to do (Termius). Owner's actions; the guard only does the AUTO_UNITS restarts.
    "bot_down": "**Why:** the live bot stopped (crash, VPS reboot, or stopped by hand). Nothing trades, nothing is at risk.\n"
                f"**Do (as weatherbot):** `tail -n 20 {H}/logs/newrule_paper.log` to see why, then `{H}/go_live_newrule.sh`, type GO; it must end "
                "with `order path: LIVE`.",
    "signer_down": "**Why:** the signer (it holds the key) stopped: orders cannot be signed. Nothing is at risk.\n"
                   "**Do (as root):** `systemctl status polymarket-signer --no-pager | head -5`, then `systemctl restart polymarket-signer`.",
    "stale": "**Why:** the bot runs but wrote no decision for 35+ min: frozen, or Polymarket's market list is down.\n"
             f"**Do (as weatherbot):** `tail -n 20 {H}/logs/newrule_paper.log`. Same error over and over or nothing new: `{H}/go_live_newrule.sh` (GO).",
    "check_failed": "**Why:** a system command the guard uses hung (VPS overloaded?).\n**Do:** if it repeats: `uptime` and `df -h /`.",
    "ledger": "**Why:** the bot's ledger is missing or unreadable (the bot moves it aside if its columns change after an update).\n"
              f"**Do (as weatherbot):** `ls {H}/data/newrule_live/` and `tail -n 20 {H}/logs/newrule_paper.log`.",
    "POST_UNKNOWN": "**Why:** the reply came after the bot's 8 s wait, usually Polymarket being slow. It often DID fill: `!today` checks the "
                    "exchange and counts it.\n**Do:** nothing for one window. If it repeats within the hour the guard stops trading itself.",
    "FILL_UNKNOWN": "**Why:** the order was placed but its fill could not be read back.\n**Do:** nothing for one window; `!today` confirms fills "
                    "from the exchange.",
    "SENT_CANCEL_FAILED": "**Why:** part of the order did not fill and cancelling the rest failed: it may still rest on the book.\n"
                          "**Do:** polymarket.com → Portfolio → Open orders → cancel anything left.",
    "REFUSED": "**Why:** Polymarket refused the order (balance, allowance, closed market, price step).\n**Do:** read the reason above; for "
               "balance or allowance check the wallet on polymarket.com.",
    "stakecap": "**Why:** the stake is above the vault's per-order cap (the stake was raised without the cap).\n"
                "**Do (as root, " + QUIET + "):** `sed -i 's/^SAFE_PASSAGE_CRYPTO_MAX_STAKE_USDC=.*/SAFE_PASSAGE_CRYPTO_MAX_STAKE_USDC=STAKE/' "
                "/etc/polymarket/ipc.env && systemctl restart polymarket-signer` (STAKE = the pilot's stake).",
    "ERROR": "**Why:** the signer or the network gave an error.\n**Do:** if it repeats, as root: `systemctl restart polymarket-signer` "
             "(" + QUIET + ").",
    "wallet": "**Why:** the wallet is worth less than the trades explain: a withdrawal, or something wrong.\n**Do:** check the wallet and its "
              f"history on polymarket.com. Explained (e.g. you withdrew)? Resume: {RM_HALT}",
    "burst": "**Why:** orders failed in more than one window: Polymarket down or slow, or the signer failing.\n**Do:** check polymarket.com "
             "works and `systemctl status polymarket-signer --no-pager | head -5` (root). When fine, resume: " + RM_HALT,
    "halt_edge": "**Why:** the bot's own loss alarm: recent results look like no edge.\n**Do:** don't resume straight away; look at `!today` "
                 f"and the 09:37 summary. Resume only when you decide: {RM_HALT}",
    "halt_budget": "**Why:** the pilot's total loss budget is used up.\n**Do:** decide whether to go on. More budget (as weatherbot): "
                   f"`sed -i 's/^CRYPTO_PILOT_TOTAL_STOP_USDC=.*/CRYPTO_PILOT_TOTAL_STOP_USDC=NEW/' {H}/pilot.env`, then {RM_HALT} and "
                   f"`{H}/go_live_newrule.sh` (GO).",
    "halt_other": f"**Why:** someone or something created the stop file.\n**Do:** read it: `cat {H}/data/newrule_live/HALT`; resume: {RM_HALT}",
    "disk": f"**Why:** the VPS disk is over {DISK_PCT}% full; recorders and the ledger may fail.\n**Do:** `du -sh {H}/data/* | sort -h | tail`.",
    "unit_failed": "**Why:** it keeps stopping after restarts.\n**Do (as weatherbot):** look at its log in "
                   f"`{H}/logs/` (same name as the unit); no money is involved.",
}


def play(key: str) -> str:
    return "\n" + PLAY[key] if key in PLAY else ""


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


def _t0(r: dict) -> float:
    try:
        return float(r.get("t0") or 0)
    except (TypeError, ValueError):
        return 0.0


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


def stop(st: dict, why: str, key: str) -> None:
    """Create the stop file (never removed by this program) and queue a stop alert until Discord accepts it."""
    if DRY:
        print("WOULD STOP:", why); return
    if not HALT.exists():
        HALT.write_text(f"ops_guard: {why} at {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n")
        st["halt_by_guard"] = True; log(f"STOP: {why}")
    st.setdefault("pending", []).append(
        f"🛑 **Crypto bot STOPPED by the guard** ({now_s()} Brisbane): {why}. No new orders until you remove the stop file." + play(key))


def alert(st: dict, key: str, msg: str, pkey: str | None = None) -> None:
    last = st.setdefault("sent", {}).get(key, 0)
    if time.time() - last >= REPEAT_S and discord(f"⚠️ **Crypto guard** ({now_s()} Brisbane): {msg}" + play(pkey or key)):
        st["sent"][key] = time.time(); log(f"ALERT {key}: {msg}")


def restart_unit(u: str) -> bool:
    """Restart a no-money unit with its saved command; True if it is active ~20 s later."""
    if DRY:
        print("WOULD RESTART:", u); return True
    try:
        cmd = next(line.split("\t", 1)[1].strip() for line in CMDS.read_text().splitlines() if line.split("\t", 1)[0] == u)
        cmd = cmd[len("/usr/bin/bash -c "):] if cmd.startswith("/usr/bin/bash -c ") else cmd
        env = dict(os.environ, XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}")
        subprocess.run(["systemctl", "--user", "reset-failed", u], capture_output=True, env=env, timeout=20)
        subprocess.run(["systemd-run", "--user", "--unit", u, "/usr/bin/bash", "-c", cmd], capture_output=True, env=env, timeout=30)
        time.sleep(20)
        return unit_active(u) is True
    except Exception as e:  # noqa: BLE001
        log(f"restart {u} failed: {type(e).__name__}"); return False


def autofix_units(st: dict) -> None:
    """Approved auto-fix (owner 10 Dec): alert first, restart, post the result. At most MAX_RESTARTS_H an hour per unit."""
    hist = st.setdefault("restarts", {})
    if (STATE.parent / "PAUSE_AUTOFIX").exists():      # the owner stopped a unit on purpose: `touch .../data/ops_guard/PAUSE_AUTOFIX`
        return
    for u in AUTO_UNITS:
        if unit_active(u) is not False:
            continue
        times = [t for t in hist.get(u, []) if t > time.time() - 3600]
        if len(times) >= MAX_RESTARTS_H:
            alert(st, f"unit_failed_{u}", f"{u} stopped again after {len(times)} restarts in the last hour; no more automatic restarts.",
                  "unit_failed"); hist[u] = times; continue
        discord(f"🔧 **Crypto guard** ({now_s()} Brisbane): {u} has stopped (no money involved). Restarting it now (approved auto-fix).")
        ok = restart_unit(u); times.append(time.time()); hist[u] = times; log(f"AUTOFIX {u}: {'ok' if ok else 'FAILED'}")
        discord(f"{'✅' if ok else '❌'} **Crypto guard**: {u} {'is running again' if ok else 'did NOT come back'}."
                + ("" if ok else play("unit_failed")))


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

    autofix_units(st)
    ua = unit_active("ct-newrule")
    if ua is False:
        alert(st, "bot_down", "the live bot (ct-newrule) is NOT running: no orders are being placed.")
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
        r0 = grp[0]; pk = "stakecap" if "Order stake" in (r0.get("reason") or "") else r0["status"]
        if discord(f"⚠️ **Crypto guard** ({now_s()} Brisbane): window {t}: {what} ({(r0.get('reason') or '')[:100]}). Trading continues "
                   f"unless it repeats in another window within the hour." + play(pk)):
            seen.update(f"{r['t0']}-{r['coin']}" for r in grp); log(f"ALERT window {t}: {what}")
    st["seen"] = sorted(seen)[-500:]
    recent = {int(float(r["t0"])) // 900 for r in rows if float(r["t0"]) > time.time() - BURST_S and not in_maint(float(r["t0"]))}
    if len(recent) >= BURST_WINDOWS and not HALT.exists():
        stop(st, f"failed or unknown orders in {len(recent)} different windows within the last hour (a repeating fault or an outage)", "burst")

    caps = [r for r in led if "Daily BUY cap" in (r.get("reason") or "") and _t0(r) > float(st["count_from"])
            and f"cap-{r['t0']}-{r['coin']}" not in seen]
    if caps:   # the vault's daily cap refused orders the bot wanted: a money decision for the owner, never automatic
        m = re.search(r"Daily BUY cap \$([\d.]+)", caps[-1].get("reason") or ""); cap = float(m.group(1)) if m else None
        new = int(cap + 15) if cap else None
        cmd = (f"**Do (as root, {QUIET}):** `cp /etc/polymarket/ipc.env /etc/polymarket/ipc.env.bak && sed -i "
               f"'s/^SAFE_PASSAGE_MAX_DAILY_BUY_USDC=.*/SAFE_PASSAGE_MAX_DAILY_BUY_USDC={new or 'NEW'}/' /etc/polymarket/ipc.env && "
               f"systemctl restart polymarket-signer`, then (as weatherbot) show it in !today: `sed -i 's/^VAULT_CAP_USD = [0-9.]*/VAULT_CAP_USD = "
               f"{new or 'NEW'}.0/' {H}/pkg_v5/crypto_touch/lab/today_discord.py && systemctl --user restart ct-discordbot`")
        if discord(f"⚠️ **Crypto guard** ({now_s()} Brisbane): the vault's daily buy cap"
                   f"{f' (${cap:.0f})' if cap else ''} refused {len(caps)} order(s) the bot wanted.\n**Why:** more orders than the cap allows "
                   f"in 24 h; the cap is your money limit.\nRaising it by $15 = 5 more orders a day. " + cmd):
            seen.update(f"cap-{r['t0']}-{r['coin']}" for r in caps); st["seen"] = sorted(seen)[-500:]; log(f"ALERT cap {len(caps)}")

    try:
        du = shutil.disk_usage("/"); pct = 100 * du.used / du.total
        if pct > DISK_PCT:
            alert(st, "disk", f"VPS disk {pct:.0f}% full.")
    except Exception:  # noqa: BLE001
        pass

    w = wallet()
    floor = float(st.get("floor", FLOOR_USD))
    if w is not None and w > 0:                          # review fix 1: a $0 reading (node error) never counts
        v = w + open_stakes(led); st["last_value"] = round(v, 2)
        st["low"] = st.get("low", 0) + 1 if v < floor else 0
        if "floor" in st and v >= FLOOR_USD + 20:        # recovered well above the normal floor: back to the normal floor
            st.pop("floor")
        if st["low"] >= 2 and not HALT.exists():         # two low readings in a row (5 min apart)
            stop(st, f"wallet value ${v:.2f} (cash ${w:.2f} + open bets) is below the ${floor:.0f} floor twice in a row", "wallet")
    w_txt = w
    if HALT.exists() and not st.get("halt_by_guard"):
        txt = HALT.read_text()[:160].strip()
        pk = "halt_edge" if "edge-loss" in txt else "halt_budget" if "budget" in txt else "halt_other"
        alert(st, "halt_other", "trading is STOPPED by the stop file: " + txt, pk)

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
