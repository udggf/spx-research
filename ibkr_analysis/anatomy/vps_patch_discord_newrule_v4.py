"""Owner 8 Dec 2026: "sounds good" to a Discord alert when the markets' rules change. VPS, run once, after v1 - v3:
  python3 vps_patch_discord_newrule_v4.py ~/crypto_lab/pkg_v5/crypto_touch/lab/discord_notify.py
Every 5 minutes the notifier reads the current 15-minute market of each coin (BTC / ETH / SOL / XRP) and compares its rules text,
resolution source and outcomes with the copy saved on 8 Dec in data/health/rules_ref.json (the same text the pilot v1.12 and
check_pilot_hourly.py compare). It posts once when any coin's text changes, and once when all four match again. A failed read is
not a change (tried again 5 minutes later). It books nothing and sends no order. Each marker must be found exactly once."""
import shutil, sys

f = sys.argv[1]; s = open(f, encoding="utf-8").read(); shutil.copy2(f, f[:-3] + ".before_20261208_rules.py")
crlf = b"\r\n" in open(f, "rb").read()      # keep the file's Windows line endings
R = [
 ('LIVE_KEYS = ("live_on", "live_halt", "live_seen", "live_primed", "live_prov")\n',
  'LIVE_KEYS = ("live_on", "live_halt", "live_seen", "live_primed", "live_prov", "live_rules")\n'
  'RULES_REF, RULES_EVERY_S = "data/health/rules_ref.json", 300   # 8 Dec 2026: the rules text each coin\'s market must keep\n'
  '_rules_at = 0.0\n'),
 ('def live_events(root: Path, st: dict, with_state: bool = True) -> list[str]:\n',
  r'''def rules_changed(root: Path) -> list[str] | None:
    """Coins whose current market rules text, resolution source or outcomes differ from the copy saved on 8 Dec; None when not
    checked this time (at most every RULES_EVERY_S) or when a market could not be read (a failed read is not a change)."""
    global _rules_at
    if time.time() - _rules_at < RULES_EVERY_S:
        return None
    _rules_at = time.time()
    try:
        ref = json.loads((root / RULES_REF).read_text()); t0 = int(time.time() // 900 * 900); bad = []
        for coin in ("BTC", "ETH", "SOL", "XRP"):
            ev = httpx.get("https://gamma-api.polymarket.com/events", params={"slug": f"{coin.lower()}-updown-15m-{t0}"}, timeout=8.0).json()
            m = ev[0]["markets"][0]
            txt = " ".join((m.get("description") or "").split()) + " | " + str(m.get("resolutionSource")) + " | " + str(m.get("outcomes"))
            if txt != ref.get(coin):
                bad.append(coin)
        return bad
    except Exception:
        return None


def live_events(root: Path, st: dict, with_state: bool = True) -> list[str]:
'''),
 ('    st["live_halt"] = halted\n',
  '    st["live_halt"] = halted\n'
  '    rc = rules_changed(root)\n'
  '    if rc is not None:\n'
  '        was = st.get("live_rules") or []\n'
  '        if rc and rc != was:\n'
  '            out.append(f"⚠️ **Market rules CHANGED** for {\', \'.join(rc)} — the rules text, resolution source or outcomes differ from the copy "\n'
  '                       "saved on 8 Dec. From pilot v1.12 on, a changed market is not traded. Read the new rules before anything else.")\n'
  '        elif was and not rc:\n'
  '            out.append("✅ **Market rules match the saved copy again** for BTC, ETH, SOL and XRP.")\n'
  '        st["live_rules"] = rc\n'),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s); print("patched", f)
