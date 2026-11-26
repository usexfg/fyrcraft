# Pair selection — 2026-10-05

Inspect lib/models/swap_models.dart, lib/bloc/dex/dex_cubit.dart and the daemon pair registry. Resolve exact paths using the project tools. The suite registry lives under src/SwapDaemon; the Rust swap daemon can have a different capability set. Listing an enum or a UI icon does not prove the deployed daemon supports a pair.

Filter on actual enabled chain/network capabilities. Keep the selected asset consistent across offer, quote, balance and recovery state. Invalidate quotes when either side or the network changes. Present missing chain services as unavailable. Do not carry forward the archived list of twelve chains as a blanket support statement.
