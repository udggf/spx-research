"""Owner 7 Dec 2026: "yes please" to a provisional result on Discord at the close. VPS, run once, after v1 and v2:
  python3 vps_patch_discord_newrule_v3.py ~/crypto_lab/pkg_v5/crypto_touch/lab/discord_notify.py
Adds ONE extra real-money post per filled order, a few seconds after its window ends: our own estimate of the result from Binance
1-second prices (average of the last 60 s of the window against the average of the 60 s before it started). It is NOT the official
result (that is Chainlink's 60 s TWAP stream) and it books nothing: the ledger and the "LIVE result" post still come from the
exchange. Measured before writing this (prov_validate.py, 936 official new-rule results 5-7 Dec 2026): the estimate agreed 933 times
(99.7%); all 3 misses had a gap under 2 bp, 913 of 913 agreed at 2 bp or more. So under 2 bp the post says "too close to call".
Each marker must be found exactly once."""
import shutil, sys

f = sys.argv[1]; s = open(f, encoding="utf-8").read(); shutil.copy2(f, f[:-3] + ".before_20261207_provisional.py")
crlf = b"\r\n" in open(f, "rb").read()      # keep the file's Windows line endings
R = [
 ('import json\n', 'import json\nimport math\n'),
 ('LIVE_KEYS = ("live_on", "live_halt", "live_seen", "live_primed")\n',
  'LIVE_KEYS = ("live_on", "live_halt", "live_seen", "live_primed", "live_prov")\n'
  'PROV_BN = ("https://api.binance.com/api/v3/klines", "https://data-api.binance.vision/api/v3/klines")   # public 1-second prices\n'
  'PROV_CLOSE_BP = 2.0                        # under this gap the provisional result is "too close to call" (every miss on 936 markets was under it)\n'),
 ('def live_events(root: Path, st: dict, with_state: bool = True) -> list[str]:\n',
  r'''def provisional_bp(coin: str, t0: int) -> float | None:
    """7 Dec 2026 (owner: yes to a provisional result at the close). OUR estimate of the new-rule result, in basis points: log of
    (average Binance 1-second close over the last 60 s of the window / the same over the 60 s before it started). >= 0 points to Up.
    None when the prices cannot be read. Not official: the market resolves on Chainlink's 60 s TWAP stream."""
    def avg(end_s: int) -> float | None:
        for url in PROV_BN:
            try:
                js = httpx.get(url, params={"symbol": f"{coin}USDT", "interval": "1s", "startTime": (end_s - 60) * 1000,
                                            "endTime": end_s * 1000 - 1, "limit": 60}, timeout=4.0).json()
                if isinstance(js, list) and len(js) >= 55:
                    return sum(float(k[4]) for k in js) / len(js)
            except Exception:
                pass
        return None
    a = avg(t0); b = avg(t0 + 900) if a is not None else None
    return None if a is None or b is None else math.log(b / a) * 1e4


def _live_prov_text(r: dict, bp: float) -> str:
    head = f"⏱️ **LIVE provisional result (our price feed, NOT official)** · {when(int(r['t0']))} window\n**{r['coin']} {r['side']}** at {cents(r['fill_avg'])} — "
    if abs(bp) < PROV_CLOSE_BP:
        return head + f"**too close to call** (end average {bp:+.1f} bp against the start) · wait for the official result"
    won = (bp >= 0) == (r["side"] == "UP")
    return head + (f"looks **{'WON' if won else 'LOST'}** (end average {abs(bp):.1f} bp {'above' if bp >= 0 else 'below'} the start average)"
                   " · the official result follows")


def live_events(root: Path, st: dict, with_state: bool = True) -> list[str]:
'''),
 ('    rows = live_rows(root); seen = st.setdefault("live_seen", {}); first = not st.get("live_primed")\n',
  '    rows = live_rows(root); seen = st.setdefault("live_seen", {}); first = not st.get("live_primed")\n'
  '    prov = st.setdefault("live_prov", {})                                 # "t0:coin" -> provisional gap in bp, posted once\n'
  '    for k in [k for k in prov if int(k.split(":")[0]) < time.time() - 86400]:\n'
  '        del prov[k]\n'),
 ('        seen[key] = "settled" if settled else status\n',
  '            if (not settled and key not in prov and float(r.get("fill_shares") or 0) > 0 and status not in LIVE_UNKNOWN\n'
  '                    and 2 <= time.time() - (int(r["t0"]) + 900) <= 600):   # the window has just ended and no result is booked yet\n'
  '                bp = provisional_bp(r["coin"], int(r["t0"]))\n'
  '                if bp is not None:\n'
  '                    prov[key] = round(bp, 2); out.append(_live_prov_text(r, bp))\n'
  '        seen[key] = "settled" if settled else status\n'),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s); print("patched", f)
