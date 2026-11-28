---
name: atomic-swap-security
description: "Use when designing, implementing, reviewing, or auditing cross-chain atomic swaps — HTLC, adaptor signatures (Schnorr/MuSig2), DLEQ proofs, timelocks, secret extract/reveal, SwapDaemon/IChainClient code, or security of escrow, refund, hashlock, nonce reuse, point validation, and P2P/RPC swap surfaces."
---

# Atomic Swap Security

Expert knowledge and security audit procedure for cross-chain atomic swaps: classic HTLC, adaptor-signature hybrids, DLEQ, multi-curve bridging, and swap daemon/code review.

**Core guarantee:** A correct swap is **atomic** — either both parties receive the agreed assets, or both can refund. No trusted custodian. Violations of crypto, timelock, or state-machine invariants break atomicity.

## Modes

| Mode | Trigger | Primary output |
|------|---------|----------------|
| **Expert** | Design / explain / implement a swap protocol step | Correct protocol reasoning + code guidance |
| **Audit** | "audit", "security review", "threat model", "code audit" of swap code | Severity-ranked findings report |
| **Fix review** | PR or diff touching swaps/crypto | Focused findings on changed surface |

When unclear, prefer **Audit** if money-moving code is in scope; otherwise Expert.

## Progressive disclosure

Load only what the task needs:

| File | Load when |
|------|-----------|
| [references/protocol-fundamentals.md](references/protocol-fundamentals.md) | Protocol design, Alice/Bob flow, HTLC vs adaptor |
| [references/crypto-invariants.md](references/crypto-invariants.md) | Adaptor, DLEQ, MuSig2, nonce, point validation, extract |
| [references/audit-checklist.md](references/audit-checklist.md) | Full or partial security audit |
| [references/threat-model.md](references/threat-model.md) | Adversaries, attack classes, griefing |
| [references/chain-families.md](references/chain-families.md) | BTC-like, EVM, CryptoNote/XMR, Solana, new chain client |
| [references/fuego-map.md](references/fuego-map.md) | Working in Fuego (`src/SwapDaemon`, `src/crypto`, adaptor crate) |
| [references/finding-template.md](references/finding-template.md) | Writing/reporting findings |

## Iron laws (never rationalize away)

1. **Atomicity first.** Any path where one party can take both assets, or freeze the other after locking, is CRITICAL.
2. **Timelocks in wall-clock.** Never compare raw block heights across chains. Convert to wall-clock; enforce `refund_window_A ≥ refund_window_B + safety_margin`.
3. **Hashlock = H(preimage), not T.** Counterparty HTLC hashlock commits to `H(t)` where `t` is the secret. Adaptor point `T = t·G` is **not** the preimage hash.
4. **Hash function must match the chain program** (SHA256 / Keccak256 / RIPEMD160 / Blake2…). Wrong digest family = unclaimable or stealable locks.
5. **DLEQ before trust.** Never accept adaptor point `T` without verifying a DLEQ (or equivalent) that the prover knows `t` and points share the same discrete log when required by the protocol.
6. **Nonce single-use.** Musig2/Schnorr nonces are one-shot. Reuse or regeneration after send → secret key leakage class. Guard and zeroize.
7. **Secret at rest.** `adaptorSecret` / preimage / sec nonces never plaintext in DB, logs, RPC, or crash dumps. Prefer AEAD; key never co-stored with ciphertext.
8. **Fail closed.** Invalid points, failed DLEQ, bad partial sig, unauthenticated peer message → reject and stop fund-moving transitions.
9. **Verify before fund.** Second lock / escrow spend only after verifying first lock (amount, script/params, confirmations/SPV).
10. **Evidence over assertion.** Audit findings need file:line (or function) and exploit sketch; "looks fine" without path coverage is not an audit.

## Audit workflow (mandatory order)

```
1. Scope     → assets, roles, chains, crypto curves, trust assumptions
2. Model     → honest-but-curious vs malicious peer; network; RPC attacker
3. Invariants→ list atomicity / refund / extract / privacy claims
4. Trace     → happy path + refund + abort + restart + race paths in code
5. Crypto    → adaptor, DLEQ, hashlock, point checks, nonce lifecycle
6. Timelock  → wall-clock ordering + margin per SwapPair
7. Surfaces  → P2P, RPC, DB, logs, SPV, chain RPC clients
8. Chains    → per-family HTLC script/contract quirks (see chain-families)
9. Report    → severity-ranked findings (finding-template)
10. Residual → untested assumptions, deferred items
```

Do **not** skip 4–7 for "small diffs" if they touch secret handling, signing, lock/claim/refund, or state transitions.

### Scope checklist (minimum)

- [ ] Roles (Alice/Bob or maker/taker) and who generates secret `t`
- [ ] Which leg is HTLC vs adaptor/MuSig2 escrow
- [ ] Curves: Ed25519, secp256k1, both (cross-curve needs DLEQ/bridge care)
- [ ] Hash for HTLC preimage on each chain
- [ ] Timeout units per chain (blocks, slots, timestamps)
- [ ] Persistence, encryption, restart behavior
- [ ] Confirmation / SPV policy

### Code path trace (minimum)

For each of **lock, verifyLock, claim, refund, extract secret, adapt/aggregate sig**:

1. Find entrypoints (daemon, wallet, RPC, state machine tick)
2. List preconditions and what is verified on-chain vs trusted from peer
3. Identify who can abort and who can still refund
4. Confirm secret reveal is observable by the party that needs it

## Expert quick reference

### Hybrid protocol (typical XFG ↔ counterparty)

```
Bob:   t ← random; T = t·G; DLEQ(T, …); publish T, H(t), proof
Both:  MuSig2 key agg → escrow P  (XFG side)
Bob:   fund XFG → P
Both:  nonces + adaptor pre-sigs (adaptor-aware session)
Alice: lock CTR HTLC with hashlock = H(t)  [chain-specific H]
Bob:   claim CTR with preimage t  → on-chain reveal
Alice: extract t (witness / tryExtractClaimedSecret / adaptor extract)
Alice: adapt / complete XFG spend (or collaborative ring path)
Timeout: cooperative refund or CLTV/CSV refund paths
```

Variants exist (who locks first, AFK pre-lock). Re-derive atomicity for **this** variant; do not assume the diagram matches the code.

### Critical equality classes

| Concept | Must equal | Common bug |
|---------|------------|------------|
| HTLC hashlock | `H(t)` of raw 32-byte secret | Using `T` or double-hash / wrong H |
| Adaptor extract | `t` s.t. `T = t·G` and unlocks HTLC | Off-by-one curve encoding, endianness |
| Timelock safety | Wall-clock XFG refund ≥ CTR + margin | Height vs slot compared raw |
| Partial sig verify | Peer partial under peer key + nonces | Skipping verify before funding |
| DLEQ statement | Same `t` for stated generators | Wrong base point / domain sep |

## Severity guide

| Sev | Meaning |
|-----|---------|
| **CRITICAL** | Direct loss of funds or permanent lock of counterparty funds by attacker |
| **HIGH** | Likely fund loss under realistic conditions; secret leakage; broken atomicity under race |
| **MED** | Griefing, DoS on swap path, weak auth, oracle/manipulation without instant theft |
| **LOW** | Defense-in-depth, hygiene, privacy leakage, non-exploitable footguns |
| **INFO** | Spec clarity, test gaps, docs mismatch |

When unsure between two levels, choose the higher if an attacker controls peer messages or chain RPC.

## Anti-patterns (flag immediately)

- Comparing cross-chain timeouts without wall-clock conversion
- Accepting first unauthenticated `KEY_EXCHANGE` / peer identity
- Logging or serializing `adaptorSecret` / sec nonces in plaintext
- Regenerating MuSig2 nonces after Round-1 already sent
- Skipping DLEQ or point-on-curve / small-order checks
- HTLC script using `OP_HASH160` while lock commits SHA256 (or reverse)
- Claim path that reveals preimage to chain watchers before XFG side is secure
- Refund path that requires the adversarial party to cooperate with no timeout exit
- `verifyLock` that only checks txid exists, not amount/script/recipient/timeout
- State machine transitions that skip persistence (crash → double-sign / stuck)

## Output rules

**Expert mode:** Prefer equations + state sequence + which functions own each step. Cite repo paths when in a codebase.

**Audit mode:** Use [references/finding-template.md](references/finding-template.md). Lead with CRITICAL/HIGH. Every finding: title, severity, location, impact, exploit sketch, remediation. End with residual risk and what was **not** covered.

**Never** claim "secure" or "production-ready" without checklist coverage evidence. Prefer: "No CRITICAL/HIGH found in scoped paths X; residual: …"

## Related skills / agents

- **systematic-debugging** — root-cause when a swap fails in the field
- **verification-before-completion** — before claiming a fix is done
- **test-driven-development** — new crypto/state-machine behavior
- Project **crypto-change-gate** / **crypto-security-reviewer** (if present) — compose; this skill owns swap-specific atomicity

When both general crypto review and this skill apply, run this skill’s swap checklist **in addition** to generic crypto hygiene.
