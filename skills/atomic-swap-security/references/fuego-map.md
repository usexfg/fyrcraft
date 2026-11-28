# Fuego Codebase Map (Swap / Adaptor / DLEQ)

Load when auditing or implementing inside this repository. Paths are relative to repo root.

## Table of contents

1. Layout
2. Protocol (active)
3. Critical files
4. State machine
5. Hashlock helpers
6. Timelock
7. Crypto primitives
8. Chain clients
9. Tests
10. Known historical issue classes
11. Grep patterns

---

## 1. Layout

| Path | Role |
|------|------|
| `src/SwapDaemon/` | Swap daemon, state machine, P2P, chain clients |
| `src/crypto/adaptor.*` | Ed25519 adaptor signatures |
| `src/crypto/dleq.*` | DLEQ proofs |
| `src/crypto/musig2.*` | MuSig2 |
| `fuego-swapd-adaptor/` | Rust secp256k1 adaptor helpers |
| `contracts/` | Solidity/other HTLC contracts (if present) |
| `docs/review/atomic-swap-security-fix-plan.md` | Prior security findings / remediations |
| `docs/features/atomic-swaps/` | User-facing protocol docs |

---

## 2. Protocol (active)

From `SwapTypes.h` / `AdaptorSwap.h` (Alice has CTR, wants XFG; Bob has XFG, wants CTR):

1. Exchange pubkeys → MuSig2 joint key `P`
2. Bob: `t`, publish `T = t·G` + DLEQ + `H(t)`
3. Bob funds escrow XFG → `P`
4. Nonces + adaptor pre-sigs
5. Alice locks CTR with `H(t)`
6. Bob claims CTR with preimage `t`
7. Alice extracts `t` (`tryExtractClaimedSecret` / related)
8. XFG escrow spent (adapted / collaborative ring)
9. Refund path on timeout (`ADAPTOR_REFUNDED`)

Legacy pure HTLC states (`INITIATED`…`FAILED`) may still exist for compatibility — confirm which path is live before auditing.

---

## 3. Critical files

| File | Why |
|------|-----|
| `SwapDaemon/AdaptorSwap.{h,cpp}` | Lifecycle glue for adaptor steps |
| `SwapDaemon/SwapTypes.h` | States, roles, `SwapParams` secret fields |
| `SwapDaemon/SwapStateMachine.*` | Transitions + serialize |
| `SwapDaemon/SwapDaemon.*` | Orchestration, funding gates |
| `SwapDaemon/SwapPeerProtocol.*` | Message codecs (DLEQ, adaptor fields) |
| `SwapDaemon/SwapP2P.*` | Transport, DoS surface |
| `SwapDaemon/SwapHashLock.*` | Per-chain `H(t)` |
| `SwapDaemon/SwapTimelock.*` | Wall-clock ordering |
| `SwapDaemon/SwapSecretEncryption.*` | Secret at rest |
| `SwapDaemon/SwapDatabase.*` | Persistence / perms |
| `SwapDaemon/IChainClient.h` | Client contract |
| `SwapDaemon/RpcServer.*` | Control plane auth |
| `crypto/adaptor.*`, `dleq.*`, `musig2.*` | Core crypto |
| `fuego-swapd-adaptor/src/lib.rs` | secp256k1 adaptor |

---

## 4. State machine (adaptor)

```
ADAPTOR_KEYS_EXCHANGED (10)
  → ADAPTOR_ESCROW_FUNDED (11)
  → ADAPTOR_PRESIGS_READY (12)
  → ADAPTOR_CTR_LOCKED (13)
  → ADAPTOR_SECRET_REVEALED (14)
  → ADAPTOR_XFG_SPENT (15) | ADAPTOR_REFUNDED (16)
```

SPV variants: `ADAPTOR_WAITING_SPV` (17), `ADAPTOR_SECRET_CONFIRMED_SPV` (18).  
AFK variants: `AFK_*` (100+).

Audit: illegal transitions; persistence; refund from each funded state.

---

## 5. Hashlock helpers

`SwapHashLock.h`:

- Solana / EVM: `solHashLockHex` / `ethHashLockHex` → **keccak256**
- BCH/BTC-like family helpers → **sha256** (`bchHashLockHex`, doge/dash/zec aliases)

**Invariant comment in code:** hashlock is `H(t)`, **not** adaptor point `T`.

---

## 6. Timelock

`SwapTimelock.h`: `timelockOrderingOk(pair, xfg heights, ctr heights, marginSec)`.

- XFG ~480s blocks
- Default safety margin often 3600s
- Must be **called** on all fund paths (daemon + CLI)

---

## 7. Crypto primitives

| API | Purpose |
|-----|---------|
| `generate_dleq_proof` / `check_dleq_proof` | Chaum–Pedersen DLEQ |
| `generate_adaptor_signature` / `check_adaptor_signature` | Pre-sig |
| `adapt_signature` / extract variants | Complete / recover `t` |
| MuSig2 key agg + session + partial | Escrow |

Domain: DLEQ uses `"FuegoDLEQ"`-style separator in `dleq.cpp`.

---

## 8. Chain clients

Under `src/SwapDaemon/<Chain>/` — each should implement `IChainClient`.

Examples: `Bitcoin/`, `BitcoinCash/`, `Ethereum/`, `Solana/`, `Monero/`, `Litecoin/`, `Doge/`, `Dash/`, `Zec/`, `Zano/`, many EVM thin wrappers.

Staging: `chains-staging/` — treat as incomplete until checklist C–E pass.

---

## 9. Tests

| Area | Examples |
|------|----------|
| Adaptor | `tests/test_adaptor_roundtrip.cpp`, `tests/adaptor_test.cpp` |
| Hashlock | `tests/test_swap_hashlock.cpp` |
| State/SPV | `tests/test_swap_state_machine_spv.cpp` |
| Per-chain | `Bitcoin/tests/`, `Litecoin/tests/`, etc. |
| Production gates | `tests/test_production_gates.cpp` |

When changing crypto or clients, extend the nearest existing test style (standalone `main` or suite used in-tree).

---

## 10. Known historical issue classes

From prior reviews (verify current code; do not assume unfixed/fixed):

- Plaintext `adaptorSecret` at rest / weak KDF / key stored with ciphertext
- Timelock compared in mixed units; skipped when timeout zero
- Unauthenticated P2P first key exchange; DoS on accept loop / queues
- Missing small-order/identity checks on DLEQ/adaptor inputs
- Reserve-proof signature not verified on some chains
- ChaCha naming vs rounds; missing MAC on secret blob

Use `docs/review/atomic-swap-security-fix-plan.md` as a finding seed list, then re-validate against HEAD.

---

## 11. Grep patterns

```bash
rg -n "adaptorSecret|DLEQ|dleq|hashLock|timelockOrderingOk|tryExtractClaimedSecret" src/SwapDaemon src/crypto
rg -n "generate_adaptor|check_adaptor|adapt_signature|extract_" src/crypto
rg -n "setEncryptionKey|serialize\(|deserialize\(" src/SwapDaemon
rg -n "OP_SHA256|keccak256|HASH160" src/SwapDaemon contracts
```
