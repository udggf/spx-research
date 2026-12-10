"""Alpaca historical SIP quotes (free plan, data only). The key is read from ~/.alpaca_key (mode 600) and never printed. Only dates allowed by holdout_2021.keep are requested."""
import json, os, stat, threading, time, urllib.error, urllib.parse, urllib.request
import numpy as np
import holdout_2021 as H
_p = os.path.expanduser("~/.alpaca_key"); assert stat.S_IMODE(os.stat(_p).st_mode) & 0o077 == 0, "key file must be private"
_k, _s = open(_p).read().split(); BASE = "https://data.alpaca.markets/v2/stocks/"; _lock = threading.Lock(); _next = [0.0]; GAP = 0.34       # at most ~176 requests a minute (the free plan allows 200)


def _wait():
    with _lock: t = max(time.time(), _next[0]); _next[0] = t + GAP
    time.sleep(max(0.0, t - time.time()))


def get(sym, start, end, kind="quotes", limit=10000, feed="sip", max_pages=200):
    """start / end: ISO time with Z (UTC). Every page is either received or the call raises: a failed page is never replaced by an older one."""
    d = int(start[:10].replace("-", "")); assert bool(H.keep(np.array([d]))[0]), ("reserved date", d)
    out, tok, pages = [], None, 0
    while True:
        q = dict(start=start, end=end, limit=limit, feed=feed, sort="asc")
        if tok: q["page_token"] = tok
        r = urllib.request.Request(BASE + sym + "/" + kind + "?" + urllib.parse.urlencode(q), headers={"APCA-API-KEY-ID": _k, "APCA-API-SECRET-KEY": _s}); j = None
        for a in range(8):
            _wait()
            try:
                with urllib.request.urlopen(r, timeout=60) as f: j = json.load(f)
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 or e.code >= 500: time.sleep(4 + 4 * a); continue
                raise RuntimeError("HTTP %d %s" % (e.code, e.read()[:200])) from None
            except (urllib.error.URLError, TimeoutError): time.sleep(4 + 4 * a); continue
        if j is None: raise RuntimeError("no answer after 8 tries")
        out += j.get(kind) or []; tok = j.get("next_page_token"); pages += 1
        if not tok: return out, dict(pages=pages)
        if pages >= max_pages: raise RuntimeError("too many pages")
