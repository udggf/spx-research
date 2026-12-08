"""Owner 8 Dec 2026 ("This calc is weird", screenshot): two results of the same window showed "pilot so far +$7.68 (8 of 13 won)" and "+$7.61 (8 of 13
won)". Cause: the line used a running total in ledger order up to that order, so when two orders of one window settle in different passes, each
showed a total without the other. Fix: "pilot so far" = every settled order at the time of the post (total, wins, count). VPS, run once:
  python3 vps_patch_discord_newrule_v5.py ~/crypto_lab/pkg_v5/crypto_touch/lab/discord_notify.py"""
import shutil, sys

f = sys.argv[1]; s = open(f, encoding="utf-8").read(); shutil.copy2(f, f[:-3] + ".before_20261208_sofar.py")
crlf = b"\r\n" in open(f, "rb").read()
R = [('                pnl = float(r["pnl"]); tot_k, won_k, n_k = upto[key]\n',
      '                pnl = float(r["pnl"]); tot_k, won_k, n_k = tot, won, len(done)   # every settled order now (was: ledger-order running total)\n')]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s); print("patched", f)
