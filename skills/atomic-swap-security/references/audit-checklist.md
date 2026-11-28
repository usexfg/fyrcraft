# Atomic Swap Audit Checklist

Use this as the working list during **Audit** mode. Mark each item: **PASS** / **FAIL** / **N/A** / **UNKNOWN** (UNKNOWN requires residual-risk note).

## A. Scope and threat model

- [ ] Assets, amounts, fees, and treasury/protocol fee paths documented
- [ ] Roles (Alice/Bob, maker/taker) and who generates `t` identified
- [ ] Chains and curves listed; cross-curve bridge (if any) specified
- [ ] Trust assumptions: peer, RPC nodes, SPV, price oracle, OS disk
- [ ] Adversary capabilities: malicious peer, network MITM, local disk read, RPC auth bypass

## B. Protocol atomicity

- [ ] Happy path: both sides claim with same secret binding
- [ ] Alice aborts before lock → Bob not permanently locked without refund
- [ ] Bob aborts after Alice locks → Alice can refund CTR before Bob can unfairly claim both
- [ ] Timeout ordering enforces initiator/responder safety in **wall-clock**
- [ ] No path where claim on one leg is possible without enabling claim/extract on the other (or safe refund)
- [ ] Crash/restart mid-protocol: no double-spend of nonces; state reloads; refund still possible
- [ ] AFK / non-interactive variant (if present) re-proven separately

## C. Cryptography

### Adaptor

- [ ] Pre-sig generation uses intended message (sighash/prefix)
- [ ] Pre-sig verification before treating session ready
- [ ] Adapt produces standard verifiable signature
- [ ] Extract recovers `t` matching `T` and HTLC preimage
- [ ] Sign ambiguity / encoding handled
- [ ] Curve isolation (no Ed25519 scalar used as secp256k1 secret casually)

### DLEQ

- [ ] Proof verified before funding/locking
- [ ] Domain separation present and fixed
- [ ] Identity/small-order rejected
- [ ] Bases match protocol (`G`, escrow-related base if used)

### MuSig2 / multi-party

- [ ] Key aggregation order fixed and consistent
- [ ] Nonce single-use enforced in code
- [ ] No nonce regeneration after send (flags/persistence)
- [ ] Peer partial verified
- [ ] Claim vs refund sessions distinct and correct

### Hashlock

- [ ] `hashlock = H_chain(t_bytes)` with correct `H_chain` per pair
- [ ] Preimage length and encoding match on-chain program
- [ ] Zero/empty secret rejected
- [ ] Extract from claim tx parses correct witness/log/data field

## D. Timelocks and confirmations

- [ ] Per-chain block/slot time table used for comparisons
- [ ] Safety margin ≥ confirmation risk + ops delay (default often ≥ 1h class)
- [ ] Reorg depth / required confirmations enforced before counter-lock or secret-dependent spend
- [ ] SPV path (if any) verifies merkle inclusion + headers work, not only RPC trust
- [ ] Fee spikes cannot make claim path permanently uneconomic without refund still working

## E. Chain clients (`lock` / `verifyLock` / `claim` / `refund`)

For **each** integrated chain:

- [ ] `lock` builds correct script/contract params (recipient, refund, hash, timeout)
- [ ] `verifyLock` checks amount, asset/token, recipient, hashlock, timeout, confirmations
- [ ] `claim` reveals preimage only on intended path; handles fees
- [ ] `refund` works unilaterally after timeout
- [ ] `tryExtractClaimedSecret` returns exact preimage when claimed; empty otherwise
- [ ] Address/pubkey formats validated (compression, network version, checksum)
- [ ] RPC errors fail closed (no false “verified”)
- [ ] Test vectors for script/ABI encoding present

## F. State machine and persistence

- [ ] States and allowed transitions explicit; illegal transitions rejected
- [ ] Fund-moving actions gated on state + crypto checks
- [ ] Persistence after every security-relevant transition
- [ ] Secrets encrypted at rest (AEAD); encryption key not in same record
- [ ] Deserialization of untrusted DB/peer data safe (length limits, type checks)
- [ ] File permissions restrictive (0600/0700 class)

## G. Peer protocol (P2P)

- [ ] Messages authenticated (bound to peer swap key / offer identity)
- [ ] First-message identity not first-wins unauthenticated
- [ ] DLEQ, pubkeys, partials validated before state advance
- [ ] DoS: bounded queues, connection limits, timeouts don’t stall all swaps
- [ ] Bind address not unnecessarily public by default
- [ ] Replay / message-for-wrong-swapId rejected

## H. RPC / control plane

- [ ] Auth required for fund-affecting methods
- [ ] No secret exfiltration via status/debug endpoints
- [ ] Parameter validation (amounts, heights, addresses)
- [ ] Idempotency of claim/refund RPC (no footguns)

## I. Privacy and metadata

- [ ] Unnecessary swap tags in tx_extra / memo fields
- [ ] Logs redact secrets and avoid full preimage
- [ ] Offer matching doesn’t leak more than required

## J. Economics / oracle (if pricing automated)

- [ ] Price oracle not trivial to manipulate for unfair rates
- [ ] Min/max amounts and fee accounting cannot drain via rounding
- [ ] Protocol fee path cannot brick refund

## K. Testing and build evidence

- [ ] Unit: adaptor, DLEQ, hashlock, timelock
- [ ] Component: chain client HTLC scripts
- [ ] State machine: refund and restart
- [ ] Negative tests: bad DLEQ, bad partial, wrong hash, expired lock
- [ ] Any production gate tests for “ready” flags

## L. Final report gates

- [ ] All CRITICAL/HIGH have remediations
- [ ] Residual risks listed
- [ ] Scope limitations explicit
- [ ] No “secure” claim without checklist evidence
