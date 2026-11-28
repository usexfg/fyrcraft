# Branch and compatibility notes — 2026-10-03

These are observed local revisions, not permanent release facts. Refresh them before relying on them. The operator requested bug notes and EVM chain swap compatibility only; the defects below are not authorization for HEAT/CD, key-ownership or other unrelated implementation work.

## Baselines are different

- Wallet checkout: `/Users/aejt/DEXFG/fuego-flutter-wallet`, HEAD `cad36f1bc97bc17d42c2014f29300a6887da60c8`, with existing uncommitted wallet/catalog work.
- Local wallet `fuego-suite` checkout moved from `524454dd43ccf77ec58ff6f525e105a83a1c5a5d` to merged master `a36eccb5b246e2a9dbdcc9285ae35ac6a4012b98`. The wallet pin change is uncommitted. Do not imply it was pushed.
- `/Users/aejt/xfgo` is `keyderiv` at `90672944058e2d298152a34de4cc46e42e02c140`, with uncommitted asset-classification, test and oracle-document changes. Its merge base with this master is `ea6950d8f7e14daf8e6f07e7f77da8b5ee4621da`.
- Merged master contains the uint256 migration and `SwapPairCatalog.h` generic EVM registration. This `keyderiv` revision does not contain that integration. Neither an old 29-value enum nor a wallet icon demonstrates the merged adapter is in the active build.
- In merged master, Doma, Beam and peaq already have generic-adapter descriptors. Qualify/configure/test those rows instead of appending duplicate IDs. This Beam is the catalog's EVM network, not an inferred integration of the separate Mimblewimble currency.

## Direct swap compatibility gaps to check

| Observation | Evidence and action within chain scope |
|---|---|
| Wallet uint256 decoder breaks against merged daemon | `SwapStateMachine.cpp` emits decimal-string `ctrAmount`; wallet `lib/services/swap_daemon_client.dart` casts it to `num` and stores/sends an `int`. A focused Flutter test fails with `String` not a subtype of `num`. Do not call wallet EVM swaps compatible until affected amount paths round-trip exact strings/big integers. |
| SDK/UI catalog coverage lags merged daemon | Rust `fuego-sdk/src/types.rs` still describes the original 12 swap pairs; Dart has a hand-maintained subset. The passing 13-test pair-drift suite does not compare all merged catalog rows. Check the actual catalog/pin, not static-list agreement. |
| New batch descriptors lack effective oracle rates | At merged `a36eccb5b`, `PriceOracle` switch coverage stops at the earlier pairs and otherwise returns zero effective/seed rate. `RATE_NO_DATA` is allowed by swap rate validation, so missing oracle data is not an automatic admission block. Generic configuration/readiness alone is not quote readiness. Record native-asset source/rate work and an explicit missing-data policy for each candidate. |
| Beam fees exceed the shared EVM cap | `EthRpcClient.h` caps gas fees at 500 gwei, while [Beam's documented fee configuration](https://docs.onbeam.com/chain/get-started/gas) has a 1,000-gwei minimum base fee. Beam cannot fund through that policy. It needs bounded per-chain fee policy/configuration and fee/reserve tests; do not remove the cap globally or claim a descriptor/config alone enables it. |
| Optimism settlement/seed identity disagrees | Catalog native settlement is ETH, but `PriceOracle::getSeedRate`/`getEffectiveRate` use `SEED_OP_USD`. Record as a native-asset pricing bug; do not spread that pattern to ETH-gas batch chains. |
| Historical example config is not usable strict JSON | `swap_config.example.json` contains comments and older field names that differ from the loader. Generate/validate the current `evm_chains` schema rather than copying that file into production. |
| Test coverage is not funded acceptance | Focused master/key-math/catalog tests are not accepted XFG escrow plus EVM lock/claim/refund/reorg proof. New swaps stay gated where the actual execution prerequisites are absent. |

## Other bugs: note only, no repair in chain onboarding

| Finding | Revision/path and evidence |
|---|---|
| C++ commitment cache drops the published key | New `commitmentKey` in `include/ITransfersContainer.h` is required by keyderiv signers but omitted by `TransfersContainer.h` serialization; storage version remains 1. A valid-point save/load regression loses the key. Requires a separate cache/recovery task. |
| C++ view-only commitment scan uses an unset key image | `TransfersConsumer.cpp` leaves `info.keyImage` uninitialized when spend secret is absent; `TransfersContainer` hashes it for commitment identity. Merely zeroing every image would still cause duplicate identities. Source-confirmed; full view-only runtime not exercised. |
| Rust commitment owners/lookahead disappear on restart | Commitment scan in `fuego-sdk/src/scanner.rs` does not retain the resolved owner in `state.owners`, while restore rebuilds lookahead from owners. Two focused tests fail: owner persistence and finding subaddress 80 after a hit at 49/restart; the key-output control passes. |
| Rust scanner upgrade has no new rescan version | `core/src/wallet_service.rs` remains `SCAN_VERSION = 2` despite new owner-bound scan rules. Previously skipped outputs need a separate rescan/migration decision. Source-confirmed. |
| Pinned native/Rust commitment ownership differs | Rust builds owner-bound outputs; merged master native scanning still matches only the legacy derivation. Keyderiv contains the native change but is unmerged. Do not mistake key-helper vectors or genesis/key-only wire tests for commitment-wallet interoperability. |
| Asset helper rejection becomes an XFG credit | Dirty keyderiv `Blockchain::classifyInputAsset` converts `resolveCommitmentRingAsset` failure to XFG. Its 17 pure-helper tests pass but do not test the caller's fail-closed behavior. A funded mixed-ring exploit was not demonstrated. |
| Transfer input still classifies as XFG | `TransactionInputCommitmentTransfer` classification remains XFG while finite v11 CDs are HEAT; replacement outputs are not bound by `newTerm`. Source-level conservation risk, not a reproduced funded transaction. |
| All-HEAT spend rings still reject | Existing `checkCommitmentSpendInput` treats all `HEAT_TERM` members as discarded-scalar burns. New spendable owner-bound HEAT does not remove this guard. Note for a separate consensus task. |
| CD counters and AMM replay need separate validation | Existing connect/pop CD deltas do not distinguish all spendable commitment classes; constructor-only AMM seeding differs from cache rebuild. Source review findings; no funded replay/reorg reproduction in this audit. |
| Testnet CD validator uses mainnet bounds | `CryptoNoteFormatUtils::check_outs_valid`, reached by `Core`, uses static mainnet limits. A test with the runtime testnet minimum fails with invalid term. |
| Staged unified HEAT misclassifies | Dirty keyderiv `Currency::classifyOutputAsset` now uses a supplied term, but `getTransactionOutputAssetAmounts` extracts only commitment terms. A unified HEAT regression credits XFG instead. Unified outputs remain disabled; this is not a live accepted transaction. |
| Remaining tests/docs are not a sign-off | Two `phase7_vectors` hash expectations fail; the mainnet asset-test maximum is `64*900` instead of `72*900`; the planned verifier harness asks for MLSAG although the path checks CryptoNote ring signatures and includes positive cases rejected by current guards. SDK `sdk_tests` also has one macOS system-configuration failure; classify that separately from key math. |

The fresh isolated C++ wallet build passed; owner-bound helper tests passed 16/16 and asset helper tests 17/17. Added C++ regression probes failed 3/3, Flutter amount decoding failed 1/1, and Rust owner/restart probes failed 2/3 with the key-output control passing. These observations identify gaps; none claim production readiness.

Do not interpret the operator's statement that no prior swaps were made as proof that no legacy wallet deposits, commitments, caches or scanned history exist. Keep legacy recovery decisions separate from the amount-wire migration.
