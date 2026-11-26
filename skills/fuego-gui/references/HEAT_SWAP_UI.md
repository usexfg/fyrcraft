# HEAT, Hearth and CD UI — 2026-10-05

Read current-protocol.md and actual quote/transaction construction code. Present XFG burn-to-mint and Hearth XFG/HEAT trading as separate reviewed flows. Show input, output, minimum output, quote height, total fees and irreversible burn status. Use the live quote; the HEAT reference price and historical conversion ratios are not rates.

Hearth uses an AMM with funded limit orders. The configured taker fee is 100 bps with a 70/30 CD/maker allocation. Do not add a historical 0.3% LP charge without current execution evidence. Distinguish displayed depth from committed orders and executable output. Balanced LP operations need both assets and expose price/liquidity risk.

CDs lock HEAT; principal, term, maturity and renewal come from current backend state. Show variable yield and reserve-floor limits. Atomic-swap fee distribution is 69/11/20; actual leg and chain fees come from the quote. Do not reuse old 80/20 APY estimates or XFG CD terms.
