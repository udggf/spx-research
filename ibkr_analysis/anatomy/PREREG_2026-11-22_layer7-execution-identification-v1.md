# Layer 7 execution - identification (written 22 Nov 2026 BEFORE running; owner "go")
Signal sets S1 (owner's rule) and S2 (pooled passing 15m reversals) as PREREG_2026-11-22_layer5-8-identification-v1.md.
Data: SPY 1-minute (no quotes).

## L7-1 passive limit at the signal close
- Buy limit at the signal close for a long; sell limit for a short.
- Filled if a later 1-minute low trades at least $0.01 THROUGH the limit (Davey's penetration rule; high for a sell), within 5 and
  within 15 minutes.
- Claims:
  - (a) the limit usually fills: reported, no gate;
  - (b) ADVERSE SELECTION (microstructure claim): filled limit trades are losers at 90 minutes MORE often than all signals.
- Gate on (b) only:
  - z >= 2 in both halves;
  - >= 75% of years.
- PASS means "limit fills are adversely selected": the bot should cross the spread (market / marketable limit).

## L7-2 one-minute delay
- side x (next minute open - signal close) in bp, mean and median per half.
- Measurement only; no claim to gate.

## L7-3 owner's real execution (IBKR record; aggregates only, never ids)
Measurement only, the input for the cost model:
- commission per contract by market (SPX, K200, N225M, SPY options), per order type;
- share of LMT vs MKT;
- median order-to-fill seconds (orderTime vs dateTime).
