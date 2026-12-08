# Scaling the crypto pilot - the owner's steps (written 8 Dec 2026, for after the 14 / 15 Dec reads)

All of these are the OWNER's actions. Claude prepares them and checks the result; Claude does not run them. Not financial advice.

## Tiers
| Bankroll | Stake a trade | Vault per-order cap | Vault daily buy cap | Pilot total stop |
|---|---|---|---|---|
| now (~$72) | $3 | $3 | $75 | $30 |
| $200 | $8 | $8 | $250 | $80 |
| $500 | $20 | $20 | $600 | $200 |

The code's own ceiling is $25 an order. The edge-loss alarm counts results, not dollars: no change.

## 1. Fund the wallet
Deposit USDC so the wallet holds the new bankroll (your usual route). The pilot prints the balance at each start.

## 2. Vault caps (Termius, as root)
Replace 20 and 600 with the tier's numbers:
```
sed -i 's/^SAFE_PASSAGE_CRYPTO_MAX_STAKE_USDC=.*/SAFE_PASSAGE_CRYPTO_MAX_STAKE_USDC=20/' /etc/polymarket/ipc.env
sed -i 's/^SAFE_PASSAGE_MAX_DAILY_BUY_USDC=.*/SAFE_PASSAGE_MAX_DAILY_BUY_USDC=600/' /etc/polymarket/ipc.env
grep -E "CRYPTO_MAX_STAKE|DAILY_BUY" /etc/polymarket/ipc.env
systemctl restart polymarket-signer
```
If the first grep shows no CRYPTO_MAX_STAKE line, add it: `echo SAFE_PASSAGE_CRYPTO_MAX_STAKE_USDC=20 >> /etc/polymarket/ipc.env` (then restart).

## 3. Pilot stake and budget (as weatherbot: `su - weatherbot`)
```
sed -i 's/^CRYPTO_PILOT_STAKE_USDC=.*/CRYPTO_PILOT_STAKE_USDC=20/' ~/crypto_lab/pilot.env
sed -i 's/^CRYPTO_PILOT_TOTAL_STOP_USDC=.*/CRYPTO_PILOT_TOTAL_STOP_USDC=200/' ~/crypto_lab/pilot.env
~/crypto_lab/go_live_newrule.sh
```
Check the settings it lists, type GO; it should end with "order path: LIVE: stake $20.00 ...".

## 4. Tell Claude "done"
Claude checks: the order path line, the vault running with the new caps (first order goes through), and the first fills against the books
(at $20, XRP and the thinner coins may fill only partly; that is expected and shows in the ledger).
