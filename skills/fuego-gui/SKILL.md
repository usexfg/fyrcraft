---
name: fuego-gui
description: Implement and diagnose Fuego Valise Flutter screens, state, daemon events, settings, Hearth, HEAT, CDs, swaps and transaction presentation. Use for Valise Dart GUI changes and daemon/UI integration.
---

# Fuego Valise GUI

Read the checkout's AGENTS.md, [current-protocol.md](references/current-protocol.md), and the current Dart services before editing. Use `lib/services/daemon_manager.dart`, `lib/services/daemon_event_bus.dart`, `lib/services/fuego_rpc_service.dart`, `lib/ffi/fuego_native.dart`, and the affected screen/bloc as the authority. Resolve file locations with the source tool; do not assume old navigation paths or port values.

Read [DAEMON_EVENT_BUS.md](references/DAEMON_EVENT_BUS.md), [DEX_CHAINS.md](references/DEX_CHAINS.md), [WALLET_TX_DISPLAY.md](references/WALLET_TX_DISPLAY.md), and [HEAT_SWAP_UI.md](references/HEAT_SWAP_UI.md) only for the affected domain. These imported documents are navigation aids; recheck their claims against current code and protocol references.

Separate unavailable, stale, loading, error and confirmed data in the UI. Confirm daemon/network identity and wallet connectivity before presenting spendable amounts. Never infer supported pairs from a historical list. Preserve atomic-unit arithmetic through service boundaries and format at the presentation layer.

Show HEAT mint as irreversible XFG consumption, Hearth trading as a separate action, and CDs as HEAT principal locked until block maturity. Show quote time/height, fees, minimum output and recovery state for swaps. Use actual backend totals; remove old 80/20 APY estimates and XFG CD claims from new work.

Use fuego-ffi for ABI work. Run Flutter analysis and relevant widget/service tests. Keep existing keys and files intact. Do not surface implementation internals in normal customer navigation unless they help a decision.

Read [workflow.md](references/workflow.md). Run `python3 scripts/harness.py --root /absolute/fuego-valise`.
