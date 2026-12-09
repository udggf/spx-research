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
VAULT_CAP_USD = 105.0         # owner raised 75 -> 105 on 9 Dec 2026 11:06 AEST (LEDGER.md); change here if the vault cap changes
ACCEPTED = ("FILLED", "PARTIAL", "NOT_FILLED")
# Wallet (owner 9 Dec: "when wallet reaches $100 we raise the stake to $4"): the PUBLIC funder address (as in the weather repo's
# scripts/check_wallet_balance.py) and pUSD, Polymarket's collateral token, read from Polygon's public node. No key is used.
FUNDER = "0x26cD235c07eDC0B9D82c81093e30F67eCaec2dD6"
PUSD = "0xC011a7E12a19f7B1f670d46F03B03f3342E82DFB"
RPC = "https://polygon-bor-rpc.publicnode.com"
WALLET_GOAL = 100.0
_wcache: dict = {}


def wallet_usd() -> float | None:
    """pUSD cash in the funder wallet (open positions not included); cached 60 s; None if the public node does not answer."""
    if _wcache and time.time() - _wcache["t"] < 60:
        return _wcache["v"]
    import json
    import urllib.request
    body = {"jsonrpc": "2.0", "method": "eth_call", "id": 1,
            "params": [{"to": PUSD, "data": "0x70a08231" + FUNDER[2:].lower().zfill(64)}, "latest"]}
    try:
        req = urllib.request.Request(RPC, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as r:
            v = int(json.loads(r.read().decode()).get("result", "0x0"), 16) / 1e6
    except Exception:
        return None
    _wcache.update(t=time.time(), v=v)
    return v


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
    w = wallet_usd()
    if w is None:
        L.append("Wallet: public node did not answer")
    else:
        L.append(f"Wallet: {_bar(min(w, WALLET_GOAL), WALLET_GOAL)} **${w:.2f}** / ${WALLET_GOAL:.0f} → stake $4"
                 + (" ✅ reached" if w >= WALLET_GOAL else f" · ${WALLET_GOAL - w:.2f} to go"))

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


def _state(root: Path) -> dict:
    """Everything the chart needs, from the ledger only."""
    f = root / "data" / "newrule_live" / "intents.csv"
    rows = [r for r in csv.DictReader(open(f, newline="", encoding="utf-8")) if r.get("mode") == "live"] if f.exists() else []
    now = time.time(); now_l = datetime.now(AEST); mid0 = now_l.replace(hour=0, minute=0, second=0, microsecond=0)
    t_mid0 = mid0.timestamp(); t_mid1 = t_mid0 + 86400
    acc = [(_f(r.get("t0")) + _f(r.get("sent_at")), _f(r.get("stake"))) for r in rows if (r.get("status") or "") in ACCEPTED]
    acc = [(t, s) for t, s in acc if t > now - 86400]
    first = min((_f(r.get("t0")) for r in rows), default=now); span_h = min(24.0, max(1.0, (now - first) / 3600))
    rate = sum(_f(r.get("t0")) > now - 86400 for r in rows) / span_h
    stake = _f(rows[-1].get("stake"), 3.0) if rows else 3.0
    return dict(rows=rows, now=now, now_l=now_l, t_mid0=t_mid0, t_mid1=t_mid1, acc=acc, rate=rate, stake=stake)


def today_charts(root: Path) -> list:
    """One PNG: today's timeline (orders, running P&L, when the next order is likely) over the vault room left through the day."""
    try:
        import io
        import math
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []
    INK, MUTED, RULE, ACCENT = "#111111", "#6B7280", "#D1D5DB", "#2F6FED"
    WIN, LOSS, OPEN = "#2A9D5C", "#DB4D45", "#9CA3AF"
    S = _state(root); now, t0d, t1d, rate, stake = S["now"], S["t_mid0"], S["t_mid1"], S["rate"], S["stake"]
    hr = lambda t: (t - t0d) / 3600   # noqa: E731  hours since midnight Brisbane
    td = [r for r in S["rows"] if _f(r.get("t0")) >= t0d]

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 6.2), gridspec_kw={"height_ratios": [3, 1.6], "hspace": 0.35})
    fig.subplots_adjust(top=0.80, left=0.08, right=0.97, bottom=0.09)

    # running P&L of settled orders (settled at the window's end)
    done = sorted(((_f(r["t0"]) + 900, _f(r["pnl"])) for r in td if (r.get("pnl") or "") != ""), key=lambda x: x[0])
    xs, ys, run = [0.0], [0.0], 0.0
    for t, p in done:
        run += p; xs += [hr(t), hr(t)]; ys += [ys[-1], run]
    xs.append(hr(now)); ys.append(run)
    ax.plot(xs, ys, color=ACCENT, lw=2.2, zorder=3)
    ax.fill_between(xs, ys, 0, color=ACCENT, alpha=0.08, zorder=1)
    ax.axhline(0, color=RULE, lw=1)
    for r in td:
        st = r.get("status") or ""; x = hr(_f(r["t0"])); p = r.get("pnl") or ""
        if st in ("FILLED", "PARTIAL") and p != "":
            ax.scatter(x, 0, s=90, marker="^" if _f(p) > 0 else "v", color=WIN if _f(p) > 0 else LOSS, zorder=4, edgecolor="white", lw=0.8)
        elif st in ("FILLED", "PARTIAL"):
            ax.scatter(x, 0, s=70, marker="o", color=OPEN, zorder=4)
        else:
            ax.scatter(x, 0, s=60, marker="o", facecolor="white", edgecolor=OPEN, zorder=4)
    # when the next order is likely: orders arrive at about `rate` an hour -> chance of one by t = 1 - exp(-rate t)
    xn = hr(now)
    ax.axvline(xn, color=INK, lw=1.2, ls="--", zorder=2); ax.text(xn, 1.02, "now", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=10, color=INK)
    head = "No order rate yet"
    if rate > 0:
        h50, h90 = math.log(2) / rate, math.log(10) / rate
        ax.axvspan(xn, min(24, xn + h90), color=WIN, alpha=0.10, zorder=0)
        ax.axvspan(xn, min(24, xn + h50), color=WIN, alpha=0.14, zorder=0)
        for h, lab in ((h50, "50%"), (h90, "90%")):
            if xn + h <= 24:
                ax.axvline(xn + h, color=WIN, lw=1.4, zorder=2)
                ax.text(xn + h, 0.97, f" {lab}\n {datetime.fromtimestamp(now + h * 3600, AEST):%H:%M}", transform=ax.get_xaxis_transform(), va="top", fontsize=10, color=WIN)
        t50 = datetime.fromtimestamp(now + h50 * 3600, AEST); t90 = datetime.fromtimestamp(now + h90 * 3600, AEST)
        head = f"Next order likely by {t50:%H:%M} (50%) · almost surely by {t90:%H:%M} (90%)"
    nw = math.ceil(now / 900) * 900
    for k in range(16):
        ax.plot([hr(nw + 900 * k)] * 2, [0, 0], marker="|", ms=10, color=MUTED, zorder=2)
    ax.set_xlim(0, 24); ax.set_xticks(range(0, 25, 3)); ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 25, 3)], fontsize=10, color=MUTED)
    ax.set_ylabel("P&L today ($)", color=MUTED, fontsize=11)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED)

    # vault room through the rest of the day (if no new orders): stakes drop out 24 h after they were accepted
    ts = [now + 300 * k for k in range(int((t1d - now) // 300) + 2)]
    room = [max(0.0, VAULT_CAP_USD - sum(s for ta, s in S["acc"] if ta > t - 86400)) for t in ts]
    bx.step([hr(t) for t in ts], room, where="post", color=ACCENT, lw=2)
    bx.fill_between([hr(t) for t in ts], room, step="post", color=ACCENT, alpha=0.10)
    bx.axhline(stake, color=LOSS, lw=1, ls=":"); bx.text(0.2, stake, f" 1 order (${stake:.0f})", va="bottom", fontsize=9, color=LOSS)
    bx.set_xlim(0, 24); bx.set_ylim(0, VAULT_CAP_USD * 1.05); bx.set_xticks(range(0, 25, 3))
    bx.set_xticklabels([f"{h:02d}:00" for h in range(0, 25, 3)], fontsize=10, color=MUTED)
    bx.set_ylabel("Vault room ($)", color=MUTED, fontsize=11); bx.axvline(xn, color=INK, lw=1.2, ls="--")
    for s in ("top", "right"): bx.spines[s].set_visible(False)
    bx.tick_params(colors=MUTED)

    settled = [r for r in td if (r.get("pnl") or "") != ""]; won = sum(_f(r["pnl"]) > 0 for r in settled)
    allow = int(room[-1] // stake) if room else 0; exp = min(rate * max(0.0, (t1d - now) / 3600), allow)
    fig.text(0.08, 0.965, head, fontsize=16, fontweight="bold", color=INK, va="top")
    w = wallet_usd(); ws = f"   ·   wallet ${w:.2f} / ${WALLET_GOAL:.0f}" if w is not None else ""
    fig.text(0.08, 0.895, f"Today so far: {len(td)} orders · {won} won · {len(settled) - won} lost · P&L {'+' if run >= 0 else '-'}${abs(run):.2f}"
             f"   ·   ~{exp:.0f} more expected before midnight{ws}", fontsize=11.5, color=MUTED, va="top")
    fig.text(0.08, 0.845, "▲ won   ▼ lost   ● open   ○ not filled   |  next windows   shaded = when the next order is likely   ·   lower: vault room if no new orders",
             fontsize=9, color=MUTED, va="top")
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=150, facecolor="white"); plt.close(fig)
    return [("today.png", buf.getvalue())]
