# INFO 7 Dec 2026 (written before the run): goal case, Trading Model V1 with and without the exhaustion close, $5,000 start, 2022-05 to 2025-11

Not a test: every day used was seen before (F1 cycle 29, setup 1 overnight-call test, ECR tonight); the setup 1 10:30 exit was chosen after the fact. It answers one
question for the owner's ECR decision: on those days, what would compounding at a fixed share of the account have done, and is the $50k goal in reach.
- Days: F1 = `~/dipq/plan.json` SPY days; setup 1 = `setup1_call_result_v1.json` signal days; ECR = `ecr_result_v1.json` trade days; 2 May 2022 - 18 Nov 2025.
- One trade a day, SPX call expiring the next session, 16:01 ask, `cycle38_exit_time_v1.one` (same pricing as every test): setup 1 day -> sold 10:30 next day;
  else F1 day -> 15:55; else ECR day -> 09:36 (its earliest exit; 15:55 shown beside it). A missing exit bid counts as 0 (loss of the premium).
- Equity: $5,000; each trade risks a fixed share f of current equity (10% = Model V1's cap; 20%, 30%, 50% shown as information, 50% = the owner's ceiling);
  trades in date order (no two overlap: each exits by 15:55 the next session before the next 16:01 entry). Reported: end equity, each year's multiple, the worst
  peak-to-trough drop, for V1 alone and V1 + ECR.
