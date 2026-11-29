"""FREE cost checks only (metadata.get_cost) on the friend's account: SPX + SPXW whole chain, sample days."""
import os, sys
sys.path.insert(0, os.path.expanduser("~/mm/gex"))
import friend_db_key_v1 as fk
import databento as db
c = db.Historical(fk.load_key())
days = ["2023-04-12", "2023-10-11", "2024-04-10", "2024-10-09", "2025-04-09", "2025-10-08", "2026-04-08", "2026-10-07"]
for d in days:
    e = (__import__("pandas").Timestamp(d) + __import__("pandas").Timedelta(days=1)).strftime("%Y-%m-%d")
    out = []
    for sch in ("cbbo-1m", "statistics", "definition"):
        tot = 0.0
        for p in ("SPXW.OPT", "SPX.OPT"):
            for a in range(4):
                try:
                    tot += float(c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=[p], stype_in="parent", schema=sch, start=d, end=e)); break
                except Exception as ex:
                    print("  retry", d, sch, p, str(ex)[:40], flush=True); __import__("time").sleep(20)
        out.append(f"{sch} ${tot:.3f}")
    print(d, " | ".join(out), flush=True)
