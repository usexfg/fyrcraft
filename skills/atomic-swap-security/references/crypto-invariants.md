# Crypto Invariants (Adaptor · DLEQ · MuSig2 · Hashlock)

## Table of contents

1. Notation
2. Adaptor signature invariants
3. DLEQ invariants
4. MuSig2 / nonce invariants
5. Hashlock / preimage invariants
6. Point and scalar validation
7. Domain separation
8. Extract and adapt correctness
9. Memory and serialization
10. Test obligations

---

## 1. Notation

- `G` — group generator (curve-specific)
- `t` — adaptor secret (scalar); also HTLC preimage bytes when hybrid
- `T = t·G` — adaptor point
- `H` — hash used by **counterparty HTLC program** (not necessarily the curve hash)
- `P` — spend key / MuSig2 aggregate key
- `presig` — adaptor pre-signature
- `sig` — completed Schnorr (or scheme) signature

---

## 2. Adaptor signature invariants

### Soundness

1. **Pre-sig verify ⇒ adapt works:** If `check_adaptor(presig, P, T, m)` holds and `T = t·G`, then `adapt(presig, t)` yields `sig` accepted by normal `verify(sig, P, m)`.
2. **Extract works:** Given valid `presig` for `(P, T, m)` and valid `sig` for `(P, m)` related by adaptation, `extract(presig, sig) = t` (or `±t` if scheme has sign ambiguity — must be handled consistently with `T`).
3. **No free lunch:** Valid `presig` alone must not allow completing a spend without knowledge of `t` or collusion that effectively reveals `t`.

### Audit checks

- [ ] Challenge hash input order matches verify and sign (prefix, R, P, m, T inclusion rules)
- [ ] Whether `T` is added to nonce commitment vs offset on `s` matches both sides of the API
- [ ] Low-S / high-S / torsion handling cannot desync extract vs adapt
- [ ] Message `m` is the **actual** tx sighash/prefix used on broadcast (not a different template)
- [ ] Refund pre-sigs are not mistakenly adaptor-bound (or are bound as designed)

### Fuego-shaped notes (Ed25519)

Home adaptor (`src/crypto/adaptor.*`) uses Fuego Schnorr layout. Secp256k1 paths (Rust `fuego-swapd-adaptor`, BTC-family) are a **different** group — do not mix scalars across curves without an explicit bridge.

---

## 3. DLEQ invariants

**Statement:** Prove knowledge of `x` s.t. `A = x·G` and `B = x·P` for public `A, B, P`.

### Soundness / zero-knowledge (engineering bar)

- [ ] Challenge = hash(domain ‖ points in fixed order); domain string constant and unique (`FuegoDLEQ`-class)
- [ ] Verification recomputes commitments from `(challenge, response)` and checks challenge equality (Fiat–Shamir)
- [ ] Rejects invalid encodings before group ops
- [ ] Rejects identity / small-order points for `A`, `B`, `P` (and base)
- [ ] Prover uses fresh random `k` from CSPRNG; never reused

### Swap binding

DLEQ must bind the **same** `t` that:

1. Defines `T` used in adaptor sessions, and  
2. Hashes to the HTLC hashlock under `H`

If protocol sends `Q = t·base` alongside `T`, verify DLEQ on the exact bases documented in `adaptor_verify_adaptor` / peer message fields — wrong `base_point` is a critical soundness footgun.

---

## 4. MuSig2 / nonce invariants

| Invariant | Failure mode |
|-----------|--------------|
| Secret nonce used once | Key leakage / forgeable partials |
| Nonce not regenerated after send | Peer holds old R; your new k breaks aggregation |
| Session init message frozen | Sighash mismatch → unspendable or wrong spend |
| Peer partial verified | Garbage in → stuck or false “ready” state |
| Signer indices fixed (Alice=0, Bob=1) | Key agg mismatch → wrong escrow P |
| Aggregate key used for funding | Funded wrong address |

**Restart resilience:** Persist Round-1 material; never re-roll after `ringOurRound1Sent` / nonce sent flags.

---

## 5. Hashlock / preimage invariants

```
hashlock_bytes = H_chain( preimage_bytes )
preimage_bytes = canonical_32_bytes(t)   # define endianness!
```

| Chain family | Typical `H_chain` |
|--------------|-------------------|
| Bitcoin-like P2SH HTLC (many Fuego clients) | single `SHA256` (`OP_SHA256`) |
| Some Lightning-style | RIPEMD160(SHA256) / HASH160 |
| EVM HashedTimelock | `keccak256(preimage)` |
| Solana xfg_htlc-style | `keccak256(preimage)` |
| Monero adaptor-only | may not use hashlock on XMR leg |

**Critical bugs:**

- Committing `H(T)` or hash of compressed pubkey instead of `H(t)`
- Using Keccak on a chain that checks SHA256
- Hex vs raw bytes double-encoding before hash
- Zero secret / empty secret accepted

**Claim extract:** Parsing claim tx must recover the **exact** preimage bytes the HTLC consumed, then map to scalar `t` consistently.

---

## 6. Point and scalar validation

Before any proof verify, partial verify, or key agg:

- [ ] Decompress/decode succeeds
- [ ] Not identity
- [ ] Not small-order / torsion (cofactor considerations on Ed25519)
- [ ] Scalar in valid range (non-zero where required; reduced mod ℓ)
- [ ] Reject all-zero secrets for `t` and signing keys

Identity `T` can make “adaptor” degenerate; small-order points enable subgroup attacks.

---

## 7. Domain separation

Distinct domains for:

- DLEQ challenge
- Adaptor / Schnorr challenge
- MuSig2 nonce and coefficient hashes
- Application-level offer/message signatures

Colliding tags across protocols can enable cross-protocol transcript attacks. Prefer explicit UTF-8/domain strings unique to Fuego swap crypto.

---

## 8. Extract and adapt correctness

**Round-trip tests must exist** (unit, not only e2e):

1. `generate t` → `T`
2. `presig = adaptor_sign(..., T)`
3. `assert verify_presig`
4. `sig = adapt(presig, t)`
5. `assert verify(sig)`
6. `t' = extract(presig, sig)` → `t' == t` (or consistent absolute value + re-derive `T`)

Also test:

- Wrong `T` fails verify
- Wrong message fails
- Tampered presig fails
- Extract fails cleanly on unrelated sig

---

## 9. Memory and serialization

- Zeroize: `t`, secret nonces, partial secret material after use
- Never log secrets (hex dumps of “debug swap state” often leak)
- Encrypted at rest: AEAD; key from wallet/daemon secret **not** stored next to ciphertext
- Serialization format versioning so field reorders don’t drop encryption

---

## 10. Test obligations (minimum for claim “crypto OK”)

| Test | Covers |
|------|--------|
| Adaptor round-trip | adapt/extract |
| DLEQ true/false | soundness basics |
| Hashlock vector per chain | H_chain match |
| Timelock wall-clock fixtures | ordering |
| State machine refund after peer silence | atomicity refund |
| Nonce reuse guard | hard fail |
| Secret encryption MAC reject | at-rest |

Absence of these tests for modified code → raise at least MED “coverage gap” with the invariant left untested.
