# Specification for the next design: what it is scored on, the exits, data hygiene, the entry bar

**Status:** on paper. Claude, 2 Dec 2026, about 22:05 AEST (train2 clock). Plan items 1, 2 and 3 of `PLAN_2026-12-02_next-design-mitigations_v1.md`. Nothing here is fitted or run. Antigravity audits it; the owner says go before anything is built.
**Rules in force:** no fitting; both reserved years (2021; 2 Dec 2025 to 2 Dec 2026) excluded from everything; numbers below that come from data are to be taken from the allowed training rows only (Dec 2018 to 22 Dec 2020; 10 Jan 2022 to 19 Nov 2025).

## 0. The owner's decision on the scalp exit (2 Dec 2026)
"It is allowed. Quick scalp might exist for a sudden rebound or drop within a minute, from low to high or vice versa, and quick exits."
**How this specification reads it (for him to correct):** the scalp stays, as a trade of its own for one situation: price snaps off an extreme within a minute or a few, he takes the snap and is out quickly. It is NOT the default way out of any trade that happens to be entered at the edge of the band, which is what the old exit code made it.

## 1. What went wrong, in one paragraph (from the autopsy and Antigravity's audit)
The old "quick target" exit left as soon as the 5-minute band was stretched 0.85 in the trade's favour with a profit of 0.30 of a 15-minute range and a stalling bar. A trade entered at the band's edge had that way out armed from the first bar, with a stop far away (below the 15-bar low, two closes through). Outcome: many small wins, a few large losses, mean about zero. The fitting loss (Huber, width 75 cents) counted a 150-cent loss and a 450-cent loss the same, so the model saw that shape as profitable (+33 where the true mean was -7). The exit made the trap; the loss hid it.

## 2. Item 1a. The exits
Four named exit styles for each side (eight actions, was six):

| Style | What it is | Change from the old code |
|---|---|---|
| **Scalp** | The owner's quick trade on a sudden snap | New, split out of "quick target". Rules below |
| **Target** | Take profit at about one 15-minute range (0.75 to 1.50 of it, as now), stop under the 15-bar extreme, the 20-minute "going nowhere" rule | The 0.85 band shortcut is REMOVED from it |
| **Midline hold** | As now | Unchanged |
| **Runner** | As now | Unchanged |

**Scalp rules (requirements; Antigravity proposes the code and the diff):**
1. **A target and a stop of the same order.** Take profit at 0.30 of a 15-minute range (the size the old shortcut took). Stop no further away than 1.5 times that, measured from entry, on a close. This is the fix: a small win may no longer sit beside a loss five times its size.
2. **A clock.** Out at the close of the 10th minute if neither was hit. A scalp that is held is not a scalp.
3. **No hard-coded situation.** The scalp is available at every decision. Whether it is worth taking after a sudden snap, and only then, is for the model to learn from the outcomes; a rule written by hand ("only when the band is at 0.85") is how the trap was built.
4. **Outcomes do not look ahead.** The frozen-future test passes for all eight actions (Antigravity).
- The three numbers (0.30, 1.5, 10 minutes) are stated here before any outcome is computed and are not tuned. If the owner's own numbers differ, his replace them before the dataset is built, not after.

## 3. Item 1b. What the model is scored on
1. **The target is the real outcome in cents.** No floor at -150. No transformation that treats a large loss as a small one.
2. **Extreme values:** rows judged bad prints by Antigravity's task T1 are removed. Real moves stay. After that, outcomes are capped symmetrically at the 0.5% and 99.5% points of the allowed training rows (one absolute bound, the same on both sides, computed once and written down). Symmetric is the point: a cap on losses only is a built-in answer.
3. **The loss is squared error.** It fits the mean, and the mean is the money. If a robust loss is ever wanted, it must first pass check A below; Huber with a width of 75 does not.
4. **The model is chosen on the mean cents of the trades it takes**, reported with the average winner, the average loser and the break-even win rate. Win rate alone is never a criterion.

**The "no built-in answer" checks, done on the outcomes before any fit:**
- **A. Location.** For each action, the constant that minimises the chosen loss must be within 3 cents of the plain mean of that action's outcomes. (Under Huber 75 the old payoff of 67% at +70 and 33% at -162 gave +33 against a mean of -7: a failure of 40 cents.)
- **B. The sum of the two sides.** For each exit style, the mean outcome of the call action plus the mean outcome of the put action over all rows must be zero within its day-clustered error. Any exit rule applied to both sides of the same moments cannot make money on average; if the scored target says it does, the answer is built in.
- **C. By band position.** The same sum, in ten bands of the 5-minute band position. This is where the old trap lived (the edge of the band). Each band must be zero within its error.
- **D. Win rate against mean.** For each action and band, the win rate and the mean are printed side by side. A cell with a win rate above 60% and a mean at or below zero is listed by name in the design plan, so nobody mistakes it for an edge later.
- A, B and C are pass / fail. A failure stops the build until the target or the exit is fixed.

## 4. Item 2. Data and day-memory hygiene
1. **Duplicate inputs removed:** the second copy of "price against the 5-minute band" and of the 30-minute band (Antigravity's indices 64 and 66). 68 inputs.
2. **Day-level inputs** (prior-day VIX, its 5-day change, the opening gap, the daily RSI) are constant for all of a day's rows and gave the old tree a way to single out days. They become coarse: three bands each, the two boundaries being the terciles of the allowed training rows, computed once. A model can still learn "calm market" against "nervous market"; it can no longer learn "the 14th of March".
3. **A leaf must cover many days.** After any fit, every leaf is audited for the number of distinct dates among its training rows; the minimum is 30. The fitting minimum of rows per leaf starts at 1,500 (four symbols times 72 decisions is 288 rows a day, so 200 rows could be one day). If the audit finds a leaf under 30 days the row minimum is raised and the fit repeated. This is a structural rule, never tuned on results.
4. **Extreme rows** as Antigravity's T1 finds them; **the 5-minute band across the overnight gap** as its T3c recommends. Both are data decisions taken before the dataset is built.

## 5. Item 3. The entry bar, fixed in advance
The old bar was one of four candidates and was picked on a t of 0.75. The next design has one, written here:
1. **Score = the predicted cents of the best of the eight actions**, the average over the seeds. (The old "70% of seeds agree" rule is dropped: the seeds agreed 99.6% of the time, so it did nothing.)
2. **Enter when both hold:** the score is in the top 2% of the scores of the previous 60 scored days (about 1.4 entries a day at 72 decisions a day), and the score is above the cost of the trade (5.7 cents). The second condition has a meaning now because the target is real cents.
3. **One position at a time. No daily cap and no gap** (the owner's rule).
4. No other rate is tried. If the design is later judged to trade too little to reach the goal, that is a new design with its own plan, not a retune of this one.

## 6. What is not in this specification
- The model family and its settings: the design plan, after items 1 to 5 are addressed.
- The owner's reads: Batches A, B and C found none that works alone (29 checks, chance level). None goes in as proven information. "Hourly candle turning up" and "stay in when the short frames are stretched your way and the daily is low" are the two worth a place as ordinary inputs.
- The reads of the two reserved years and their bar: plan item 5, a document of its own.

## 7. For Antigravity
- T3(b) is decided by the owner: split the scalp out as its own named exit (section 2), and remove the shortcut from the target exit. Give the diff against a copy of the prep.
- Audit sections 2 to 5: is anything here still a built-in answer? Is check B sound for exits that depend on the side (stops under lows against above highs)? Is 1,500 rows and 30 days the right structural floor, given T2?
