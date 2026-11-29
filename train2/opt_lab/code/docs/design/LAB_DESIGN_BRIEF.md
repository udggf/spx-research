# Design brief: the 0DTE Strategy Lab (for a design AI)

Paste everything below the line into the design tool. When it is done, send Claude the result (the HTML file, or a
link). Claude fits the design onto the real page (`web/lab.html`), keeping the real data and buttons, and says if
anything in the design needs data the Lab does not have.

---

## What you are designing

A one-page web app called **0DTE Strategy Lab**. It runs on one Windows laptop at `http://127.0.0.1` (never on the
internet) and shows a research and paper-trading project for SPY same-day options: the bot's own small fund, past
nights replayed, strategies compared, and buttons for the project's everyday commands. Its owner reads it on a
laptop and sometimes on a phone, and English is not their first language: short plain words, no jargon.

It is a **research tool, not a trading app.** Nothing on it can place an order.

## Hard rules (please follow every one)

1. **Use only the sample data in this brief.** Do not invent numbers, strategies, trades, win rates, P&L, prices or
   dates. If a screen needs something not listed here, leave a labelled empty slot and list it at the end as "data
   I wanted". Show a small "SAMPLE DATA" label on the mockup.
2. **No trading controls**: no Buy or Sell buttons, no order ticket, no "execute", "go live" or "pre-flight
   clearance" wording, and no account numbers anywhere.
3. **One self-contained HTML file**: inline CSS, plain JavaScript only if needed for tabs. No frameworks, no CDN, no
   web fonts or images from the internet (the Lab must work offline; use system font stacks), no build step.
4. **Every view shows its states**: loading, empty ("none yet"), error (a message in words), and warning (for
   example, a strategy stopped at the floor). Mock each one, side by side or one below another.
5. **Readable for everyone**: text contrast at least 4.5:1; buttons and tap targets at least 44 px tall; a visible
   keyboard focus; never colour alone: gains carry "+", losses "−", states carry a word.
6. **Works at 1366 px and at 390 px wide** (phone) with no sideways scrolling of the page (a wide table may scroll
   inside its own box).
7. **Numbers**: a fixed-width font with tabular figures; money as US$ with 2 decimals; times as 24-hour `HH:MM`,
   labelled "New York" or "Brisbane".
8. **Keep the four tabs and their order**: Today, Nights, Bench, Actions.

## Look

Dark, calm, "terminal" style: one deep background, flat panels with thin borders, small capital labels over large
figures, few colours. Current colours, which you may refine (keep the meanings):

| Token | Now | Means |
|---|---|---|
| background | `#090D13` | page |
| panel / raised / inset | `#0E141D` / `#141C27` / `#070A0F` | cards, hover, charts |
| border | `#1C2636`, `#2E3E56` | lines |
| text / soft / muted | `#F1F5F9` / `#CBD5E1` / `#94A3B8` | words |
| accent | `#38BDF8` | buttons, active tab, development nights |
| gain | `#34D399` | made money, passing |
| loss | `#F87171` | lost money, problems, the flatten time |
| amber | `#FBBF24` | waiting, the floor mark, your recordings |
| violet | `#A78BFA` | sealed nights |

## The page, top to bottom

**Header (every tab):** a small mark "0D", the title, one line "Tue 03 Nov 08:00 New York · Tue 03 Nov 23:00
Brisbane · preview"; two live clocks (New York, Brisbane); the four tabs. Under it, a thin green-edged strip:
"Nothing here sends an order: the Lab reads the bot's files and runs only its checking, studying and testing
commands."

### Today

1. **Session rail**: the next session as a bar from the open to the close, in four parts: before your entry window,
   your entry window, no new entries, flatten then flat; tick times under it; a white "now" mark while the session
   is open; the phase in words ("before the open", "your entry window", "closed", "next session 2026-11-03").
2. **Four cards**: the bot's fund (with a bar showing the fund against the floor, and "+32.50 above your floor of
   32.50"), tonight's limits ("45.50 / 32.50: max loss a trade / daily loss stop"; when the fund is below the floor
   this card turns red and says "no session until you start it again"), the last recorded night, nights to test on.
3. **Tonight's recording**: a state word (Not started, Starting, Waiting, Recording, Finished, Stopped: problem, Gone
   quiet, Config not ready), one sentence, whether IB Gateway answers, and five buttons: Record tonight (greyed out
   when a recorder is already recording), Every weeknight: turn on, Every weeknight: turn off, Is it on?, Last
   night's summary.
4. **Road to live**: four small tiles: paper nights "0 / 40", closed paper trades "0 / 30", profit factor "— / 1.3",
   beats the rule baseline "—".
5. **Quick actions**: four buttons.

### Nights

1. **Calendar**: one small square per weekday for a year (about 250), grouped in weeks with month labels, coloured
   either by **data** (imported development, imported sealed, your recording, no data, exchange closed) or by **one
   strategy's result** (made money, lost money, no trade, not run). Buttons to switch: "Data", then one per
   strategy. Tapping a square opens that night below. On a phone, 250 squares must stay tappable (44 px rule: think
   about it; for example a month-by-month view).
2. **One night**: title "2026-11-04 · breakout"; a line chart of SPY's price each minute from 09:30 to 16:00 with
   the entry (triangle) and exit (dot, green or red) of each trade, your entry window shaded and a dashed red line
   at your flatten time; under it a trades table (in, out, what, qty, price in, price out, why out, P&L); a
   collapsible list "N entries the gate refused" with time and reason; collapsible notes; "Night ended: …".

### Bench

1. **Chart**: the bot's fund night by night under each strategy, from the starting amount (a dashed line), one
   colour per strategy (never the gain or loss colour); buttons "Development nights" / "Sealed nights".
2. **Side by side**: a table with one row per strategy: nights, ends with, return, trades, profit factor, worst
   night, largest drop, commissions, AI bill, Sharpe, Sortino, avg win / loss. A strategy that stopped shows a red
   line under its row ("Stopped: 2026-07-03: the balance 19.50 is below your floor of 32.50 USD: stopped here"). A
   strategy not run shows "not run on these nights". Thirteen columns: design how this reads on a phone.
3. **Per strategy** (collapsible): three small tables (by weekday, by market events, by SPY's move that day), then
   every night (night, trades, P&L, commissions, net, fund after, how it ended).

### Actions

Cards, each with a title, one line of help, sometimes one input (a date "2026-10-30", or a folder name "20251101"),
and a Run button; long ones ask "This one can take an hour or more. Start it?". When something runs, a panel slides
up from the bottom: its name, the command, "running since 21:05:12…" / "finished" / "stopped (code 1)", Stop and
Hide buttons, and the output lines scrolling.

## Sample data (the only data to use)

Today:

```json
{"now_et": "Tue 03 Nov 08:00", "now_brisbane": "Tue 03 Nov 23:00", "env": "preview", "config": "complete",
 "fund": {"balance": 65.0, "start": 65.0, "since": "2026-11-02", "trades": 0, "pnl": 0.0, "commissions": 0.0,
          "max_loss": 45.5, "daily_stop": 32.5, "floor": 32.5, "usable": true},
 "last_night": {"day": "2026-10-30", "quotes": 4859405, "contracts": 63, "real_time": 4855011, "delayed": 4394,
                "kind": "recorded only"},
 "paper": {"nights": 0, "trades": 0},
 "session": {"day": "2026-11-03", "open": "09:30", "close": "16:00", "entry_start": "09:45",
             "no_new_entries": "15:00", "flatten": "15:45"},
 "bench": {"candidates": ["stand_aside", "breakout", "momentum"], "nights": {"count": 249, "first": "20251103",
           "last": "20261029"}, "split": {"development": 170, "evaluation": 79}, "trials": 0}}
```

Tonight's recording (one of the states; mock the others from the list above):

```json
{"state": "waiting", "text": "Started at 06:01 New York; waiting for your 07:30 start. If its window is still open, do not start another.",
 "record_from": "07:30", "gateway": {"port": 4002, "answering": true}, "launched": false, "busy": null}
```

Nights (three of about 250):

```json
{"candidates": ["stand_aside", "breakout", "momentum"],
 "days": [{"day": "2026-07-01", "open": true, "sources": ["imported"], "set": "development",
           "results": {"stand_aside": {"net": 0.0, "trades": 0}, "breakout": {"net": -22.80, "trades": 1},
                       "momentum": {"net": 0.0, "trades": 0}}},
          {"day": "2026-07-03", "open": false, "sources": [], "set": null, "results": {}},
          {"day": "2026-07-10", "open": true, "sources": ["imported"], "set": "evaluation", "results": {}}]}
```

One night:

```json
{"day": "2026-07-01", "source": "imported", "delayed": false, "quotes": 1890450, "options": 30, "close": "16:00",
 "spy": [["09:30", 585.59], ["09:31", 586.19], ["09:32", 586.79], "… one pair per minute to 16:00"],
 "trades": [{"opened": "10:16", "closed": "11:02", "structure": "call_debit_spread", "quantity": 1,
             "entry": "0.41", "exit": "0.20", "reason": "stop 0.205", "pnl": -22.80}],
 "rejected": [{"at": "10:15", "why": "friction_within_limit: round-trip costs 18% of the price, above your 15%"}],
 "notes": ["max loss per trade 45.50 USD, daily loss stop 32.50 USD"],
 "final": "off; clean; 1 trades, realised -21.00 USD (simulated)"}
```

Bench (a stopped strategy and a baseline):

```json
{"starting_balance": 65.0,
 "candidates": [
  {"name": "stand_aside", "rule": "stand_aside", "agent": false, "sells": [],
   "curves": {"development": {"nights": [{"day": "2025-11-03", "trades": 0, "gross": 0.0, "commissions": 0.0,
     "ai": 0.0, "net": 0.0, "balance": 65.0, "final": "no trade"}],
     "totals": {"ending_balance": 65.0, "return": 0.0, "max_drawdown_usd": 0.0, "max_drawdown": 0.0,
       "worst_night": 0.0, "trades": 0, "commissions": 0.0, "agent_cost": 0.0, "gross_wins": 0.0,
       "gross_losses": 0.0, "nights": 170},
     "stopped": "", "stats": {"sharpe": null, "sortino": null, "avg_win": null, "avg_loss": null, "payoff": null},
     "breakdown": {"weekday": [["Mon", 34, 0, 0.0]], "events": [["none", 158, 0, 0.0]],
                   "range": [["quiet", 57, 0, 0.0]], "range_cuts": [["0.62%"], ["1.15%"]]}}}},
  {"name": "breakout", "rule": "opening_range", "agent": false, "sells": [],
   "curves": {"development": {"nights": [{"day": "2025-11-03", "trades": 1, "gross": -20.0, "commissions": 2.80,
     "ai": 0.0, "net": -22.80, "balance": 42.20, "final": "stop"},
     {"day": "2025-11-04", "trades": 1, "gross": -20.0, "commissions": 2.80, "ai": 0.0, "net": -22.80,
      "balance": 19.40, "final": "stop"}],
     "totals": {"ending_balance": 19.40, "return": -0.7015, "max_drawdown_usd": 45.60, "max_drawdown": 0.7015,
       "worst_night": -22.80, "trades": 2, "commissions": 5.60, "agent_cost": 0.0, "gross_wins": 0.0,
       "gross_losses": 40.0, "nights": 2},
     "stopped": "2025-11-05: the balance 19.40 is below your floor of 32.50 USD: stopped here",
     "stats": {"sharpe": null, "sortino": null, "avg_win": null, "avg_loss": 22.80, "payoff": null},
     "breakdown": {"weekday": [["Mon", 1, 1, -22.80], ["Tue", 1, 1, -22.80]], "events": [["none", 2, 2, -45.60]],
                   "range": [["big move", 2, 2, -45.60]], "range_cuts": [["0.62%"], ["1.15%"]]}}}}]}
```

Actions (12 in all; these show every kind):

```json
[{"id": "check", "label": "Check the config and the fund", "help": "arm.py --check: every setting, the bot's fund, tonight's limits", "needs": "", "long": false},
 {"id": "study_night", "label": "Study one recorded night", "help": "night_study.py --day: spreads, costs, SPY's range", "needs": "day", "long": false},
 {"id": "check_download", "label": "Check a Databento download", "help": "check_databento.py: days, columns, flags", "needs": "folder", "long": false},
 {"id": "bench_development", "label": "Bench: run the development nights", "help": "bench.py --set development: every strategy on every development night", "needs": "", "long": true},
 {"id": "record_now", "label": "Record tonight", "help": "record.py in its own window: waits for your record_from time, records until the close; closing the Lab does not stop it", "needs": "", "long": false}]
```

A running command (the bottom panel):

```json
{"running": true, "action": "bench_development", "started": "21:05:12",
 "command": "python bench.py --spec config/bench.yaml --set development", "exit_code": null,
 "lines": ["breakout  2025-11-03  1/170  1 trades, net -22.80 -> 42.20",
           "breakout  2025-11-04  2/170  1 trades, net -22.80 -> 19.40"]}
```

## What to send back

1. The HTML file.
2. A short list: the design tokens you used (colours, sizes, spacing), and any "data I wanted".
3. Nothing else: no React, no build files, no screenshots of invented data.
