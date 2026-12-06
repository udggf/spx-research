# INFO 7 Dec 2026 (written before the run): goal case, Trading Model V1 with and without the exhaustion close, $5,000 start, 2022-05 to 2025-11

Not a test: every day used was seen before (F1 cycle 29, setup 1 overnight-call test, ECR tonight); the setup 1 10:30 exit was chosen after the fact. It answers one
question for the owner's ECR decision: on those days, what would compounding at a fixed share of the account have done, and is the $50k goal in reach.
- Days: F1 = `~/dipq/plan.json` SPY days; setup 1 = `setup1_call_result_v1.json` signal days; ECR = `ecr_result_v1.json` trade days; 2 May 2022 - 18 Nov 2025.
- One trade a day, SPX call expiring the next session, 16:01 ask, `cycle38_exit_time_v1.one` (same pricing as every test): setup 1 day -> sold 10:30 next day;
  else F1 day -> 15:55; else ECR day -> 09:36 (its earliest exit; 15:55 shown beside it). A missing exit bid counts as 0 (loss of the premium).
- Equity: $5,000; each trade risks a fixed share f of current equity (10% = Model V1's cap; 20%, 30%, 50% shown as information, 50% = the owner's ceiling);
  trades in date order (no two overlap: each exits by 15:55 the next session before the next 16:01 entry). Reported: end equity, each year's multiple, the worst
  peak-to-trough drop, for V1 alone and V1 + ECR.

## Amendment 1 (reviewer, before the run)
- Missing exit bids counted only for the exit used; union days dropped (half day, session gap) counted.
- The ECR day list is ECR's own one-trade-at-a-time list (signals while an earlier ECR SPY trade was open are not in it), so ECR's count here is a little low.
- Fractional contracts are assumed: one SPX call (about $1,500-4,000) is more than 10% of $5,000. In practice the SPY contract (1/10 size; Model V1 says "use the SPY
  contract") or XSP would be used; percentage returns are taken as equal (stated, not measured here). 2022 (from May) and 2025 (to 18 Nov) are part years.

## RESULT (7 Dec 2026, `gcv_result_v1.json`; information on seen days, NOT a test)
- 90 trade days 2 May 2022 - 18 Nov 2025 (3.55 years): setup 1 17 (+48.3% a trade at 10:30), F1 41 (+50.0% at 15:55), ECR-only 32 (+28.8% at 09:36; +62.6% at
  15:55). 1 day without an entry quote, no missing exit bid, no day dropped.
- 10% a trade (Model V1's cap): V1 alone $5,000 -> $45,409 (worst drop -32%; years x1.09 part 2022, x2.73, x1.76, x1.73 part 2025);
  V1 + ECR (09:36) -> $106,909 (worst drop -33%; x1.09, x4.14, x2.36, x2.00); V1 + ECR held to 15:55 -> $235,922 (-37%).
- 20%: V1 + ECR (09:36) -> $721,510 but worst drop -57%; 30%: -75%; 50%: -95% (the ceiling ruins it: 2022 alone x0.35).
- Reading: on these (already seen, partly hand-picked) days, adding ECR roughly doubles the 10% path with no larger drawdown; ten times a year ($5k -> $50k) appeared
  only in 2023 and only at 20%+, with drops near 60%. At 10% the record shows about x2 - x2.4 a year in 2024-25. Forward records decide; nothing here is a measurement
  of the future.

## Amendment 2 (7 Dec 2026, written before the pull and before any SPY-contract number): the same days in the SPY contract, whole contracts
- Owner, 7 Dec 2026: yes to the Databento pull at the quoted US$0.043 (86 of 91 days; 5 days in 2022 have no SPY expiry the next session: no SPY trade those days).
  Hard cap in the script US$0.05, own ledger `~/mm/in/gcq_spy/spend.json`, every request cost-checked and reserved before it is sent.
- Pull per day d (next session X): SPY calls and puts expiring X, strikes round(close) +-18, d 15:55-16:04; SPY calls +-5 on X 09:36-12:04 and 15:55-15:59. cbbo-1m.
- Entry: at-the-money strike by put-call parity at the first stamp 16:01-16:03 with a valid call and put (the recorder's `atm`), call ask. Exit bid: the first row
  at the exit stamp or within 3 minutes after it with a finite bid > 0, else 0 (counted). Exits by part as above (setup 1 10:30, F1 15:55, ECR 09:36; ECR 15:55 beside).
  If the entry strike is outside the +-5 exit pull, the trade is dropped and counted.
- Commission $1.40 a contract round trip (Model V1's figure). Whole contracts: n = floor(f x equity / (ask x 100)); n = 0 -> no trade (counted). Fractional shown
  beside it for comparison with the SPX figures. Start $5,000; f = 10%, 20%, 30%, 50%.
- Still information on seen days, not a test.

## Amendment 3 (reviewer, before the pull)
- Pull: each paid reply is written to a `.dbn` file first and converted from disk (a crash never pays twice); atomic parquet write; one pull at a time (lock);
  a symbology error stops the run unless it is the day's first (entry) request, which means no SPY expiry the next session.
- Price: the entry strike must be at the money for real (call mid within $1 of put mid at the entry stamp, else dropped and counted); days with no SPY expiry
  counted apart from missing files; zero exit bids counted for the ECR 15:55 form too. The SPY run has fewer days than the SPX run: not like for like (stated).
- The exit-bid rule here (first row with a valid bid within 3 minutes) is slightly kinder than the SPX module's; stated.

## RESULT 2 (7 Dec 2026, `gcq_result_v1.json`): the SPY contract, whole contracts (information on seen days, NOT a test)
- Pull: 258 requests, US$0.042574 spent (quote $0.043, cap $0.05). 86 of 91 days priced; 5 days in 2022 had no SPY expiry the next session (11 May, 13 Jun,
  26 Sep, 10 Oct, 12 Oct: 4 F1 days and 1 other), nothing else dropped. Median call price $204 a contract. 3 exit bids were zero on the exit used.
- Per part, SPY contract after $1.40 commission: setup 1 (17, sold 10:30) +45.9% a trade, 76% winners; F1 (37, sold 15:55) +57.2%, 49% winners; exhaustion close
  only (32, sold 09:36) +28.4%, 66% winners (+53.9% held to 15:55). These agree with the SPX figures (+48.3%, +50.0%, +28.8%).
- $5,000, 10% a trade, whole contracts: parts 1 + 2 alone -> $40,124 (worst drop -29%); all three parts -> $99,577 (worst drop -28%; years x1.30 part 2022,
  x3.68 2023, x2.15 2024, x1.94 part 2025); with part 3 held to 15:55 -> $182,923 (-34%). No trade was skipped for size (a $204 contract fits 10% of $5k).
- 20% a trade: all three parts -> $898,678, worst drop -52%; 30%: -71%; 50%: -93%.
- Not like for like with the SPX run (86 days against 90; the 2022 part year differs for that reason). Reading unchanged: on seen days about x2 a year at 10% in
  2024-25, x10 a year only in 2023 at 20%+ with drops over 50%. The SPY contract reproduces the SPX percentages, so the fractional-contract assumption did not flatter.
