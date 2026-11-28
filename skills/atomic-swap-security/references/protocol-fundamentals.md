# Protocol Fundamentals

## Table of contents

1. Atomicity definition
2. Classic HTLC
3. Adaptor signatures
4. Hybrid HTLC + adaptor
5. DLEQ role
6. MuSig2 escrow
7. Roles and lock ordering
8. Refund and abort
9. Privacy properties
10. Spec vs implementation traps

---

## 1. Atomicity definition

**Strong atomicity:** In every execution (including crashes, network partitions, and a fully malicious peer), either:

- **Success:** Alice receives Bob’s asset and Bob receives Alice’s asset, or
- **Refund:** Alice can recover her asset and Bob can recover his,

within protocol timeouts, without relying on honesty of the peer.

**Weak / broken:** One party can end with both assets; one party’s funds are frozen past their refund window while the other has claimed; or a third party can steal.

Any design change must re-prove atomicity for success, refund, and abort paths.

---

## 2. Classic HTLC

**Hash Time Locked Contract:** funds locked such that:

- **Claim path:** reveal `preimage` with `H(preimage) = hashlock` and sign as recipient
- **Refund path:** after `timeout`, original owner refunds

**Two-party HTLC swap (simplified):**

1. Alice locks chain A with hashlock `H(s)`, timeout `T_A` (long)
2. Bob locks chain B with same `H(s)`, timeout `T_B` (short, `T_B < T_A` in wall-clock)
3. Alice claims B by revealing `s`
4. Bob learns `s` from B’s chain and claims A
5. If Alice never claims B, Bob refunds at `T_B`; Alice refunds at `T_A`

**Properties:**

- Secret is **publicly** revealed on-chain at claim (linkability)
- Requires hash-preimage scripting or equivalent on both chains
- Timelock ordering is the safety hinge

**Common failures:** wrong hash function; address/pubkey mismatch; insufficient confirmations; fee rate making claim uneconomic; malleability (legacy BTC); CLTV vs CSV misuse.

---

## 3. Adaptor signatures

**Idea:** A pre-signature is a Schnorr-like object verifiable with adaptor point `T = t·G`, but not a valid final signature until adapted with secret `t`.

Typical relations (curve-specific encoding details vary):

- Pre-sig verification: knowledge that adapting with `t` yields a valid sig under key `P`
- Adapt: `sig = adapt(presig, t)`
- Extract: given `(presig, sig)`, recover `t = extract(presig, sig)` (or dual form)

**Why swaps use them:**

- XFG (or one leg) can look like a normal spend (no hashlock in script)
- Atomicity links “adapted on-chain signature appears” ↔ “secret extractable”
- Pairs well with MuSig2 joint keys (escrow looks like ordinary pubkey)

**Not magic:** Someone must still publish an object that embeds `t` (claim tx, adapted sig, or HTLC preimage). Design who learns `t` first carefully.

---

## 4. Hybrid HTLC + adaptor (common cross-chain pattern)

When one chain has rich HTLC scripting (BTC-like, EVM) and the other prefers adaptor/MuSig2 (CryptoNote, privacy coins):

| Leg | Mechanism | Secret binding |
|-----|-----------|----------------|
| Counterparty (CTR) | HTLC | `hashlock = H(t)` |
| Home (e.g. XFG) | MuSig2 escrow + adaptor pre-sigs | `T = t·G` |

**Happy path (Bob generates `t`):**

1. Exchange pubkeys; aggregate escrow key `P`
2. Bob publishes `T`, DLEQ, and `H(t)` (not `t`)
3. Fund home escrow to `P`
4. Exchange nonces + adaptor pre-sigs for claim/refund branches as designed
5. Alice locks CTR with `H(t)`
6. Bob claims CTR with preimage `t` → **on-chain secret reveal**
7. Alice obtains `t` (scan claim witness / RPC extract)
8. Alice (or protocol-specified party) completes home spend using `t` / adapted aggregate

**Invariant:** The same scalar `t` must be:

- discrete log of published `T`
- preimage of published hashlock under the **exact** hash the HTLC program uses

---

## 5. DLEQ role

**Discrete Log Equality:** prove knowledge of `x` such that `A = x·G` and `B = x·P` without revealing `x` (Chaum–Pedersen).

**In swaps:**

- Prove `T = t·G` is well-formed (prover knows `t`)
- Optionally bind `t` to a second base (e.g. `Q = t·P`) for cross-structure consistency
- Cross-curve bridges need carefully specified generators and domain separation

**Without DLEQ (or equivalent):** Alice may accept a random point `T` for which Bob does not know `t`, or which does not match the HTLC preimage class — atomicity fails.

Always verify **before** locking value.

---

## 6. MuSig2 escrow

Joint key `P = Agg(P_A, P_B)` holds escrow. Spend requires both parties’ partial signatures (or pre-agreed adaptor path).

**Session hygiene:**

- One secret nonce per session; destroy after partial sign
- Never regenerate after peer has the public nonce
- Initialize session with correct message (tx prefix hash) and adaptor point when required
- Verify peer partial before treating pre-sigs as ready

**Refund branch:** Usually a separate non-adaptor (or different) signing session for timeout/cooperative refund. Confusing claim vs refund sessions is a classic fund-lock bug.

---

## 7. Roles and lock ordering

Define explicitly for the implementation under review:

| Role | Has | Wants | Typically generates `t`? |
|------|-----|-------|---------------------------|
| Alice | CTR | XFG | No (verifies `T`, locks HTLC) |
| Bob | XFG | CTR | Yes |

**Who locks first** changes griefing and capital risk:

- If Bob funds escrow before Alice locks CTR, Bob is capital-locked if Alice never locks (mitigate: timeouts, offer bonds, AFK variants)
- If Alice locks CTR before verifying Bob’s escrow, Alice risks loss if escrow invalid

**Rule:** No party should lock without verifying the counterparty commitment that makes their refund safe and claim possible.

---

## 8. Refund and abort

Refund must work when:

- Peer goes offline after your lock
- Peer refuses to complete
- Network partitions
- Daemon restarts mid-protocol

Checklist:

- [ ] Each funded leg has a **unilateral** timeout exit (or always-available cooperative path that does not require the thief’s honesty alone)
- [ ] Timeouts ordered in wall-clock with safety margin (confirmations, reorg depth, clock skew)
- [ ] Refund path does not require revealing `t` to the wrong party early
- [ ] State machine cannot be bricked by a single missing P2P message forever without refund

---

## 9. Privacy properties

| Design | On-chain linkability |
|--------|----------------------|
| Pure dual HTLC | Same hashlock on two chains — easy to link |
| Adaptor home + HTLC foreign | Foreign claim reveals preimage; home spend may look normal |
| Pure adaptor both sides | Best privacy if both chains support; rare |

Do not claim “indistinguishable from normal transfer” unless the **home** path truly avoids swap-specific tags and the foreign HTLC is accepted as the privacy cost.

---

## 10. Spec vs implementation traps

| Spec language | Implementation bug |
|---------------|-------------------|
| “same secret” | Different endianness / reduced scalar vs raw 32 bytes |
| “SHA256” | Double-SHA256 or HASH160 used in script |
| “timeout 24h” | Fixed block delta without chain-specific block time |
| “verify lock” | Only checks tx mined, not script/amount/CLTV |
| “extract secret” | Parses wrong witness stack item |
| “DLEQ proves T” | Domain separator / generator mismatch → soundness break |
| “atomic” | Missing refund on one AFK path |

When auditing: **trust the code paths**, use docs only as intent. Flag doc/code divergence as MED/LOW unless it caused a CRITICAL path miss.
