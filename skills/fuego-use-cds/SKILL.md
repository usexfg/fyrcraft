---
name: fuego-use-cds
description: Help users review HEAT Certificates of Deposit, block-based term, maturity, withdrawal, rollover and variable returns. Use for Fuego CD savings, lock periods, CD fees, interest, APY or yield-floor questions.
---

# Use HEAT Certificates of Deposit

Read [current-protocol.md](references/current-protocol.md). Obtain the actual wallet's HEAT principal, CD creation height, term in blocks, current tip and network. Explain that a CD locks already held HEAT. Minting HEAT from XFG is a separate irreversible step and is never implicit authorization for a CD request.

Explain block-based maturity. Nominal calendar durations assume the target block interval; use the on-chain maturity height for eligibility. Check current wallet support and terms before presenting early exit, transfer or rollover as available. Preserve the local deposit secret required for recovery; never ask the user to paste it.

Explain fee-derived variable yield and the reserve-funded floor. Source describes underfunding/haircut risk; a target floor is not guaranteed interest. Show actual accrued/claimable amounts from the wallet and source, and label forecasts as forecasts with stated assumptions. Do not invent APY from a fixed 80/20 formula, lifetime compounding or old duration bonuses. Do not imply insured deposits or licensed banking status.

Show principal, lock, creation fee, maturity, renewal setting and estimated versus confirmed return before any requested wallet action. Require explicit instruction to deposit, withdraw or roll over. This plugin does not perform those actions.

Run `python3 scripts/user_checks.py cds` with network, principal_heat_atomic, creation_height, term_blocks and tip_height. It calculates maturity and remaining blocks, and returns no yield prediction.

Read [workflow.md](references/workflow.md). Run `python3 scripts/harness.py`.
