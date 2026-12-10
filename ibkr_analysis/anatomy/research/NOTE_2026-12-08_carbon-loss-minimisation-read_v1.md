# Claude's read of Carbon on loss minimisation (8 Dec 2026)

Prompt `research/PROMPT_2026-12-08_qwen-loss-minimisation_v1.md` (sent to Gemini 4 Carbon, medium, after the owner switched from Qwen; US$0.10; finished
on its own, 5,140 tokens). Answer `research/CARBON_2026-12-08_loss-minimisation.md`. Sources are long-standing and real (MacLean-Thorp-Ziemba 2010,
Baker-McHale 2013, Grossman-Zhou 1993, Busseti-Ryu-Boyd 2016, Page 1954, Wald 1945, Moustakides 1986, Thorp 2006); some links may be off (no web search).

## What it says that we can use
1. No sizing shortens losing streaks; it only shrinks the drawdown they cause. Fractional Kelly: half Kelly keeps 75% of growth and cuts the chance of
   a 50% drawdown from 50% to 12.5%; quarter Kelly keeps 44% and cuts it to under 1%. Our stake: $3 on about $70 is about 4% a bet, about a third of
   Kelly for a 59% edge bought near 0.52 - inside the range it recommends.
2. Reactive stake cuts after a drawdown HURT when the edge is steady (Busseti et al. simulations) - the same as our D3 / D4 day-stop test (a third of
   profit). They help only as a brake against an edge that has died. A better brake: Page's CUSUM on results (58% working against 50% dead), alarm
   at 2.0: about one false alarm a month at 25 bets a day; a dead edge found in about 110 - 140 bets (4.5 - 5.5 days), faster if it turns against us.
   ADDED today to the hourly check as a monitor (no change to the pilot). Live now: 16 settled, 9 won, CUSUM 0.35 (alarm 2.0).
3. A faster monitor: CUSUM on the signed size of the settled move (not just win / loss), about 35% faster. Possible later from the Chainlink ticks.
4. More coins: at correlation 0.45, spreading over 3 - 4 coins cuts drawdown about 20 - 25% at the same expected profit; beyond 4 correlated coins adds
   little unless correlation is under 0.3. Supports the DOGE / BNB / HYPE read on 15 Dec, and says to size the coins together when several trade
   in one window (our shared-window test found those windows were the best, so that sizing is not taken).

## Owner's call (not changed by Claude)
- Whether to replace the $15 daily stop with the CUSUM brake: the research and our own day-stop test both say a daily stop costs profit when the
  edge is steady; the CUSUM brake costs less and reacts to the edge itself. The total stop ($30) stays as the hard floor either way.
