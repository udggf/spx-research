Do not read the verdict yet. Line numbers refer to `rx_exit_train2_v1.py`.

## BLOCKING

- **L27–28 — the fast-break rule uses 10 bodies, not the preregistered 20.**  
  Example: on the 11th bar of a day, a 0.40 candle against the position with ten prior bodies averaging 0.10 can fire; the written rule requires the 20-bar baseline. This changes B’s exits.  
  **Fix:** implement the exact 20-preceding-bar baseline; for a day-local interpretation, require `b >= 20` and 20 usable bodies rather than `>= 10`.

- **L56 — the loss cap silently uses only the last 15 option minutes.**  
  `V.last_print(...)` defaults to `back=15`. Example: entry is $2.00 and the most recent price proxy is $0.80 from 30 minutes before the decision, with no prints since. The written cap exits; this code gets `None` and continues holding.  
  **Fix:** search back to the entry bar/day start for the genuinely last print before each decision, or explicitly pass sufficient `back`.

- **L60–63, L72 — the look-ahead check does not establish 300 valid cases.**  
  Each sampled exit tests up to four `jj` values and counts each as a case, but prices are truncated only after `j`. Thus, for `jj < j`, prices after that decision remain present; only `jj == j` is a fully valid test. Seventy-five four-bar samples can therefore be reported as 300 cases. The count can also undershoot or overshoot 300, and only `la_bad == 0` is asserted.  
  **Fix:** sample decisions until exactly 300 valid cases; for each, truncate after that decision and compare only that decision’s sign. Require `la_cases == 300 and la_bad == 0` before producing results.

- **L42, L80–93 — failure of the required `mv_c` check does not block the verdict.**  
  Example: an SPY column-alignment error can make `mv_bad` large, yet the script still writes `B_better` and the result JSON; the mismatch is merely printed.  
  **Fix:** assert `mv_bad == 0` before writing any result/verdict.

## MINOR

- **L52, L66 — C misses reversal signs after 15:55 when A exits later.**  
  Example: A is at 15:58, no sign occurs through 15:55, and a sign occurs at 15:56. Plan C exits at 15:56; code stops scanning at 955 and falls back to `cm = xm`, exiting at 15:58.  
  **Fix:** scan C independently through A’s exit; apply the 15:55 limit only to B.

- **L81 — “how often the sign fires” is not separately reported.**  
  `b_reason_share["reversal"]` is only the share whose recorded B exit reason is reversal. A sign coinciding with a cap, for example, is labelled `"cap"` and disappears from that measure.  
  **Fix:** track a separate `sign_seen` flag over a stated evaluation window and report its rate alongside exit reasons.

- **L65 — late entries can violate B’s 15:55 latest exit.**  
  Example: `em == 955` makes the loop empty and the fallback chooses `bm == 956`.  
  **Fix:** assert that eligible trades have `em < LAST_M`, or handle late entries explicitly rather than assigning `em + 1`.