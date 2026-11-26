---
name: fuego-use-heat
description: Explain HEAT and review irreversible XFG burn-to-mint or acquisition through Hearth. Use for HEAT minting, rates, supply, peg questions, XFG conversion or HEAT wallet balances.
---

# Use HEAT

Read [current-protocol.md](references/current-protocol.md). Establish the actual wallet/network version and current quote. Explain the difference between acquiring HEAT in a Hearth trade and consuming XFG to mint HEAT. Minting cannot restore the original XFG. Do not equate the legacy fixed conversion ratio, a bootstrap ratio or $1.58 with a live mint quote.

Describe the purchasing-power goal as a design target. The reference price does not establish market stability, fiat redemption, a reserve guarantee or an operating inflation adjustment. Check the current consensus and RPC path for any CPI/FCI claim. State an unavailable market rate plainly.

Before a requested mint, show XFG consumed, HEAT output, minimum output, fees, quote height and network. Require the user's explicit request for the irreversible burn with concrete parameters. A request about getting HEAT does not by itself choose burning over buying. Use the wallet's confirmed flow; this plugin never sends a transaction.

Run `python3 scripts/user_checks.py heat` with the same quote fields as Hearth. Input_asset must be XFG and output_asset HEAT. Treat the result as arithmetic/input validation, not evidence of live pricing or transaction safety.

Read [workflow.md](references/workflow.md). Run `python3 scripts/harness.py`.
