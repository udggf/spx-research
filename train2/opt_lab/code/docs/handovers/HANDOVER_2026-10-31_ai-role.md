# Handover: the role of AI in this project (brief)

## The project
An automated system for same-day-expiry (0DTE) index ETF options, run on a paper account for now. Live trading is a
separate, later decision of the owner. Nothing has traded yet.

## The AI's role
- An AI model (the "agent") may make the trading decisions: enter, exit, adjust an exit, hold or stand aside, and,
  for an entry, the direction, the structure from a short menu of defined-risk spreads and options, the strikes, the
  most to pay, and an exit plan (stop, target, time exit).
- The AI **never** sets the size, changes a limit or reaches the broker. Its answer passes, in order: a format
  check, a sense check, sizing by code, a risk gate of fixed checks (any failure refuses the entry), and only then
  the order code, which places every entry with a broker-held stop and target.
- If the AI fails repeatedly, the owner's setting decides: a fixed rule takes over, the bot stands aside, or it
  stops. A nightly spend cap limits its cost. Every prompt and answer is logged.
- No model is trained on the data. Recorded market data is used only to replay past days and compare deciders.

## How it is judged
- Fixed rules (including "never trade") are the baseline. A research bench replays past days for each decider with
  pessimistic fills and costs.
- Past days are split once into development days (for trying) and sealed days (a final test; every look is
  counted).
- Going live needs a minimum number of paper days and trades, a profit after costs, and the AI beating the rule
  baseline.

## Status
The system, the risk gate, replay and the bench are built and tested. The rules are being benchmarked now. No AI
model has been chosen or measured yet.

## Questions for a reviewer
1. Could replayed decisions see any price earlier than they would live?
2. Are the cost and fill assumptions pessimistic enough?
3. Is the sample large enough to tell skill from luck?
4. Is there any path from the AI's output to the broker that skips the risk gate?
