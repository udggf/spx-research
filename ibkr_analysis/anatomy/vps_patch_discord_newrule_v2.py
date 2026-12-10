"""Owner 7 Dec 2026, on a screenshot of the !crypto / daily summary post: "clear those ones". VPS, run once, after v1:
  python3 vps_patch_discord_newrule_v2.py ~/crypto_lab/pkg_v5/crypto_touch/lab/discord_notify.py
Takes the old PAPER Head Start content out of the summary post: the hs50f / hs_vol / hs_sharp lines, the last-trades table, the
hs50f dry-run line and the three Head Start pictures. The summary (daily post, !crypto, !summary) becomes the real-money new-rule
pilot only: the same text and picture as !live. Paper files on disk are NOT deleted; !headstart, !trades and the M3/T3 and CTA
posts are not touched. Each marker must be found exactly once."""
import shutil, sys

f = sys.argv[1]; s = open(f, encoding="utf-8").read(); shutil.copy2(f, f[:-3] + ".before_20261207_clearpaper.py")
crlf = b"\r\n" in open(f, "rb").read()      # keep the file's Windows line endings


def cut(s: str, start: str, end: str, body: str) -> str:
    assert s.count(start) == 1 and s.count(end) == 1, (s.count(start), s.count(end), start)
    a = s.index(start) + len(start); b = s.index(end); assert a < b
    return s[:a] + body + s[b:]


s = cut(s, "def summary(root: Path) -> str:\n", "def live_rows(root: Path) -> list[dict]:",
        '    """The summary post (daily, !crypto, !summary). 7 Dec 2026 (owner: "clear those ones"): the paper Head Start books, their\n'
        '    last-trades table and the old hs50f dry-run line are no longer shown; it is the real-money new-rule pilot only."""\n'
        '    return live_text(root)\n\n\n')
s = cut(s, "def charts(root: Path) -> list[tuple[str, bytes]]:\n", "def hs_charts(root: Path) -> list[tuple[str, bytes]]:",
        '    """Pictures for the summary post. 7 Dec 2026: the Head Start pictures were taken out; the real-money pilot\'s only."""\n'
        '    return live_charts(root)\n\n\n')
open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(s); print("patched", f)
