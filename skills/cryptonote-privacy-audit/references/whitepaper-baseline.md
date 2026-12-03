# CryptoNote v2.0 Whitepaper Baseline (Auditor Reference)

Source: CryptoNote v2.0 by Nicolas van Saberhagen, October 17, 2013 (PDF: `/home/ar/Videos/xfgexp/wightpaper.pdf`; extracted text: `/tmp/opencode/wightpaper.txt`).

## Core Properties

1. Unlinkability
   - Requirement: for any two outgoing transactions it must be impossible to prove they were sent to the same person (Okamoto-Ohta; derived by CryptoNote).
   - Mechanism: one-time destination keys derived per payment; no address reuse by design.

2. Untraceability
   - Requirement: for each incoming transaction all possible senders are equiprobable.

3. One-time keys and ring signatures
   - Sender: `P = Hs(rA)G + B`, tx pubkey `R = rG`, one-time secret `x = Hs(aR) + b`.
   - Receiver: recovers spend secret from `(a, b)` and `A, B`.
   - Ring signature: one-time signature over n decoy outputs with equivalent value; `GEN/SIG/VER/LNK` phases; key image `I = xHp(P)`.

4. Appendix A security properties
   - Linkability: n+1 valid signatures with distinct key images must fail.
   - Exculpability: signature with known key must fail.
   - Unforgeability: signature without private keys must fail.
   - Anonymity: signature cannot determine signer index with probability > n in n-member set.

## Implementation vs Baseline

The whitepaper invariants are property-based. An implementation audit should check:

- One-time key derivation consistency (no reuse, no fixed bases).
- Ring signature generation/verification correctness (random nonce use, elliptic-curve validity, hash computations).
- Key image construction and global spent-set (LNK) enforcement.
- Any substituted algorithm must still satisfy Appendix A properties.

## Derivative Extensions

For Fuego/HEAT/flatcoin/commitment systems, treat mint-burn, commitment spend, CD interest, AMM/LP and reorg snapshot checks as Layer 1 and cite the specific extension rather than reading them as whitepaper requirements.
