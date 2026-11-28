# Native EVM swap onboarding checklist

Use the selected checkout's source as authority. Paths below are relative to the swap repository unless marked wallet. They were checked against merged `a36eccb5b` on 2026-10-03; locate their equivalents before working on another revision.

## 1. Chain qualification

Record dated primary-source evidence and read-only RPC results for:

| Decision | Evidence needed |
|---|---|
| Network identity | Official network/mainnet/testnet documentation plus `eth_chainId`; resolve duplicate names before assigning an ID |
| Settlement asset | Native gas coin, symbol, exact atomic decimals; separate governance tokens and bridged tokens |
| Signing/envelope | EIP-155 legacy or type-2 EIP-1559 signing; chain-specific typed transactions, alternate fee currencies, account abstraction, or custom deployment rules are not automatic drop-ins |
| RPC behavior | HTTPS/provider path handling, pending nonce, balance, gas estimate with the actual sender, fee queries, raw broadcast, receipts, historical calls/logs, and claim-state reads |
| Execution | Native payable lock, exact value transfer, contract creation/ABI and event compatibility; test chain-specific VM/compiler/opcode behavior |
| Time/finality | Conservative min/max block times, required confirmations, reorg bound, sequencer outage/L1 settlement policy where applicable |
| Deployment | Correct chain's verified registry, runtime bytecode/ABI/compiler provenance and deployment transaction; never borrow another network's address without verification |

Ordinary JSON-RPC/EVM bytecode compatibility is necessary but not sufficient. Reuse the shared adapter when all required operations match. If not, document the exact deviation and keep new admission unavailable until it is implemented and tested. Do not create a fake deployment or a client that reports success without broadcasting and verifying a transaction.

ERC-20 swaps are outside this native-value adapter. Token support needs an authorized design for contract address/network identity, allowance/approval, token decimals, transfer return values, fee-on-transfer/rebasing behavior, and claim/refund assets. Do not treat a chain's supported wallet tokens as supported swap assets.

## 2. Catalog, relay and registration

- `src/SwapDaemon/SwapPairCatalog.h`: append the next contiguous numeric ID in descriptor order; lookup indexes the descriptor array by ID and does not support gaps. Add unique config key/symbol; native asset; display name; `EVM` family; chain ID; min/max block time; decimals; support; `LEGACY`/`EIP1559` envelope; real existing/approved icon; color. Reuse a reserved/existing pair instead of duplicating it.
- `SwapTypes.h` and catalog helpers: verify parsing/aliases and limits, descriptor lookup, exported count/max index, hash-family and amount rules. IDs survive wire/persistence; no recycling of removed/staged IDs.
- `src/CryptoNoteCore/SwapOfferRelay.h`, `src/Rpc/RpcServer.cpp`, `src/SwapDaemon/SwapDaemon.cpp`: verify relay eligibility, bounds, catalog iteration and orderbook/RPC coverage derive correctly. Search for old fixed sentinels and numeric lists; do not merely append one enum case.
- `ChainRegistry.h/.cpp`, `IChainClient.h`, `SwapDaemon.cpp`: generic registrations consume catalog-keyed config. In the reviewed baseline, the map is applied after legacy flat fields and supersedes them. Verify duplicate aliases/config behavior and do not accidentally replace an existing live configuration.
- `src/CMakeLists.txt`: a descriptor-only generic chain normally needs no new client source/target. Add sources only for a real specialized implementation.

## 3. Exact runtime configuration

`EvmChainConfig`/`ChainClientConfig` live in `SwapDaemon.h`; parsing is in `ChainClientConfig.cpp`, not a separate config header.

The reviewed loader accepts `network` (`mainnet`/`testnet`) and an `evm_chains` object keyed by a catalog name/alias. Per-chain allowed keys are `rpc_url`, `private_key`, `address`, `htlc_registry`, `ptlc_registry`, `htlc_bin_path`, `chain_id`. Read the current loader before generating a real config.

- RPC URL is required. `private_key` and `address` are supplied together; verify the address derives from that signer rather than trusting syntax.
- Mainnet chain ID must match the catalog. Testnet needs an explicit chain ID; a testnet ID is not a mainnet catalog change.
- A read-only client may exist without a signer, but cannot admit/fund a new swap. Public RPC access is not free signing, gas funding, or a deployed HTLC.
- Check the adapter's fee ceiling against the chain's actual minimum/base/tip requirements in native atomics. A shared Ethereum-sized ceiling can exclude another network. Where incompatible, implement an authorized bounded per-chain fee policy and test reserve-plus-maximum-fee arithmetic; do not remove the ceiling globally.
- New-swap EVM readiness checks signer, address, RPC chain ID and deployed HTLC code/ABI. Add negative coverage for each. Independently verify any PTLC registry and capabilities actually negotiated.
- The repository's historical `swap_config.example.json` contains comments and legacy keys. It is not a validated loader input. Validate an actual strict-JSON config and avoid inheriting keys the loader ignores.
- Treat real configs as secret material. Protect file permissions, keep them out of Git/logs/browser responses, redact provider credentials, and verify the dashboard's daemon token stays server-side.
- The `htlc_bin_path`/deployment machinery is not permission to deploy automatically. Record chain-specific deployed addresses only after authorized execution and receipt/code verification.

## 4. Full-width amounts and signed protocol

Trace `AtomicAmount` from RPC input through `SwapParams`, authenticated negotiation, state/database versions, fees/reserves, `EthRpcClient`, `ContractAbi`, signing/RLP, and outputs. Include legacy record rejection/compatibility behavior and the expected peer's exact pair/amount/identity binding.

For each relevant language use exact integer arithmetic: C++ uint256, Rust/Go big integers or exact strings, Dart `BigInt`, JavaScript `BigInt` plus string serialization. Never convert a counterparty amount through a floating point or a fixed-width integer and then stringify it.

Test `2^64-1`, `2^64`, a value representing 100 whole native coins, `2^256-1`, and overflow. Reject negative, fractional, exponent-form, hex-as-decimal, non-canonical and malformed values; apply positive/zero policy for the actual field. Verify full 32-byte ABI/RLP encoding, exact balance-plus-maximum-fee arithmetic, gas estimation from the configured signer, fee ceilings, restart records and old-protocol downgrade rejection. A native network with non-18 decimals needs audited conversion and tests, not an assumed `1e18`.

## 5. HTLC/PTLC, timelocks and recovery

Relevant production paths are `Ethereum/EthChainClient.*`, `EthRpcClient.*`, `ContractAbi.*`, `HashedTimelock.sol`, `PointTimelock.sol`, `SwapPtlcLock.*`, `SwapTimelock.*`, adaptor/presignature handling and the swap state machine.

- Verify exact `msg.value`, sender/recipient, hash/point, network/registry, expiry, lock ID, successful receipt and confirmation policy independently from the remote peer. Check runtime code and expected ABI, not only nonempty code.
- For native HTLCs use the contract's actual Keccak preimage convention. For point locks follow the existing CryptoNote little-endian to secp/Solidity big-endian transform; verify `t*G`, extraction and both legs. Do not invent a new `chainState` suffix or grant native PTLC capability because a chain is EVM-based.
- Keep DLEQ/adaptor/identity checks before funding, one-use nonces, secret-at-rest protection and `requirePtlc` downgrade refusal intact. Audit any change to those paths separately.
- Convert chain deadlines using min/max block-time bounds and required finality. Test very fast/slow chains, variable blocks, overflow, short runway, sequencer downtime and reorgs. The XFG refund deadline must leave sufficient safe time after the counterparty deadline under the selected role/protocol.
- A confirmed claim must be observable from the exact lock's on-chain state even if the peer disconnects without sharing a transaction ID. Do not trust a successful call, emitted event or tx hash without checking canonical receipt/state and sufficient depth.
- Refresh admission readiness at offer/initiate/accept/funding boundaries; cached UI readiness alone is insufficient. Existing claim/refund/recovery must bypass new-admission disablement while still verifying their own transaction requirements.
- Persist the exact amount, network/registry, lock kind, IDs, confirmation policy and signing state needed for safe restart. Test restart before/after funding and claim, duplicate broadcasts/nonce recovery, timeout refund and reorganized receipts. Do not auto-delete databases or regenerate signing nonces to recover.

## 6. Native-asset oracle compatibility

Read `PriceOracle.cpp/.h`, the new pair descriptor, quote/rate-validation call sites and any current external-feed implementation. A static mapping/document or reference-price dashboard is not an implemented funding oracle.

Per chain record settlement asset identity, decimals/divisor, price-unit direction, source IDs, source timestamp/confidence, freshness/deviation policy, bootstrap/TWAP behavior, failure outcome and remaining work. Price the coin the HTLC locks: an ETH-gas L2 uses ETH, not its governance ticker. Respect verified native-token renames rather than changing asset identity to match an unverified response symbol.

Inspect `getSeedRate`, `getEffectiveRate`, `ctrDivisor`, bootstrap/TWAP and rate-check behavior for the new pair. New catalog rows may receive no effective rate; missing switch coverage is not evidence of a usable quote. Avoid plausible default divisors or seed prices that silently authorize a wrong quote. Retain exact funding atomics; use bounded conversions only for explicitly non-funding price checks/display.

For missing/stale/untrusted data, state whether execution is blocked or an already-authorized explicit operator-priced policy exists. Do not disable security validation to enable a batch chain. Listing oracle work does not authorize implementing a different oracle product during this task. A reference feed's stale timestamp must not be presented as a live price, and an acceptance script must distinguish coverage from executable-price acceptance.

## 7. Every consumer and delivery surface

| Surface | Verify/update as needed |
|---|---|
| Standalone daemon | Catalog/readiness RPC, config, registration, quotes/offers, initiate/accept/funding, status, process/claim/refund; execution is in `xfg-swapd` |
| Embedded fuegod | Pair/amount parsing, orderbook relay and XFG-side compatibility; do not expect it to own EVM credentials |
| Dashboard | `dashboard/main.go` allowlisted RPC bridge and `dashboard/static/js/swapxfg.js` live catalog/readiness, exact amounts, disabled/new/recovery states; no browser signer secrets or fake market fallback |
| CLI/remaining TUI | `swapxfg/app/pairs.go`, `rpc.go` and actual commands; exact amounts, catalog coverage, recovery access; do not retire it during onboarding |
| Dart wallet | Wallet `chains.yaml`, `tool/gen_chains.dart`, generated registry, `chain_info.dart`, `swap_models.dart`, `swap_daemon_client.dart`, `daemon_event_bus.dart`, `dex_cubit.dart`, pair filters/formatting/icons/explorers and all amount consumers |
| Rust wallet/SDK | Wallet `rust-fuego-wallet/fuego-sdk/fuego-sdk/src/types.rs`, `chain/` and swap RPC/model conversions; do not claim coverage from a smaller hand-maintained enum |
| Build/release | Current CMake/Go/Dart/Rust test targets; wallet `fuego-suite` gitlink; desktop build/bundle workflows; integration guide and changelog; record which exact revisions are delivered |

Reuse/generate catalog metadata instead of making new independent ID tables. Check existing manual lists against the actual pinned daemon; a test that only agrees with its own copied list is not a cross-language check. Use only verified explorer URLs and existing/approved assets; leave a known gap explicit instead of inventing a link or icon.

## 8. Evidence gates

Inspect available build/test targets and disk space first. Reuse a suitable per-revision build directory or use a separate one; do not run destructive clean commands. The reviewed test executables use C/C++ `assert`: verify `NDEBUG` is absent. A Release exit code with assertions stripped is not test evidence. A custom `Test` build with `-O2` and both `DO_TESTS=ON`/`BUILD_TESTS=ON` is one verified option; old bundled gtest under CMake 4 may need `CMAKE_POLICY_VERSION_MINIMUM=3.5`. Portable CI must avoid release `-march=native` by following the wallet's existing environment-unset build step.

| Gate | Required evidence |
|---|---|
| Catalog/config | Stable old IDs; unique row/key; exact chain metadata; parser aliases; no ignored/unknown fields or wrong-network config; live registration/readiness result |
| Focused C++ | Discover/run relevant `test_swap_pair_catalog`, `test_eth_protocol`, `test_production_gates`, `test_price_oracle_arb`, state-machine/SPV, presignature and adaptor/hashlock tests; extend cases for the actual change |
| Dashboard/CLI | Go tests for affected packages and Node tests such as `dashboard/tests/swapxfg_pairs.test.cjs`; exercise live catalog readiness and exact decimal round-trips |
| Wallet | Chain generator check, Flutter amount/pair tests, selected Rust SDK tests and daemon wire checks where relevant; verify against the actual suite pin |
| Contract | Existing Foundry point-timelock tests if used; actual native HTLC ABI/lock/claim/refund checks and unauthorized/replay/expiry negatives |
| Real local/testnet execution | Authorized funded lock, independent verification, claim/preimage extraction and refund on an actual node; exercise both XFG and EVM legs, both roles, restart, failed RPC, insufficient value/fees and reorg |
| Chain-specific evidence | Repeat the required funded/network cases for each candidate's envelope/RPC/finality behavior; Anvil proves adapter behavior, not that another network is drop-in |
| Release | Exact revision/pin, per-chain registry/config provenance, oracle mode, security review and retained recovery controls; no stronger readiness label than evidence supports |

Keep read-only mainnet probes separate from funded testnet operations. If funding, a registry, RPC access, the XFG-side accepted-funding path, authority or test tools are missing, finish the in-scope code/notes and report the failed/unrun gate. Do not manufacture a success, relax a gate, broaden custody, or fix unrelated consensus code to obtain a green result.
