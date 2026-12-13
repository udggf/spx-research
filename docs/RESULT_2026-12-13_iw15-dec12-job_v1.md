# RESULT - scheduled 12 Dec job (ran 13 Dec 03:15 UTC; logs train2 iw15/imp7_dec12_v1.log, imp_markout_v1.log, imp_live_vs_sim_v1.log, imp_w15_shadow_v1.log; GitHub iw15-results)

1. Dip rule on 12 Dec recordings (PREREG imp7-dec12-check): dip +2.79c (192 fills, 69.8% at 0.666) vs cell A +2.01c (282) -> SUPPORTED by the pre-set reading.
   Three clean sets pooled: dip +4.58c on 276 fills; cell A +3.04c on 443. One day = +-6-8c noise (stated).
2. imp9 early window (report only after amendment 1): early s<=300 -1.18c (104) vs late +7.47c (88). Opposite to the PMData days (+7.8 vs -1.2). No support for an early-only rule.
3. imp8 flow split: 176 of 192 dips were requotes (+1.95c), 1 flow-driven. The split cannot be tested with this definition; dropped.
4. Late take-profit: at 2-5 min before the end bids >= 0.95 won 97-100% (selling loses). At 60 s: 0.95-0.97 won 92.6% (27 cases, selling +3.6c), 0.97-0.98 87.5% (16, +10.4c);
   11 Dec showed the same band at 60 s (1 loser of 6). Below the 30-case rule on each day -> not actionable; the 60 s / 0.95-0.98 cell is the one to recheck on the judge days (descriptive).
5. 5-minute reversal check: 12 Dec 117 tokens at 0.65-0.85 with 5 min left: priced 0.760, won 0.769. 11 Dec: priced 0.749, won 0.844. -> priced fairly; live 12 Dec losses = ordinary late risk.
6. Markout (stop monitor): 75 live fills, mean 10 s markout -1.20c (se 0.61) -> above the -1.5c stop; XRP -2.79c, BTC -0.97, SOL -0.97, ETH +0.34.
7. Live fills vs recordings (107 matched orders): simulator says "filled" for 92, live filled only 73 of those (79%); overall live fill 75 of 107 (70%).
   By PREREG imp4 (fill rate < 80%): THE SIMULATOR IS OPTIMISTIC ON FILLS. Price paid vs recorded ask: -0.15c (no slippage when filled).
   The owner's 13 Dec tally: 18 unfilled live orders, 13 would have won -> the missed fills are the better trades (adverse selection on fills).
8. Live vs simulator, one-to-one (12 Dec from 02:45 UTC): 156 entries in both (same side 98%), live-only 5, **sim-only 37 earning +11.85c a share**.
   Live entered on average 14.8 s LATER than the simulator in the same market (cause not yet found: live retries after "too late"/refusals, or the dip state needing two valid seconds).
   Sim-only entries include signals blocked by the $120 cap and by the owner's HALT (11 paused signals: 9 won, paper +$7.47).
Reading: the rule's paper edge held on 12 Dec (+2.8c); live fell short because (a) ~21-30% of orders did not fill and those were winners, (b) cap/HALT removed ~37 entries
that were strongly positive, (c) entries came ~15 s later than the simulator's. These are execution gaps, not a signal fault.
State on the VPS 13 Dec 22:27 UTC (read-only check): w15 v1.5 live, A_HI_COIN = {XRP: 0, SOL: 0} (BTC + ETH only), cap $400; no HALT files; wallet cash $100.07.
