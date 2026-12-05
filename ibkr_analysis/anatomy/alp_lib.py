"""Alpaca historical SIP quotes (free plan, data only). The key is read from ~/.alpaca_key (mode 600) and never printed. Only dates allowed by holdout_2021.keep are requested."""
import json, os, stat, time, urllib.error, urllib.parse, urllib.request
import numpy as np
import holdout_2021 as H
_p = os.path.expanduser("~/.alpaca_key"); assert stat.S_IMODE(os.stat(_p).st_mode) & 0o077 == 0, "key file must be private"
_k, _s = open(_p).read().split()
BASE = "https://data.alpaca.markets/v2/stocks/"


def get(sym, start, end, kind="quotes", limit=10000, feed="sip", max_pages=1000):
    """start / end: ISO time with Z (UTC)."""
    d = int(start[:10].replace("-", "")); assert bool(H.keep(np.array([d]))[0]), ("reserved date", d)
    out, tok, pages, rem = [], None, 0, None
    while pages < max_pages:
        q = dict(start=start, end=end, limit=limit, feed=feed)
        if tok: q["page_token"] = tok
        r = urllib.request.Request(BASE + sym + "/" + kind + "?" + urllib.parse.urlencode(q), headers={"APCA-API-KEY-ID": _k, "APCA-API-SECRET-KEY": _s})
        for a in range(8):
            try:
                with urllib.request.urlopen(r, timeout=60) as f: j = json.load(f); rem = f.headers.get("X-RateLimit-Remaining"); lim = f.headers.get("X-RateLimit-Limit")
                break
            except urllib.error.HTTPError as e:
                if e.code == 429: time.sleep(3 + 3 * a); continue
                raise RuntimeError("HTTP %d %s" % (e.code, e.read()[:200])) from None
        out += j.get(kind) or []; tok = j.get("next_page_token"); pages += 1
        if not tok: break
    return out, dict(pages=pages, remaining=rem, limit=lim)
