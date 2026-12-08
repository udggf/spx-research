# NOTE: weather paper grading, checked against Polymarket and a proposed fix (8 Dec 2026, Claude; owner "Try all", review item 1)

## What was checked (`weather_official_regrade_v1.py`, VPS, read-only on a snapshot)
- Every paper book's settled trades, 6 Nov - 7 Dec, compared with Polymarket's own results (217 station-days fetched with the
  bot's own `fetch_event` / `parse_event_result`; saved on the VPS at /tmp/official_results_20261208.csv).
- **No trade is graded differently** where Polymarket has resolved. The only gap: Chicago 6 Dec, still unresolved (YES at 0.4c on
  "62°F or higher"), which the bot graded as a win off one garbled METAR (KORD 061551Z: body 10/09, T-group T0200 = 20.0 °C,
  pressure A5959). Counting it as lost:

| Book | Bot's grading | Polymarket's | | Book | Bot's grading | Polymarket's |
|---|---|---|---|---|---|---|
| v2a35 | +284.38 | **+165.67** | | v2g | +121.33 | +2.74 |
| v1 (main) | +17.84 | +17.79 | | v2ifs | +100.50 | -17.98 |
| v2f | +50.98 | +10.93 | | v2s | +81.90 | -36.50 |
| v2r | +82.67 | -35.89 | | v2h | +81.25 | -37.22 |
| v2w3 | +90.11 | -28.55 | | v2fav | +20.78 | -97.79 |
| v2w | +20.05 | -98.49 | | v2 | -11.86 | -130.23 |

- METAR scan, all stations since 1 Nov (26,375 reports): 2 garbled or lone-jump reports; only the Chicago one set a day's high.

## Proposed fix in the weather bot (NOT applied; the owner's decision, and the bot restart needs root)
1. Keep Polymarket's results current: run `cli.py audit-settlements --days 3` once a day (the table stopped at 5 Nov), and in
   paper settlement prefer `polymarket_event_results.winning_label` when the event is resolved; METAR grading only until then.
2. Garbled-report guard: when a report's body temperature and its T-group differ by 1.5 °C or more, use the body value (or drop
   the report) for `daily_station_truth` and the running high. This one also touches live and paper decisions (the running high
   feeds the nowcast and the salvage exit), so it needs the weather project's own replay check before it goes in.
