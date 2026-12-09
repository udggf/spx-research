"""One Discord alert when the pilot wallet reaches $100 (owner 9 Dec 2026: "when wallet reaches $100 we raise the stake to $4").
READ-ONLY: reads the wallet's pUSD from Polygon's public node with the PUBLIC funder address (today_discord.wallet_usd); no key is used.
Posts once (state file data/health/wallet_goal_alert.json), through the Discord webhook in discord_webhook.txt (never printed). The stake is
NOT changed here: that is the owner's step.
cron (weatherbot, VPS):  */15 * * * * cd /home/weatherbot/crypto_lab && venv/bin/python pkg_v5/crypto_touch/lab/wallet_goal_alert.py >> logs/wallet_goal.log 2>&1
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path("/home/weatherbot/crypto_lab")
sys.path.insert(0, str(ROOT / "pkg_v5" / "crypto_touch" / "lab"))
import today_discord as TD  # noqa: E402

state = ROOT / "data" / "health" / "wallet_goal_alert.json"
if state.exists() and json.loads(state.read_text()).get("posted"):
    sys.exit(0)
w = TD.wallet_usd()
stamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
if w is None:
    print(f"{stamp} public node did not answer"); sys.exit(0)
if w < TD.WALLET_GOAL:
    print(f"{stamp} wallet ${w:.2f} < ${TD.WALLET_GOAL:.0f}"); sys.exit(0)
msg = (f"💰 **Wallet reached ${w:.2f}** (goal ${TD.WALLET_GOAL:.0f}) — time to raise the stake to **$4** (your step).\n"
       "1. pilot.env: `CRYPTO_PILOT_STAKE_USDC=4` · 2. vault: stake caps ≥ 4 and daily BUY cap ≈ $140 (35 × $4) · "
       "3. restart: `go_live_newrule.sh`.\n-# read-only alert · posted once · the stake was not changed")
try:
    import httpx
    url = (ROOT / "discord_webhook.txt").read_text().strip()
    r = httpx.post(url, json={"content": msg, "username": "Crypto LIVE - real money"}, timeout=15)
    ok = r.status_code in (200, 204)
except Exception as exc:
    print(f"{stamp} post failed: {type(exc).__name__}"); sys.exit(0)
if ok:
    state.parent.mkdir(parents=True, exist_ok=True); state.write_text(json.dumps({"posted": True, "at": stamp, "wallet": w}))
print(f"{stamp} wallet ${w:.2f} >= goal: alert {'posted' if ok else 'FAILED'}")
