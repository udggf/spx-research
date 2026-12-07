"""Owner 7 Dec 2026: "discord bot didnt show" / "take off the old ledger no longer needed". VPS, run once:
  python3 vps_patch_discord_newrule_v1.py ~/crypto_lab/pkg_v5/crypto_touch/lab/discord_notify.py
Points the bot's REAL-MONEY part at the new-rule pilot (data/newrule_live, logs/newrule_paper.log) and takes the old head-start pilot's ledger
(data/live_pilot) out of it. Paper head-start posts are untouched. The old ledger file itself is NOT deleted. Each replacement must match exactly once."""
import shutil, sys

f = sys.argv[1]; s = open(f, encoding="utf-8").read(); shutil.copy2(f, f[:-3] + ".before_20261207_newrule.py")
crlf = b"\r\n" in open(f, "rb").read()      # the bot's file has Windows line endings: keep them, so the diff is only the change
R = [
 ('LIVE_DIR = "data/live_pilot"               # the real-money head-start pilot\'s ledger folder (live_exec.SignerExecutor)',
  'LIVE_DIR = "data/newrule_live"             # 7 Dec 2026 (owner: old ledger no longer needed): the NEW-RULE pilot\'s ledger; was data/live_pilot (head start)\n'
  'LIVE_LOG = "logs/newrule_paper.log"        # the new-rule recorder\'s log: its "order path:" line says whether the pilot is on'),
 ('    lp = root / "data" / "live_pilot" / "intents.csv"', '    lp = root / LIVE_DIR / "intents.csv"'),
 ('            halted = (root / "data" / "live_pilot" / "HALT").exists()', '            halted = (root / LIVE_DIR / "HALT").exists()'),
 ('        L.append(f"💵 **LIVE pilot (`hs50f`, real money):** on (up to', '        L.append(f"💵 **LIVE pilot (new rule, real money):** on (up to'),
 ('                f"💵 **LIVE pilot (`hs50f`, real money):** {len(sent)} sent', '                f"💵 **LIVE pilot (new rule, real money):** {len(sent)} sent'),
 ('    L = [f"💵 **LIVE pilot (`hs50f`, real money)** — {head}"', '    L = [f"💵 **LIVE pilot (new rule, real money)** — {head}"'),
 ('            out.append(f"💵 **LIVE · Crypto Head Start pilot is ON (`hs50f`, real money)** — up to',
  '            out.append(f"💵 **LIVE · Crypto new-rule pilot is ON (real money, BTC / ETH / SOL / XRP)** — up to'),
 # the two lines below are used by nothing once live_state reads the new log; the header note is brought up to date
 ('HS_LOG = "logs/headstart_paper.log"        # the recorder\'s log: its start lines say whether the pilot is on\n', ''),
 ('_LIVE_ON_RE = re.compile(r"at up to \\$([\\d.]+).*?daily loss stop \\$([\\d.]+), budget \\$([\\d.]+)")\n', ''),
 ("one when it is stopped (live_events). These read the pilot's own ledger (data/live_pilot/intents.csv) and the recorder's\n",
  "one when it is stopped (live_events). Since 7 Dec 2026 these read the NEW-RULE pilot's ledger (data/newrule_live/intents.csv)\n"
  "and the new-rule recorder's log (the head-start pilot's ledger, data/live_pilot, is no longer read); the recorder's\n"),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
a0 = s.index("    f = root / HS_LOG\n"); a1 = s.index("def live_text(root: Path, n: int = 12) -> str:")
new = r'''    f = root / LIVE_LOG                      # 7 Dec 2026: the new-rule recorder prints "order path: LIVE: stake $3.00 (ceiling $25), daily stop $10, budget $10, ..."
    if not f.exists():                       # or "order path: dry run (reason)" at every start
        return None
    with open(f, "rb") as fh:
        fh.seek(0, 2); n = fh.tell(); fh.seek(max(0, n - 400_000))
        said = [ln for ln in fh.read().decode("utf-8", "replace").splitlines() if ln.startswith("order path:")]
    if not said:
        return None
    if said[-1].startswith("order path: LIVE"):
        m = re.search(r"stake \$([\d.]+).*?daily stop \$([\d.]+), budget \$([\d.]+)", said[-1])
        stake, day, budget = (float(x) for x in m.groups()) if m else (0.0, 0.0, 0.0)
        return {"on": True, "stake": stake, "day": day, "budget": budget}
    return {"on": False, "why": said[-1].split("dry run", 1)[-1].strip(" :()")[:160]}


'''
s = s[:a0] + new + s[a1:]; open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s); print("patched", f)
