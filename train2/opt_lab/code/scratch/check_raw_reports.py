from pathlib import Path

AIRPORTS_32 = [
    'RJTT', 'LFPB', 'ZSPD', 'ZBAA', 'EDDM', 'NZWN', 'EFHK', 'EHAM',
    'ZUUU', 'SBGR', 'LLBG', 'LIMC', 'LEMD', 'EPWA', 'KLAX', 'ZUCK',
    'ZHHH', 'SAEZ', 'ZGGG', 'KSEA', 'FACT', 'LTAC', 'KSFO', 'RCSS',
    'RPLL', 'VILK', 'WMKK', 'LTFM', 'OEJN', 'UUWW', 'OPKC', 'MPMG'
]
CONTROLS_5 = ['KHOU', 'KATL', 'KLGA', 'EGLC', 'KSEA']

ALL_AIRPORTS = sorted(list(set(AIRPORTS_32 + CONTROLS_5)))
print(f"Total distinct airports: {len(ALL_AIRPORTS)}")

p1 = Path("/home/gem/gem/cities/round2/halfhour/raw_all")
p2 = Path("/home/replay/v2/cities/raw")

missing = []
for icao in ALL_AIRPORTS:
    f1 = p1 / f"{icao}.csv"
    f2 = p2 / f"{icao}.csv"
    if not f1.exists() and not f2.exists():
        missing.append(icao)
    else:
        found_in = f1 if f1.exists() else f2
        print(f"[{icao}] Found at {found_in.name} ({found_in.stat().st_size} bytes)")

if missing:
    print(f"MISSING raw reports for: {missing}")
else:
    print("ALL airports have raw reports available!")
