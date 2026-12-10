"""Audit of Antigravity's cycle 11 (0DTE/1DTE SPY day calendars), TUNE half only (3 Nov 2025 - 30 Apr 2026). May - Oct 2026 is not read.
Finding checked here: `quote_at` rejects a quote whose BID is missing. At the 15:55 exit the short same-day leg is bought back at its ASK, so its bid
is not needed; a same-day option that has gone worthless has no bid, and those trades (the day moved away from the strike = the calendar's losers)
were dropped. This re-runs the unchanged script twice: as filed, and with a missing bid read as $0 (the project's standing rule).
  py -3.14 -X utf8 claude_audit_ag_cycle11_v1.py"""
import os, io, contextlib
AN = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(AN, "ag_cycle11_filtered_calendar_v1.py"), encoding="utf8").read()
src = src.replace('os.path.join(AN, "ag_cycle11_tune_results_v1.json")', 'os.path.join(os.environ["TEMP"], "claude_audit_c11_%s.json" % TAG)')
src = src.replace('AN = os.path.dirname(os.path.abspath(__file__))', f'AN = r"{AN}"').replace('if __name__ == "__main__":\n    main()', '')
FIX = '''
def quote_at(Q, right, K, m_target):
    g = Q.get((right, K))
    if g is None:
        return None
    for m in (m_target, m_target + 1, m_target + 2):
        if m in g.index:
            b, a = g.bid.at[m], g.ask.at[m]
            if np.isfinite(a) and a > 0:
                b = float(np.nan_to_num(b))
                if a >= b:
                    return m, b, float(a)
    return None
'''
for TAG, extra in (("as filed", ""), ("missing bid = $0", FIX)):
    ns = {"TAG": TAG.replace(" ", "_").replace("$", "").replace("=", "")}; buf = io.StringIO(); exec(compile(src + extra, "c11", "exec"), ns)
    with contextlib.redirect_stdout(buf): ns["main"]()
    print("=====", TAG)
    for ln in buf.getvalue().splitlines():
        if "ENTRY" in ln or ("TREND_CAL" in ln and any(x in ln for x in ("QUIET", "BASE_ALL", "GEX+SMV50"))) or ("CALL_ATM" in ln and "BASE_ALL" in ln and "MGD" not in ln): print(ln[:200])
