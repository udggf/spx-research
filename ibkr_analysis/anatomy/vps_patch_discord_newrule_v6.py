"""Owner 8 Dec 2026 ("I agree switch to alarm"): the pilot (v1.13) has no daily stop; it prints "daily stop $0" and an edge-loss alarm. Discord's
"pilot is ON" post and the summary head then say "edge-loss alarm (no daily stop)" instead of "daily stop $0". VPS, run once:
  python3 vps_patch_discord_newrule_v6.py ~/crypto_lab/pkg_v5/crypto_touch/lab/discord_notify.py"""
import shutil, sys

f = sys.argv[1]; s = open(f, encoding="utf-8").read(); shutil.copy2(f, f[:-3] + ".before_20261208_alarm.py")
crlf = b"\r\n" in open(f, "rb").read()
DS = '(f"daily stop ${ls[\'day\']:.0f}" if ls[\'day\'] > 0 else "edge-loss alarm (no daily stop)")'
R = [
 # the ON post: two adjacent f-strings; the second is replaced by an explicit + expression (implicit concatenation would call a string)
 ('f"daily stop ${ls[\'day\']:.0f} · budget ${ls[\'budget\']:.0f}. Every real order, result and stop is posted here.")',
  '+ ' + DS + ' + f" · budget ${ls[\'budget\']:.0f}. Every real order, result and stop is posted here.")'),
 # the summary head
 ('head = f"on · up to ${ls[\'stake\']:.2f} an order · daily stop ${ls[\'day\']:.0f} · budget ${ls[\'budget\']:.0f}"',
  'head = f"on · up to ${ls[\'stake\']:.2f} an order · " + ' + DS + ' + f" · budget ${ls[\'budget\']:.0f}"'),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s); print("patched", f)
