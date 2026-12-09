"""`!today` for the crypto Discord bot (owner 9 Dec 2026: "a helper I can trigger to see expected trades left for today, in a short visual way").
READ-ONLY: reads the live pilot's ledger (data/newrule_live/intents.csv) and nothing else; no keys, no orders, no settings.

- So far today (Brisbane day): orders, fills, won / lost / open, P&L from the pilot's own book.
- Vault room: the vault caps BUYS at VAULT_CAP_USD over any rolling 24 h (refusal text: "Daily BUY cap ... accepted in the last 24 h").
  Accepted = orders the vault let through (FILLED, PARTIAL, NOT_FILLED); each counts its stake from its send time.
- Expected rest of today: the rate the rule asked for orders over the last 24 h (every live ledger row, refused ones too) x hours left to
  midnight Brisbane, capped by what the vault will allow before midnight (room now + stakes that roll out of the 24 h window before then).
"""
from __future__ import annotations

import csv
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

AEST = timezone(timedelta(hours=10))
VAULT_CAP_USD = 75.0          # owner set 8 Dec 2026 (LEDGER.md); change here if the vault cap changes
ACCEPTED = ("FILLED", "PARTIAL", "NOT_FILLED")


def _f(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def _bar(used: float, cap: float, n: int = 12) -> str:
    k = max(0, min(n, round(n * used / cap))) if cap > 0 else 0
    return "▰" * k + "▱" * (n - k)


def today_text(root: Path) -> str:
    f = root / "data" / "newrule_live" / "intents.csv"
    rows = [r for r in csv.DictReader(open(f, newline="", encoding="utf-8")) if r.get("mode") == "live"] if f.exists() else []
    now = time.time(); now_l = datetime.now(AEST)
    mid0 = now_l.replace(hour=0, minute=0, second=0, microsecond=0); mid1 = mid0 + timedelta(days=1)
    t_mid0, t_mid1 = mid0.timestamp(), mid1.timestamp()
    L = [f"📅 **Today** — {now_l:%a %d %b %H:%M} (Brisbane) · live pilot"]

    td = [r for r in rows if _f(r.get("t0")) >= t_mid0]
    filled = [r for r in td if (r.get("status") or "") in ("FILLED", "PARTIAL")]
    done = [r for r in filled if (r.get("pnl") or "") != ""]
    won = sum(_f(r["pnl"]) > 0 for r in done); pnl = sum(_f(r["pnl"]) for r in done)
    L.append(f"So far: **{len(td)}** orders · {len(filled)} filled · won {won} · lost {len(done) - won} · open {len(filled) - len(done)}"
             f" · P&L **{'+' if pnl >= 0 else '-'}${abs(pnl):.2f}**")

    acc = []
    for r in rows:
        if (r.get("status") or "") in ACCEPTED:
            t = _f(r.get("t0")) + _f(r.get("sent_at"))
            if t > now - 86400:
                acc.append((t, _f(r.get("stake"))))
    used = sum(s for _, s in acc); stake = _f(rows[-1].get("stake"), 3.0) if rows else 3.0
    room_now = max(0.0, VAULT_CAP_USD - used)
    L.append(f"Vault 24h: {_bar(used, VAULT_CAP_USD)} ${used:.0f} / ${VAULT_CAP_USD:.0f} · room for **{int(room_now // stake)}** orders now")

    wanted = [r for r in rows if _f(r.get("t0")) > now - 86400]
    span_h = min(24.0, max(1.0, (now - min((_f(r.get("t0")) for r in rows), default=now)) / 3600))
    rate = len(wanted) / span_h; hours_left = max(0.0, (t_mid1 - now) / 3600)
    freed = sum(s for t, s in acc if t + 86400 <= t_mid1)
    allow = int((room_now + freed) // stake); exp = rate * hours_left
    cap_note = " · ⚠️ vault cap will bind" if exp > allow else ""
    L.append(f"Rest of today: ~**{min(exp, allow):.0f}** orders expected (rule asks ~{rate:.1f}/h × {hours_left:.1f} h; vault allows {allow}){cap_note}")

    nxt = min((t for t, _ in acc), default=None)
    mins = 15 - (now_l.minute % 15)
    L.append(f"Next window in {mins} min" + (f" · next ${stake:.0f} of vault room frees at {datetime.fromtimestamp(nxt + 86400, AEST):%H:%M}" if nxt else ""))
    L.append(f"-# read-only · vault cap ${VAULT_CAP_USD:.0f} per rolling 24 h · rate = orders the rule asked for in the last {span_h:.0f} h")
    return "\n".join(L)
