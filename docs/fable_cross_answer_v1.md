**1. Worth one cheap diagnostic, with a low prior (about 20%)**

Two windows are anecdote, and three similar filters have already failed. The reason to look at all is that E2 is your only signal with a demonstrated edge over the market, and coins co-move. Use E2's probabilities directly, not the trades it happened to place:

- A = mean over all coins of E2's logit(p_up) at the open, signed to w15's side.
- "Opposed" means A ≤ -0.12, about 3 points against. The threshold is fixed now.
- On the ~300 spent dip fills, continue only if opposed minus aligned is ≤ -4c with the same sign on all three days.
- Then log A with every live w15 decision without filtering, and judge on 19-25 Dec.

**2. Yes: a shared risk budget with E2 first**

- **Correlated exposure.** E2 can already put up to $36 on six correlated coins in one window, and three DOWNs are effectively one bet.
- **Per-window cap.** Limit total money at risk across both bots to about 30% of the wallet ($15-18). E2 fills first; w15 trades only if headroom remains. With the 5-share minimum that means skip, not shrink.
- **E2 concentration.** With three or more same-direction E2 positions, use the minimum stake on each.
- **Combined daily stop.** Stop both bots at a loss of about 25% of the wallet. w15's $120/day cap means nothing against a $50 wallet.

**3. Unhandled hazards**

- **Cash starvation.** w15 positions and unredeemed winnings lock USDC, so E2's orders at t0 - 4.75 s can be rejected for insufficient balance. Reserve E2's maximum need in a shared ledger and auto-redeem promptly.
- **Shared on-chain nonce.** Redemptions or approvals from two processes can collide. Use one redeemer.
- **Shared rate limits.** A w15 burst should not be able to delay E2's order.
- **Attribution.** Tag every order by bot. The markout stop, the fill model and P&L need separate ledgers.
- **Judge mismatch.** The live E2 guard removes windows the simulator still trades. Apply the same guard in the 19 Dec simulation or live and simulated numbers will not compare.