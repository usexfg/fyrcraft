---
name: fuego-use-hearth
description: Help Fuego users understand and review Hearth XFG/HEAT quotes, limit orders, liquidity and order recovery. Use for buying or selling HEAT/XFG on Hearth, order fills, expiry, LP deposits or exchange fees.
---

# Use Hearth

Read [current-protocol.md](references/current-protocol.md). Establish wallet version, mainnet/testnet and current daemon state. Use the user's actual wallet quote and tip height; never generate a rate from the HEAT reference price. Explain input asset, expected output, minimum output, price impact, total fees and quote age in plain language.

Explain the AMM with funded limit orders and block-time execution. Partial fills and expired orders require checking remaining principal and accrued proceeds before claiming. Explain both assets required for balanced liquidity, LP exposure and the current quote's fees before an LP action. Do not promise a fill, instant liquidity, principal value or a fixed exchange price.

Use the wallet's reviewed flow for a requested trade. A request for explanation or a comparison is not authorization to trade. Require explicit instruction with concrete amounts/network before any external transaction tool. Stop if the pair, quote, network or wallet is unavailable. This plugin itself has no transaction tools.

Run `python3 scripts/user_checks.py hearth` with JSON on stdin. Require network, input_asset, output_asset, input_atomic, quoted_output_atomic, minimum_output_atomic, fee_asset, fee_atomic, quoted_height, tip_height and maximum_age_blocks. It checks the supplied data only; it does not fetch or approve a quote.

Read [workflow.md](references/workflow.md). Run `python3 scripts/harness.py` for the domain contract.
