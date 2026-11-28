---
name: fuego-add-swap-chain
description: Add a new cross-chain atomic swap pair to Fuego SwapDaemon. Use when wiring a new chain (EVM, UTXO, or non-standard) into swapxfg — SwapPair enum, IChainClient, ChainRegistry, staging plan, timelocks, HTLC, CI matrix. Triggers - "add support for <chain>", "new swap pair", "integrate <chain>", "chain staging", "implement chain client".
---

# Adding a Swap Chain to Fuego

Workflow for integrating a new chain into `src/SwapDaemon` so XFG can atomically swap against it. Recurring work in this repo: EVM chains inherit a header-only base client, UTXO chains copy a full client and change network params, non-standard chains need a custom client.

## When to Use

- A new chain pair is requested or being planned
- A `chains-staging/<chain>/` README plan needs writing/executing
- A chain client fails against its template chain
- Swap timelocks, hashlocks, or secret reveal for a new chain need review

## Architecture Map

```
src/SwapDaemon/
├── SwapTypes.h          → enum class SwapPair : uint8_t  (28 pairs today: SOL..TON) + SwapLockType HTLC/PTLC/BRIDGE
├── IChainClient.h       → interface every chain client implements + supportsPtlc()/lockPtlc()
├── SwapPtlcLock.h/.cpp  → PTLC helpers negotiateLockType/verifyPtlcPoint
├── ChainRegistry.cpp/h  → chain name ↔ SwapPair mapping + config
├── AdaptorSwap.cpp      → adaptor/HTLC logic per chain family
├── SwapTimelock.cpp     → per-pair timelock block-time mapping
├── PriceOracle.cpp      → per-pair seed rate
├── SwapDaemon.cpp       → registration, offer handling, RPC wiring + PTLC negotiation 797
├── <chain>/             → per-chain client (e.g. Ethereum/, Bitcoin/, Solana/)
│   ├── BtcPtlcScript.h  → P2WSH point commitment (BTC/LTC Taproot Phase2)
│   └── PtlcTimelock.sol → EVM bridge wrapper
├── crypto/secp_adaptor.h → secp256k1 Schnorr adaptor s'=k+e*sk+t
└── chains-staging/      → plan READMEs for upcoming chains
```

## Pair ID Registration

Add `SwapPair::<CHAIN> = N` to the enum in `src/SwapDaemon/SwapTypes.h`. IDs are sequential uint8_t; never renumber existing pairs (persisted swap records depend on them). Register the pair in `ChainRegistry` and `SwapDaemon.cpp` so offers resolve.

## Chain Family Patterns

| Family | Template | Approach |
|--------|----------|----------|
| **EVM** (ETH/ARB/BASE/BNB/POLYGON/GLEEC/AVAX/CRO/MONAD/OPTIMISM/BOB/UNICHAIN/PLASMA/PULSEX/ROBINHOOD) | `Ethereum/` | **Header-only EVM inheritance**: new client subclasses the EVM base client, overrides chain ID / RPC URL / native token; do NOT fork the full client (see `Gleec` for the pattern) |
| **UTXO** (BTC/LTC/BCH/DCR/DOGE/DASH/ZEC/ZANO/SIA) | `Bitcoin/` or `Litecoin/` | Full client copy; change network params, address prefixes, hash type. BCH/DCR need SPV secret-reveal parsing |
| **Non-standard** (XMR, TON, Solana) | `Monero/`, `Solana/` | Custom client; Solana has a Rust `program/` for the HTLC contract |

## Security Invariants (from atomic-swap-security)

Apply these every time; they are NOT optional for new pairs:

1. **Timelocks in wall-clock.** Convert per-chain block times to wall-clock. Enforce `refund_window_XFG ≥ refund_window_CTR + safety_margin`. Never compare raw block heights across chains (this has bitten swaps before).
2. **Hashlock = H(t), not T; point = T=t*G.** HTLC commits to `H(t)` of the raw 32-byte secret; PTLC commits to `T`. Wrong hash family (SHA256 vs Keccak vs RIPEMD160 vs Blake2 vs point) makes locks unclaimable — match the chain's program. New chains pick `SwapLockType` via `SwapPtlcLock::negotiateLockType`.
3. **DLEQ before trust.** Verify the counterparty knows `t` (DLEQ `Q=t*escrowPubKey` + `ptlcPoint`) before funding. Check `adaptor_verify_adaptor` before `ESCROW_FUNDED`.
4. **Nonce single-use.** MuSig2/Schnorr `secp_adaptor` nonces are one-shot; never reuse/regenerate after Round 1 sent. Session `H(escrowTxHash||T)`.
5. **Secret at rest.** `adaptorSecret`/preimage/nonces never plaintext in DB, logs, RPC, or crash dumps. Encrypted via `SwapDatabase` ChaCha8.
6. **Verify before fund.** Second lock/escrow spend only after verifying the first lock (amount, script, confirmations/SPV, **and for PTLC** `t*G==T`).
7. **Secret reveal observable.** Claiming path must reveal `t` on-chain (HTLC preimage **or** PTLC `t = s'-s` adaptor extract) so the XFG side can extract via `tryExtractClaimedSecret`. For `BRIDGE`, both `H(t)` and `T` bound.
8. **PTLC downgrade resistance.** If `requirePtlc` true, abort on `HTLC` fallback (`SwapDaemon.cpp:3505`). Store `lockType` in `chainState` as `|ptlc:` suffix; strip before `hexToBytes` in `verifyLock/claim/refund`.

## Workflow

1. **Write the staging plan first** — `src/SwapDaemon/chains-staging/<chain>/README.md` following existing plans (template chain, effort, phases). State `SwapLockType` and `supportsPtlc`.
2. **Create the client** — pick the family pattern; EVM → header-only inheritance (override `chainId` + add `PtlcTimelock.sol` event); UTXO → copy `BtcHtlcScript`→`BtcPtlcScript` point commitment; custom → `IChainClient` with `supportsPtlc()` true/false. For PTLC-capable chains implement `lockPtlc()/verifyPtlcLock()` using `SwapPtlcLock::verifyPtlcPoint` and `secp_adaptor` for Schnorr.
3. **Register the pair** — `SwapPair` enum (never renumber), `ChainRegistry`, `SwapDaemon.cpp` registration (add `supportsPtlc` wiring in `SwapPtlcLock::negotiateLockType`), config in `ChainClientConfig`.
4. **Wire swap mechanics** — `SwapTimelock.cpp` block-time, `PriceOracle.cpp` seed rate, **choose lock type**: `HTLC`→`SwapHashLock::bchHashLockHex`, `PTLC`→`secp_adaptor`+`BtcPtlcScript`, `BRIDGE`→both + DLEQ `Q`. Store `ptlcPoint` in `chainState` as `|ptlc:hex` suffix; strip in `verifyLock/claim/refund/extract`.
5. **Add tests** — `SwapPtlcLock` negotiate matrix, `secp_adaptor` roundtrip `s'→s→t`, `BtcPtlcScript::createPtlcScript` P2WSH, SPV/claim extract `BtcPtlcScript::parseClaimAdaptorSecret`, integration `HTLC/BRIDGE/PTLC` via `tryExtractClaimedSecret`.
6. **Update UI** — `fuego-flutter-wallet` `chain_info.dart` `supportsPtlc`/`ptlc` descriptor, `swap_models.dart` `SwapLockTypeSdk`, `swap_daemon_client.dart` `requirePtlc`, `dex_screen.dart` badge `PTLC/BRIDGE/HTLC`; dashboard `swapxfg.html` `CHAIN_INFO`.
7. **Update CI/build** — CMake `SwapPtlcLock.cpp` `BtcPtlcScript.cpp` `secp_adaptor.cpp` (glob covers crypto), `.github/workflows/` matrix; `make -j$(nproc)` + `test_swap_hashlock`/`test_btc_htlc`/`test_ptlc`.
8. **Audit with atomic-swap-security** — include PTLC checks: `DLEQ` before trust, `t*G==T` binding, nonce single-use with `H(escrowTxHash||T)`, downgrade `requirePtlc`, `|ptlc:` stripping, `HTLC/BRIDGE/PTLC` `tryExtract` branches before merging.

## Verification

- `cd build && make -j$(nproc)` green + `graphify update .` 42591 nodes
- Swap daemon tests: `test_swap_hashlock` `test_btc_htlc` `test_ltc_htlc` `test_production_gates` `test_ptlc` 7/7
- For EVM bridge: Foundry/anvil `lockWithPoint`→`claim(t)`→`extract` + `PtlcLocked` event; for UTXO PTLC: `BtcPtlcScript::parseClaimAdaptorSecret` offline; `secp_adaptor` roundtrip
- PTLC matrix: `negotiateLockType` BRIDGE/PTLC/HTLC/abort via `requirePtlc`, `|ptlc:` `chainState` strip in `verify/claim/refund`
- Smoke: `scripts/smoke-swap-local.sh` + `swap_daemon_client` `requirePtlc` toggle

## Staging Tracker

See `src/SwapDaemon/chains-staging/README.md` for the current priority table (P0/P1/P2) and template mapping. Keep it updated when a chain moves from staging to active.

## Related Skills

- `fuego-swaps` — state machine, adaptor protocol, fees, HEARTH
- `fuego-build` — building after wiring new chain dirs
- `atomic-swap-security` — mandatory audit checklist for new pairs

<!-- Metadata: created 2026-08-12, v1.0.0 -->
