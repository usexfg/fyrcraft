---
name: fuego-research
description: Verify Fuego technical claims against current code and activation. Use for XFG, HEAT, Hearth, CDs, atomic swaps, DIGM, Paradio, architecture, privacy, audits or product explanations.
---

# Fuego research

Read [current-protocol.md](references/current-protocol.md) before numerical or protocol claims. Read the target repository's AGENTS.md and inspect the implemented path with `fuego_retrieve_context`, then `fuego_read_file`. Record file, line range, hash or commit, and observed network version. Distinguish implemented source, activated network behavior, tests, proposals, and unknowns.

Map consensus to `src/CryptoNoteCore`, RPC to `src/Rpc`, crypto to `src/crypto`, swaps to `src/SwapDaemon` and `swapxfg`, and wallet presentation to Fuego Valise. Require the actual DIGM/Paradio source for audio or catalogue claims; the archived skill is not proof of current deployment. Distinguish DIGM music from DIGM monetary references.

Reject old XFG-CD, 80/20 atomic-fee, legacy mint-ratio, and VWAP-CLOB descriptions when newer execution differs. Verify fee denomination and maturity clamping before calculations. State contradictions and implementation limits directly. Do not turn design targets into production guarantees or hide material privacy limits.

Read [workflow.md](references/workflow.md). Run `python3 scripts/harness.py --root /absolute/fuego-suite` and select the source/native gates that apply.
