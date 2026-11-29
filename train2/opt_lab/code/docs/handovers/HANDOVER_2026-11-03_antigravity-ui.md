# Handover to Antigravity: screens for the rule menu (3 November 2026)

The rule menu's core logic is built and tested (`docs/decisions/DECISION_2026-11-03_rule-menu.md`). Code works out
fixed setups, and the AI only picks one or stands aside. **Nothing on screen has changed.** This note lists the screen
work, the data each screen reads, and the exact field names. It is UI only: do not change anything under `core/`,
`agent/`, `adapters/`, or the top-level `.py` files except `lab.py` routes if a screen needs a new one. Keep the Lab
read-only, as it is today: no button may send an order, arm a night, or touch `config/prod.yaml`.

Design rules already in place: `docs/design/LAB_DESIGN_BRIEF.md` (dark terminal look, phone first, underlined tabs,
`.btn.primary`, state badges, tinted warnings). The owner reads on a phone in Brisbane; English is a second language,
so labels are short and plain.

## 1. Strategy Lab, one night: the menu's events (data ready)

`GET /api/night?day=YYYY-MM-DD&candidate=<name>` now returns a `menu` list beside `trades`, `rejected`, `notes`,
`plans` and `final`. It is empty on a night without the menu. Each row:

| field | type | meaning |
|---|---|---|
| `at` | `"HH:MM:SS"` | New York time of the event |
| `kind` | `offered`, `not_asked`, `picked`, `passed`, `unusable` | what happened |
| `setup` | string or null | the setup's id, e.g. `opening_range`, `intraday_momentum` |
| `what` | string | offered: the trade, e.g. `call_debit_spread buy 586C/sell 587C up to 0.16; Opening range … broken up at 585.6.`; not_asked: why nobody was asked; picked or passed: the AI's reason; unusable: why the answer was refused |
| `size_view` | number or null | picked only: the AI's share of code's size (0 to 1); null = all of it |

Rows are already in time order, and an offer comes before its answer.

Screen: a card "Setups tonight" under the night's trades.
- One line per row: time, then a badge, then the setup and `what`. Badge words: offered = "Offered", picked =
  "Taken", passed = "Skipped by AI", not_asked = "Not asked", unusable = "Answer refused".
- Taken is the success colour, Skipped is neutral, Answer refused is the warning tint.
- Pair each offer with its answer visually (same group), since one offer has at most one answer.
- On a phone, `what` wraps under the badge, never cut off.

## 2. Bench page: the two new kinds of candidate (no new data)

The bench lists candidates by name from the spec (`GET /api/bench`). Two new kinds may appear
(`config/bench.example.yaml`): `take-every` (rule `name: menu`: every setup taken, no AI) and `menu-picker` (an AI
with `decides: menu`). No new fields. Optional, only if it reads well: a small tag after the name, "menu" for both,
"no AI" for take-every. The tag can be worked out from the candidate's name only if the owner names them that way;
otherwise leave it out. **Do not parse the spec file in the browser.**

## 3. Today page: nothing yet

Live paper nights do not use the menu yet (the profile's `decides: menu` is off). No change.

## 4. Words to use (glossary for labels and help text)

- **Setup**: one fixed rule on the menu, with the owner's numbers (opening range break, morning momentum).
- **Offered**: the setup's condition was met; code worked out the whole trade.
- **Taken / Skipped**: the AI's answer to an offer. The AI cannot change the trade, only take or skip it.
- **Size view**: the AI's share of code's size, 0 to 1. It can only make the trade smaller.
- **Not asked**: an offer came when no new trade was possible (no new entries now, or tonight's trades used).
- Never call the AI's answer a "recommendation" or "signal"; it is a choice among setups code already found.

## 5. Not for this handover (core work, Claude's)

New setups on the menu, bench results, any change to what is offered or how a pick is checked.

## Checks before you push

- `python -m pytest -q` passes (the Lab has tests in `tests/test_lab.py` and `tests/test_menu.py`).
- `web/lab.html` works at phone width (no sideways scroll), in the dark look.
- Nothing that sends orders, arms, or reads credentials is added.
