---
name: fuego-add-swap-evm-chain
description: Add or verify native-asset EVM atomic-swap chain compatibility across Fuego's catalog, shared adapter, configuration, timelocks, oracle, dashboard, CLI, and wallet. Use for new EVM swap pairs, generic EVM batch onboarding, or EVM chain readiness checks; ERC-20 and non-EVM integrations need separate designs.
---

# Fuego Add Swap EVM Chain

Deliver an executable EVM chain integration, not a wallet icon or an orderbook ID. Prefer the existing catalog-driven `EthChainClient`; create specialized code only for a demonstrated incompatibility.

## Scope and required reading

Follow the selected repository's `AGENTS.md` and `okoc`. Use this skill for native-coin EVM swaps. A network's EVM endpoint does not make its governance token an ERC-20 swap implementation. Do not fold HEAT/CD accounting, key ownership, PQ research, dashboard redesign, TUI removal, or unrelated repairs into chain onboarding; record discovered bugs and explain any affected acceptance gate.

Read [the onboarding checklist](references/evm-onboarding-checklist.md) before implementation. Read [compatibility notes](references/compatibility-notes.md) when using `keyderiv`, updating the wallet's suite pin, or inheriting existing integration/test claims. Those notes are dated observations, not permanent assumptions.

## Establish the actual baseline

- Resolve the native swap root first. From the wallet checkout it is `fuego-suite/`; otherwise use the explicitly selected swap repository. All checklist `src/...` and `dashboard/...` paths are relative to that native root, not the Flutter root.
- Record the swap repository's branch/SHA, dirty paths, wallet branch/SHA, and `fuego-suite` pin. Preserve other work. Compare branches against their merge base; do not treat a branch missing later master integration as a revert to apply.
- Find the active `SwapPairCatalog.h`, `SwapTypes.h`, config loader, client registration, RPC catalog, and consumers. The catalog-driven baseline derives pair IDs and metadata from `SwapPairCatalog.h`; older branches do not. Do not graft a new descriptor onto an older branch and call it integrated. Report the missing prerequisite and use an already authorized integration path.
- Derive counts and capabilities from source and live readiness. Do not copy old pair counts, line numbers, registry addresses, chain IDs, or test totals from this skill or a staging README.
- `fuegod` handles the XFG side and offer relay. The separately configured `xfg-swapd` handles the EVM lock/verify/claim/refund. Wallet visibility and embedded-daemon RPC success do not establish EVM execution.

## Onboarding workflow

1. Resolve the exact mainnet/testnet and native settlement asset from the chain's official documentation and RPC. Verify chain ID, decimals, transaction envelope, fee model, block-time bounds, finality, RPC methods, and HTLC execution. Classify it as generic-adapter compatible, specialized, or unresolved. Do not guess an ambiguous chain name.
2. Reuse an existing descriptor/config key if present. Otherwise append the next contiguous `uint8_t` pair ID in descriptor order in `SwapPairCatalog.h`; lookup indexes the array by ID, so gaps are invalid. Never renumber or reuse IDs. Supply every descriptor field. Keep unsupported envelopes or asset semantics staged. `ACTIVE`/`ADAPTER` describes implementation, not proof of a production deployment.
3. Use the `evm_chains` config map and shared `EthRpcClient`/`EthChainClient` for compatible chains. Do not add another subclass, flat-field cluster, or copied client solely to change a chain ID. Validate the exact loader schema, signer identity, per-network registry, RPC chain ID, runtime code/ABI, and fee headroom. Document deploy/sign/funding prerequisites; obtain authorization before any deployment or funded broadcast.
4. Verify exact uint256 amounts, signed negotiation, chain-specific timelocks/finality, lock semantics, independent claim observation, and restart/reorg recovery. New-swap readiness must be refreshed before admission/funding; claim/refund of existing swaps must not be disabled by an admission gate.
5. Add the native settlement asset's oracle mapping and precision. Distinguish a source/reference inventory from an implemented feed, and reference-display prices from prices that authorize funding. Record missing oracle work per chain. Never substitute a governance-token price or a seed quote and claim a live native-asset quote.
6. Reconcile daemon catalog/readiness, relay/orderbook bounds, dashboard and remaining CLI controls, Dart metadata and amounts, Rust SDK, CI packaging, and the suite pin. Generate from the existing source of truth where supported; verify every still-hand-maintained consumer. Do not remove a TUI or alter Hearth design during this task.
7. Run the focused tests and real execution/recovery gates in the checklist. Update the repo's `CHANGELOG.agent.md` task/sign-off entry. Use atomic-swap security/guardian review for changed signing, contract, funding, or verification paths when available. Missing tooling or funded evidence is an explicit limitation, not a green gate.

## Non-negotiable swap invariants

- Counterparty atomics remain exact unsigned uint256 values through configuration-facing APIs, reserve checks, fee math, signed messages, persistence, ABI, RLP, RPC, and every consumer. Use canonical decimal strings on JSON/wire boundaries; `BigInt`/big integers internally where needed. No unchecked `uint64`, Dart `int`, JS `Number`, Go `float64`, or floating-point amount round-trip. XFG and non-EVM limits remain asset/adapter specific.
- Match the contract's hash/point and secret-byte encoding. The native `HashedTimelock.sol` path uses Keccak-256 of the raw 32-byte preimage. A PTLC capability requires its actual deployed/verified implementation, point binding, reveal/extraction and downgrade tests; EVM compatibility alone does not grant it.
- Preserve authenticated peer/amount negotiation, DLEQ/adaptor checks and one-use signing nonces. Never change cryptographic byte order, persisted state, or lock format just to make a new chain appear ready.
- Verify the exact sender, recipient, registry, asset, value, hash/point, timeout, successful receipt, and required depth from chain state. A transaction hash or peer-provided claim ID is not sufficient proof. Distinguish registry address, lock contract ID, and transaction hash.
- Compare refund/claim safety windows in wall-clock terms using conservative minimum/maximum block times, confirmation depth, L2/sequencer risks, and XFG runway. Never compare raw cross-chain heights or use only an average block time.
- Mainnet read checks may be read-only. New offers, lock deployment, funding, claims/refunds and broadcasts are mutations with separate authority. Never commit/log/expose signer secrets or RPC access tokens, and do not pass them in public command arguments.
- Reject wrong-chain RPCs, malformed/truncated values, missing code, wrong ABI, failed receipts, inadequate fees, stale/untrusted quotes, and unsupported modes before new funding. Maintain inspection/recovery for already persisted swaps.

## Delivery

Give a concise per-chain table: ID/key, native asset/decimals, adapter/envelope, configured registry/network, oracle state, consumers/pin, tests, funded recovery evidence, and remaining blockers. Distinguish catalogued, adapter-compatible, configured, runtime-ready, and funded-testnet-verified; state what evidence is still needed for a production-active claim. Note unrelated bugs separately and do not repair them without scope. Commits, merges, pushes, deletion, deployments and funded transactions require the user's applicable authority; completing a checklist does not grant it.
