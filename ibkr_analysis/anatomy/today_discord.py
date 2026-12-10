"""`!today` for the crypto Discord bot (owner 9 Dec 2026: "a helper I can trigger to see expected trades left for today, in a short visual way";
then "nothing triggered, pushing time later, but prob are static that dont seem right" -> the steady-rate forecast was replaced by what the
pilot actually sees). READ-ONLY: reads the live pilot's ledger (data/newrule_live/intents.csv), its per-window decision records
(data/newrule_paper/decisions_*.jsonl) and the wallet's public pUSD balance; no keys, no orders, no settings.

- So far today (Brisbane day): orders, fills, won / lost / open, P&L from the pilot's own book.
- How close: for each coin in the latest windows, the best ask on the model's side minus the most the rule would pay (the clearing cap of the
  order models, as the pilot recorded it). Zero or below = an order.
- Chance of an order per coming window: from the last 72 h of decision records, the share of windows at that Brisbane hour that produced at least
  one order, shrunk toward the all-hours share (4 windows' weight), so it changes with the time of day and with how the market has been.
- Vault room: the vault caps BUYS at VAULT_CAP_USD over any rolling 24 h; accepted = FILLED, PARTIAL, NOT_FILLED, counted from the send time.
"""
from __future__ import annotations

import csv
import glob
import json
import math
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

AEST = timezone(timedelta(hours=10))
VAULT_CAP_USD = 120.0         # owner: 105 -> 120 on 10 Dec 2026 08:14 AEST ("120 update"); was 75 -> 105 on 9 Dec; change here if the vault cap changes
ACCEPTED = ("FILLED", "PARTIAL", "NOT_FILLED")
COINS = ("BTC", "ETH", "SOL", "XRP")
# Wallet (owner 9 Dec: "when wallet reaches $100 we raise the stake to $4"): the PUBLIC funder address (as in the weather repo's
# scripts/check_wallet_balance.py) and pUSD, Polymarket's collateral token, read from Polygon's public node. No key is used.
FUNDER = "0x26cD235c07eDC0B9D82c81093e30F67eCaec2dD6"
PUSD = "0xC011a7E12a19f7B1f670d46F03B03f3342E82DFB"
RPC = "https://polygon-bor-rpc.publicnode.com"
WALLET_GOAL = 100.0
_wcache: dict = {}


def _f(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def _bar(used: float, cap: float, n: int = 12) -> str:
    k = max(0, min(n, round(n * used / cap))) if cap > 0 else 0
    return "▰" * k + "▱" * (n - k)


def wallet_usd() -> float | None:
    """pUSD cash in the funder wallet (open positions not included); cached 60 s; None if the public node does not answer."""
    if _wcache and time.time() - _wcache["t"] < 60:
        return _wcache["v"]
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


def _ledger(root: Path) -> list:
    f = root / "data" / "newrule_live" / "intents.csv"
    return _reconcile([r for r in csv.DictReader(open(f, newline="", encoding="utf-8")) if r.get("mode") == "live"]) if f.exists() else []


UNKNOWN = ("POST_UNKNOWN", "FILL_UNKNOWN")
_tcache: dict = {}
_ocache: dict = {}   # market_id -> 1 / 0 once the market has closed (a closed result never changes)


def _get_json(url: str):
    import urllib.request
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=6) as r:
        return json.loads(r.read().decode())


def _reconcile(rows: list) -> list:
    """Display only (owner 10 Dec 2026: "can you fix what shows on discord"): an order the pilot logged as unknown because the reply timed out
    (06:30 on 10 Dec: Polymarket answered after the 3 s wait, but the orders filled) is looked up in the wallet's PUBLIC trades and, if it
    filled, shown as filled; its P&L is the pilot's own formula (shares if won, minus cost, minus 0.07 p (1 - p) a share) once the market has
    closed. The pilot's ledger file is never written."""
    todo = [r for r in rows if (r.get("status") or "") in UNKNOWN and (r.get("pnl") or "") == "" and _f(r.get("t0")) > time.time() - 3 * 86400]
    if not todo:
        return rows
    try:
        if not _tcache or time.time() - _tcache["t"] > 120:
            _tcache.update(t=time.time(), v=_get_json(f"https://data-api.polymarket.com/v2/trades?user={FUNDER}&limit=200").get("data") or [])
        trades = _tcache["v"]
    except Exception:
        return rows
    for r in todo:
        t0 = _f(r.get("t0"))
        fl = [t for t in trades if t.get("side") == "BUY" and str(t.get("token_id")) == str(r.get("token")) and t0 - 300 <= _f(t.get("timestamp")) <= t0 + 900]
        if not fl:
            continue
        sh = sum(_f(t.get("size")) for t in fl); usd = sum(_f(t.get("size")) * _f(t.get("price")) for t in fl)
        if sh <= 0:
            continue
        avg = usd / sh; fe = sh * 0.07 * avg * (1 - avg)
        r.update(status="FILLED", fill_shares=round(sh, 4), fill_usd=round(usd, 4), fill_avg=round(avg, 4), fee=round(fe, 4), confirmed="exchange")
        try:
            mid = r["market_id"]
            if mid not in _ocache and _f(r.get("t0")) + 900 < time.time():
                m = _get_json(f"https://gamma-api.polymarket.com/markets/{mid}"); op = json.loads(m.get("outcomePrices") or "[]")
                if m.get("closed") and len(op) == 2 and op[0] in ("0", "1"):
                    _ocache[mid] = int(op[0] == "1")
            if mid in _ocache:
                win = (_ocache[mid] == 1) == (r.get("side") == "UP")
                r["pnl"] = round((sh if win else 0.0) - usd - fe, 4)
        except Exception:
            pass
    return rows


def _decisions(root: Path, hours: float = 72) -> list:
    """Decision records of the order rule (v1.8 on: `order.models` present) from the last `hours`."""
    cut = time.time() - hours * 3600; out = []
    for f in sorted(glob.glob(str(root / "data" / "newrule_paper" / "decisions_*.jsonl")))[-5:]:
        for line in open(f, encoding="utf-8"):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if _f(o.get("t0")) >= cut and isinstance(o.get("order"), dict) and "models" in o["order"]:
                out.append(o)
    return out


def _gap_cents(r: dict) -> float | None:
    """Best ask on each order model's side minus that model's cap, in cents; the smallest over the models (<= 0 means it cleared)."""
    best = None
    for m in r["order"]["models"].values():
        if m.get("vote") is False:      # recorded-only models (M3) never place an order
            continue
        side, cap = m.get("side"), m.get("cap")
        asks = ((r.get("books") or {}).get(side) or {}).get("asks") or []
        if side and cap is not None and asks:
            g = (asks[0][0] - cap) * 100
            best = g if best is None else min(best, g)
    return best


def _profile(dec: list) -> tuple:
    """Per Brisbane hour: (windows, windows with an order, orders); and the all-hours window share."""
    win = {}
    for r in dec:
        w = win.setdefault(int(r["t0"]), 0); win[int(r["t0"])] = w + (1 if (r["order"].get("side") or "") else 0)
    by = {h: [0, 0, 0] for h in range(24)}
    for t0, n in win.items():
        h = datetime.fromtimestamp(t0, AEST).hour; by[h][0] += 1; by[h][1] += n > 0; by[h][2] += n
    tot = sum(v[0] for v in by.values()); share = sum(v[1] for v in by.values()) / tot if tot else 0.0
    per = sum(v[2] for v in by.values()) / tot if tot else 0.0
    return by, share, per


def _p_window(by: dict, share: float, h: int, a: float = 4.0) -> float:
    n, k, _ = by[h]
    return (k + a * share) / (n + a) if (n + a) > 0 else share


def _o_window(by: dict, per: float, h: int, a: float = 4.0) -> float:
    n, _, o = by[h]
    return (o + a * per) / (n + a) if (n + a) > 0 else per


def today_text(root: Path) -> str:
    rows = _ledger(root); now = time.time(); now_l = datetime.now(AEST)
    mid0 = now_l.replace(hour=0, minute=0, second=0, microsecond=0); t_mid0 = mid0.timestamp(); t_mid1 = t_mid0 + 86400
    L = [f"📅 **Today** — {now_l:%a %d %b %H:%M} (Brisbane) · live pilot"]
    w = wallet_usd()
    L.append("Wallet: public node did not answer" if w is None else
             f"Wallet: {_bar(min(w, WALLET_GOAL), WALLET_GOAL)} **${w:.2f}** / ${WALLET_GOAL:.0f} → stake $4"
             + (" ✅ reached" if w >= WALLET_GOAL else f" · ${WALLET_GOAL - w:.2f} to go"))
    td = [r for r in rows if _f(r.get("t0")) >= t_mid0]
    filled = [r for r in td if (r.get("status") or "") in ("FILLED", "PARTIAL")]
    done = [r for r in filled if (r.get("pnl") or "") != ""]
    won = sum(_f(r["pnl"]) > 0 for r in done); pnl = sum(_f(r["pnl"]) for r in done)
    L.append(f"So far: **{len(td)}** orders · {len(filled)} filled · won {won} · lost {len(done) - won} · open {len(filled) - len(done)}"
             f" · P&L **{'+' if pnl >= 0 else '-'}${abs(pnl):.2f}**"
             + (f" · {nc} confirmed on the exchange after a timeout" if (nc := sum(r.get("confirmed") == "exchange" for r in td)) else ""))

    dec = _decisions(root); by, share, per = _profile(dec)
    if dec:
        last_t0 = max(int(r["t0"]) for r in dec)
        gaps = {r["coin"]: _gap_cents(r) for r in dec if int(r["t0"]) == last_t0}
        closest = min(((c, g) for c, g in gaps.items() if g is not None), key=lambda x: x[1], default=None)
        L.append(f"Last window {datetime.fromtimestamp(last_t0, AEST):%H:%M}: " + " · ".join(
            f"{c} {('✅ order' if g <= 0 else f'{g:.0f}c away')}" if g is not None else f"{c} –" for c, g in gaps.items()))
        nxt = math.ceil(now / 900) * 900; ps = [_p_window(by, share, datetime.fromtimestamp(nxt + 900 * k, AEST).hour) for k in range(8)]
        p1 = 1 - math.prod(1 - p for p in ps[:4]); p2 = 1 - math.prod(1 - p for p in ps)
        L.append(f"Chance of an order: next window **{ps[0]:.0%}** · next hour **{p1:.0%}** · next 2 h **{p2:.0%}**"
                 + (f" · closest now: {closest[0]} {closest[1]:.0f}c" if closest and closest[1] > 0 else ""))
    acc = [(_f(r.get("t0")) + _f(r.get("sent_at")), _f(r.get("stake"))) for r in rows if (r.get("status") or "") in ACCEPTED]
    acc = [(t, s) for t, s in acc if t > now - 86400]
    used = sum(s for _, s in acc); stake = _f(rows[-1].get("stake"), 3.0) if rows else 3.0; room_now = max(0.0, VAULT_CAP_USD - used)
    L.append(f"Vault 24h: {_bar(used, VAULT_CAP_USD)} ${used:.0f} / ${VAULT_CAP_USD:.0f} · room for **{int(room_now // stake)}** orders now")
    # owner 10 Dec 2026: show the rolling window, i.e. when each past order drops out of the last 24 h and its room comes back
    frees, room = [], room_now
    for t, s in sorted(acc):
        room += s; frees.append(f"{datetime.fromtimestamp(t + 86400, AEST):%H:%M} → {int(room // stake)}")
        if len(frees) == 4:
            break
    if frees:
        L.append("Rolling 24h, room goes up to: " + " · ".join(frees) + " orders")
    if dec:
        ws = range(int(math.ceil(now / 900)), int(t_mid1 // 900)); exp = sum(_o_window(by, per, datetime.fromtimestamp(k * 900, AEST).hour) for k in ws)
        allow = int((room_now + sum(s for t, s in acc if t + 86400 <= t_mid1)) // stake)
        L.append(f"Rest of today: ~**{min(exp, allow):.0f}** orders expected (by hour of day, last 72 h; vault allows {allow})"
                 + (" · ⚠️ vault cap will bind" if exp > allow else ""))
    L.append("-# read-only · chances from the last 72 h of the pilot's own decisions at each hour · \"c away\" = ask minus the most the rule pays")
    return "\n".join(L)


def today_charts(root: Path) -> list:
    """One PNG, three panels: today's orders and P&L; chance of an order in each of the next 16 windows; how close each coin was in the last
    8 windows (ask minus the rule's cap, cents)."""
    try:
        import io
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []
    INK, MUTED, RULE, ACCENT = "#111111", "#6B7280", "#D1D5DB", "#2F6FED"
    WIN, LOSS, OPEN = "#2A9D5C", "#DB4D45", "#9CA3AF"
    CC = {"BTC": "#F59E0B", "ETH": "#6366F1", "SOL": "#10B981", "XRP": "#0EA5E9"}
    rows = _ledger(root); now = time.time(); now_l = datetime.now(AEST)
    t0d = now_l.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    hr = lambda t: (t - t0d) / 3600   # noqa: E731
    td = [r for r in rows if _f(r.get("t0")) >= t0d]
    dec = _decisions(root); by, share, _ = _profile(dec)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
    fig, (ax, px, gx) = plt.subplots(3, 1, figsize=(10, 9), gridspec_kw={"height_ratios": [2.4, 1.6, 1.8], "hspace": 0.55})
    fig.subplots_adjust(top=0.86, left=0.09, right=0.97, bottom=0.06)

    # 1. today: orders and running P&L
    done = sorted(((_f(r["t0"]) + 900, _f(r["pnl"])) for r in td if (r.get("pnl") or "") != ""), key=lambda x: x[0])
    xs, ys, run = [0.0], [0.0], 0.0
    for t, p in done:
        run += p; xs += [hr(t), hr(t)]; ys += [ys[-1], run]
    xs.append(hr(now)); ys.append(run)
    ax.plot(xs, ys, color=ACCENT, lw=2.2, zorder=3); ax.fill_between(xs, ys, 0, color=ACCENT, alpha=0.08); ax.axhline(0, color=RULE, lw=1)
    for r in td:
        st = r.get("status") or ""; x = hr(_f(r["t0"])); p = r.get("pnl") or ""
        if st in ("FILLED", "PARTIAL") and p != "":
            ax.scatter(x, 0, s=90, marker="^" if _f(p) > 0 else "v", color=WIN if _f(p) > 0 else LOSS, zorder=4, edgecolor="white", lw=0.8)
        elif st == "NOT_FILLED":   # no fill, no money: a grey cross, not an "open" circle
            ax.scatter(x, 0, s=60, marker="x", color=OPEN, zorder=4, lw=1.8)
        else:
            ax.scatter(x, 0, s=60, marker="o", color=OPEN if st in ("FILLED", "PARTIAL") else "white", edgecolor=OPEN, zorder=4)
    ax.axvline(hr(now), color=INK, lw=1.2, ls="--"); ax.set_xlim(0, 24)
    # the latest result often lands right at "now", where its step hides under the dashed line: print the total at the line's end
    ax.annotate(f"{'+' if run >= 0 else '-'}${abs(run):.2f}", (hr(now), run), xytext=(8, 0), textcoords="offset points",
                va="center", ha="left", fontsize=12, fontweight="bold", color=ACCENT)
    ax.set_xticks(range(0, 25, 3)); ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 25, 3)], fontsize=10, color=MUTED)
    ax.set_title("Today: orders (▲ won ▼ lost ● open × not filled) and P&L ($); steps when each result comes in", fontsize=11, color=MUTED, loc="left")

    # 2. chance of an order in each coming window
    nxt = math.ceil(now / 900) * 900; ts = [nxt + 900 * k for k in range(16)]
    ps = [_p_window(by, share, datetime.fromtimestamp(t, AEST).hour) for t in ts] if dec else [0.0] * 16
    labs = [datetime.fromtimestamp(t, AEST).strftime("%H:%M") for t in ts]
    # one flat line per hour (each hour's windows share one chance), labelled once in the middle of its run
    xs3 = [i - 0.5 for i in range(16)] + [15.5]; ys3 = [p * 100 for p in ps] + [ps[-1] * 100]
    px.step(xs3, ys3, where="post", color=WIN, lw=2.6)
    px.fill_between(xs3, ys3, step="post", color=WIN, alpha=0.12)
    i = 0
    while i < 16:
        j = i
        while j + 1 < 16 and abs(ps[j + 1] - ps[i]) < 1e-12: j += 1
        px.text((i + j) / 2, ps[i] * 100 + 2, f"{ps[i]:.0%}", ha="center", va="bottom", fontsize=11, fontweight="bold", color=INK)
        if i > 0: px.axvline(i - 0.5, color=RULE, lw=0.8, zorder=0)
        i = j + 1
    px.set_xlim(-0.5, 15.5)
    px.set_xticks(range(16)); px.set_xticklabels(labs, rotation=0, fontsize=8.5, color=MUTED)
    for lab in px.get_xticklabels()[1::2]: lab.set_visible(False)
    px.set_ylim(0, max(60, max(ps) * 100 + 12)); px.set_ylabel("%", color=MUTED)
    px.set_title("Chance of an order in each coming window (from the last 72 h at that hour)", fontsize=11, color=MUTED, loc="left")

    # 3. how close each coin was in the last 8 windows
    t0s = sorted({int(r["t0"]) for r in dec})[-8:]
    for c in COINS:
        g = [next((_gap_cents(r) for r in dec if r["coin"] == c and int(r["t0"]) == t), None) for t in t0s]
        xs2 = [i for i, v in enumerate(g) if v is not None]; ys2 = [g[i] for i in xs2]
        gx.plot(xs2, ys2, marker="o", color=CC[c], lw=1.8, label=c)
    gx.axhline(0, color=WIN, lw=1.5); gx.axhspan(-30, 0, color=WIN, alpha=0.08)
    gx.text(len(t0s) - 0.5, 0.3, "order line", ha="right", va="bottom", fontsize=9, color=WIN)
    gx.set_xticks(range(len(t0s))); gx.set_xticklabels([datetime.fromtimestamp(t, AEST).strftime("%H:%M") for t in t0s], fontsize=9, color=MUTED)
    allg = [v for r in dec if int(r["t0"]) in t0s for v in [_gap_cents(r)] if v is not None]
    gx.set_ylim(min(-3, min(allg, default=0) - 2), max(10, max(allg, default=10) + 2)); gx.set_ylabel("cents away", color=MUTED)
    gx.legend(ncol=4, fontsize=9, frameon=False, loc="upper left")
    gx.set_title("How close each coin came: ask minus the most the rule would pay (below the line = an order)", fontsize=11, color=MUTED, loc="left")
    for a in (ax, px, gx):
        for s in ("top", "right"): a.spines[s].set_visible(False)
        a.tick_params(colors=MUTED)

    p1 = 1 - math.prod(1 - p for p in ps[:4]); p2 = 1 - math.prod(1 - p for p in ps[:8])
    settled = [r for r in td if (r.get("pnl") or "") != ""]; won = sum(_f(r["pnl"]) > 0 for r in settled)
    w = wallet_usd()
    fig.text(0.09, 0.975, f"Chance of an order: next window {ps[0]:.0%} · next hour {p1:.0%} · next 2 h {p2:.0%}", fontsize=15, fontweight="bold", color=INK, va="top")
    fig.text(0.09, 0.925, f"Today: {len(td)} orders · {won} won · {len(settled) - won} lost · P&L {'+' if run >= 0 else '-'}${abs(run):.2f}"
             + (f"   ·   wallet ${w:.2f} / ${WALLET_GOAL:.0f}" if w is not None else "") + f"   ·   {now_l:%H:%M} Brisbane",
             fontsize=11, color=MUTED, va="top")
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=140, facecolor="white"); plt.close(fig)
    return [("today.png", buf.getvalue())]
