from pathlib import Path

cities_dir = Path("/home/gem/gem/cities")

# 1. Create SUPERSEDED.md
superseded_content = """# SUPERSEDED (12 Nov 2026)

The files `prescreen.out`, `CITY_PRESCREEN.md`, `table_b.csv`, and `table_c.csv` in `/home/gem/gem/cities/` from the first run on 11 Nov were computed on the truncated closed-event download (`/home/replay/v2/cities/events_closed/`, the 2,100 oldest events, daily markets only up to 22 March 2026). They are superseded.

Current results:
- `/home/gem/gem/cities/round2/halfhour/REPORT.md` (settlement with all routine reports)
- `/home/gem/gem/expand/REPORT.md` (station screen, 32 airports pass)
"""

superseded_file = cities_dir / "SUPERSEDED.md"
superseded_file.write_text(superseded_content, encoding="utf-8")
print(f"Created {superseded_file}")

# 2. Prepend line to CITY_PRESCREEN.md and prescreen.out
header_line = "SUPERSEDED 12 Nov 2026: computed on a truncated download, see SUPERSEDED.md\n"

for fname in ["CITY_PRESCREEN.md", "prescreen.out"]:
    p = cities_dir / fname
    text = p.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("SUPERSEDED 12 Nov 2026:"):
        new_text = header_line + text
        p.write_text(new_text, encoding="utf-8")
        print(f"Prepended header to {p}")
    else:
        print(f"{p} already has header")
