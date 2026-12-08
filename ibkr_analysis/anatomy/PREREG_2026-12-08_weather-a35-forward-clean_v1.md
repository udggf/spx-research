# PREREG: weather a35 forward, judged clean (8 Dec 2026, 22:50 AEST, Claude; owner "Try all", review item 4) - written before any day after 7 Dec is scored

## What is judged
a35 against v2s, which is the same book except for the overnight weight (0.35 vs 0.20). The comparison uses only trades a35
made that v2s did not (matched on station, target date and bucket), from target date **8 Dec 2026** on. Read when those trades
number at least **400**, expected around mid-February 2027. The count is checked monthly; the result is not read before then.

## Scoring (fixed now)
- Results from Polymarket's own resolution only (gamma API, via the bot's `fetch_event` / `parse_event_result`), not the bot's
  METAR grading. A market still unresolved 7 days after its date counts as lost.
- A day whose high was set by a garbled report is excluded from both books: body temperature and T-group differ by 1.5 °C or
  more, or a lone jump of 5 °C or more against both neighbouring reports.
- Costs on every paper buy: 1c added to the fill price, and a fee of 2% of the stake.
- Measure: P&L per $1 staked on the a35-only trades, and the daily P&L difference a35 minus v2s, with a 95% day-bootstrap
  interval (4000 draws, seed 11).

## Bar
- **Confirmed** if the a35-only trades are positive after costs AND the a35 minus v2s interval is above zero.
- Otherwise a35's extra overnight trades are not an edge, and the weight goes back to 0.20 on paper (owner's decision).

## Reported beside (not criteria)
Win rate against the wins implied by prices; P&L without the single biggest win; by city.
