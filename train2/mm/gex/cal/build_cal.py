"""Macro release calendar 2021-2026 for the GEX test extras. Sources (read 27 Nov 2026): BLS archive pages
bls.gov/bls/news-release/cpi.htm and empsit.htm (release-file dates, 08:30 ET), Fed fomccalendars.htm (statement 14:00 ET on the
meeting's last day; notation votes and unscheduled meetings excluded)."""
import json, re, os
CPI = "11102026,10142026,09112026,08122026,07142026,06102026,05122026,04102026,03112026,02132026,01132026,12182025,10242025,09112025,08122025,07152025,06112025,05132025,04102025,03122025,02122025,01152025,12112024,11132024,10102024,09112024,08142024,07112024,06122024,05152024,04102024,03122024,02132024,01112024,12122023,11142023,10122023,09132023,08102023,07122023,06132023,05102023,04122023,03142023,02142023,01122023,12132022,11102022,10132022,09132022,08102022,07132022,06102022,05112022,04122022,03102022,02102022,01122022,12102021,11102021,10132021,09142021,08112021,07132021,06102021,05122021,04132021,03102021,02102021,01132021"
NFP = "11062026,10022026,09042026,08072026,07022026,06052026,05082026,04032026,03062026,02112026,01092026,12162025,11202025,09052025,08012025,07032025,06062025,05022025,04042025,03072025,02072025,01102025,12062024,11012024,10042024,09062024,08022024,07052024,06072024,05032024,04052024,03082024,02022024,01052024,12082023,11032023,10062023,09012023,08042023,07072023,06022023,05052023,04072023,03102023,02032023,01062023,12022022,11042022,10072022,09022022,08052022,07082022,06032022,05062022,04012022,03042022,02042022,01072022,12032021,11052021,10082021,09032021,08062021,07022021,06042021,05072021,04022021,03052021,02052021,01082021"
ev = []
for kind, s in (("CPI", CPI), ("NFP", NFP)):
    for d in s.split(","):
        ev.append(dict(date=f"{d[4:]}-{d[:2]}-{d[2:4]}", time_et="08:30", kind=kind, source=f"bls.gov/bls/news-release/{'cpi' if kind == 'CPI' else 'empsit'}.htm"))
MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
h = open(os.path.expanduser("~/mm/gex/cal/fomccalendars.htm"), encoding="utf-8").read(); parts = re.split(r"(\d{4}) FOMC Meetings", h)
for i in range(1, len(parts), 2):
    y = int(parts[i])
    for mo, dt in re.findall(r"fomc-meeting__month[^>]*>\s*<strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>([^<]+)<", parts[i + 1], re.S):
        mo, dt = mo.strip(), dt.strip()
        if "notation" in dt.lower() or "unscheduled" in dt.lower() or "-" not in dt:
            continue
        last = int(re.sub(r"\D", "", dt.split("-")[1])); m = [v for k, v in MON.items() if k.startswith(mo.split("/")[-1])][0]
        ev.append(dict(date=f"{y}-{m:02d}-{last:02d}", time_et="14:00", kind="FOMC", source="federalreserve.gov/monetarypolicy/fomccalendars.htm"))
ev.sort(key=lambda e: e["date"]); json.dump(ev, open(os.path.expanduser("~/mm/gex/cal/macro_2021_2026.json"), "w"), indent=0)
from collections import Counter; print(len(ev), Counter((e["date"][:4], e["kind"]) for e in ev))
print([e["date"] for e in ev if e["kind"] == "FOMC" and e["date"] >= "2023"][:10])
