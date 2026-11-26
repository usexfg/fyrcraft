---
name: fuego-use-swaps
description: Help users review cross-chain atomic swaps, actual supported pairs, fees, lock stages, timeouts, claim and refund recovery. Use for SwapXFG, DeXFG, swap progress, failed swap or refund questions.
---

# Use atomic swaps

Read [current-protocol.md](references/current-protocol.md). Check the wallet's current pair registry and daemon capabilities for the exact chains and networks. Do not reuse the old skill's coin list as proof of support. Keep Hearth XFG/HEAT trading distinct from cross-chain swaps.

Review the actual offer: input/output assets and amounts, initiation and claim fees, external chain fees in their own asset, confirmation counts, quote height, lock deadlines and refund path. Never add fees denominated in different assets into one numeric total. A configured 1% per leg is not proof of the exact final all-in fee.

For stuck swaps, obtain non-secret status, transaction hashes, chain heights and observed error. Match the actual state to its funded outputs and timeout conditions before suggesting claim or refund. Explain external-chain visibility, counterparty liveness and backup/recovery needs; atomicity does not promise anonymity or instant recovery. Never request seed words, private keys, adaptor secrets or wallet files.

Use explicit instructions and the reviewed wallet flow before a requested funded action. Never advertise an unavailable pair or claim a live refund was sent. This plugin contains no transaction tools.

Run `python3 scripts/user_checks.py swaps` with network, quoted_height, tip_height, maximum_age_blocks, init_fee_xfg_atomic, claim_fee_xfg_atomic, external_network_fee_atomic, external_asset and refund_height. It validates heights and separates fee assets; pair support remains unverified.

Read [workflow.md](references/workflow.md). Run `python3 scripts/harness.py`.
