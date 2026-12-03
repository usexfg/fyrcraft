---
name: cryptonote-privacy-audit
description: Specialized security and privacy audit skill for CryptoNote-family privacy coins and derivatives (Fuego, Monero-like). Audits against the CryptoNote v2.0 whitepaper baseline first (untraceability, unlinkability, one-time ring signatures, key images, double-spend prevention, Appendix A properties), then applies derivative-layer checks for Fuego-suite mint/burn/flatcoin, BankingIndex, EpochStateSnapshot, HEAT/CD, AMM/LP and economic invariants. Use when auditing Fuego-suite, CryptoNote core, key images, double-spend prevention, reorg safety, privacy-coin supply or network privacy.
license: MIT
metadata:
  version: "2.1"
  type: domain-audit
  focus: cryptonote, privacy-coin, key-image, supply-conservation
---

# CryptoNote / Privacy-Coin Security & Privacy Audit

Use this skill for deep review of CryptoNote-based codebases (Fuego-suite, historical Monero/Bytecoin derivatives, custom privacy coins using ring signatures + key images + commitments).

## Audit Layers

Always run in this order.

### Layer 0 — CryptoNote v2.0 Whitepaper Baseline (mandatory)

Source: CryptoNote v2.0 (Nicolas van Saberhagen, October 17, 2013). Full formulas and Appendix A property mapping live in `references/whitepaper-baseline.md`.

#### 1. Unlinkability

- Requirement (whitepaper): for any two outgoing transactions it must be impossible to prove they were sent to the same person.
- Verify one-time destination key derivation: sender computes `P = Hs(rA)G + B`, publishes tx pubkey `R = rG`; receiver recovers spend secret `x = Hs(aR) + b`.
- Verify no address reuse and no recipient metadata tying payments together; each payment should use a unique one-time output key by default.

#### 2. Untraceability

- Ring signatures (`GEN`, `SIG`, `VER`, `LNK`) over n decoy outputs of equivalent value.
- Anonymity set ≥ n+1; n semantics: n=1 → ~50% spend risk, n=99 → ~1%, n=0 → spender revealed. Size grows O(n+1); anonymity cost is fee-driven.
- Mint/verify must use equivalent signatures and reject malformed elliptic-curve data; deterministic hash functions (`Hs`, `Hp`) used as specified.

#### 3. Double-Spend Prevention / Key Images

- Key image: `I = xHp(P)`; `Hp` deterministic and linearizing-preventing (no fixed base weakness).
- Appendix A properties required for acceptance: linkability, exculpability, unforgeability, anonymity.
- Implementation must hold: unique key image per spend; intra-tx uniqueness; global spent set insert-on-push / erase-on-pop.

### Layer 1 — Derivative / Extension Invariants (apply only when the target uses extensions)

Apply these checks only when the audited codebase implements a derivative beyond the CryptoNote v2.0 baseline (commitments, flatcoin, AMM, CDs, orderbook, swap escrow, future spend types).

#### 1. Spend-Path Completeness for Extended Input Types

- Every spendable input type introduced by the derivative (CommitmentSpend, CommitmentTransfer, SwapEscrow, MultisignatureInput, future types) must produce and validate a unique key image through the same global spent set used by Layer 0.
- Intra-transaction uniqueness must hold across mixed input types.
- Domain check: key image must satisfy `scalarmultKey(keyImage, L) == I` (implementation hardening; reject invalid subgroup elements).
- On push: insert into spentKeys; on collision fail and roll back prior inserts. On pop: erase corresponding key images with consistency asserts.
- No alternative path (pool, RPC, deserialization, alt-chain, orderbook) may authorize spending without recording a key image.

#### 2. Supply Conservation (Mint / Burn / Claim / Reorg)

- HEAT (or equivalent flatcoin) mint: heatMinted <= floor(actualXfgBurned / redemptionPrice). Re-derive amounts from on-chain inputs/outputs; do not trust wallet declarations alone.
- Over-burn is non-inflationary; under-burn or over-mint must be rejected.
- AMM / LP claims: fee-only proportional to accumulatedLpFees * (claimShares / totalLpShares). Never drain full reserves without burning shares.
- CD / deposit interest claims: capped by fee-pool + vault available balance.
- Per-asset balance checks: for ordinary txs inAssets.heat == outAssets.heat (and equivalent for XFG/LP).
- Reorg / popBlock: full EpochStateSnapshot restore of m_heatSupply, heatOnDeposit, fee pools, treasury slices, AMM reserves, TWAP, BankingIndex burned amounts, and CommitmentIndex.
- Bounded snapshot window is a residual risk for very deep reorgs.

#### 3. Commitment and Privacy Paths

- Commitment spends must verify ring signatures against the correct set of commitment outputs.
- Reject rings where all members are burned outputs.
- Term / amount validation on deposits and unlocks.
- BankingIndex is single source of truth for burned XFG; rescan path on empty index is acceptable recovery.
- Eternal Flame / burned tracking must stay consistent with Currency after rollback.

#### 4. Network & RPC Surface

- Restricted RPC / localhost binding for wallet and sensitive endpoints.
- No plaintext spend/view keys or mnemonics returned on public interfaces.
- Dandelion++ or equivalent propagation where claimed.
- P2P / orderbook / limit-deposit ownership proofs must not rely on keys-in-extra.

## Audit Workflow

1. Establish layer: plain CryptoNote v2.0 baseline, or CryptoNote derivative with extensions (commitments, flatcoin, AMM, CDs, orderbook)? Run mandatory Layer 0 checks always; run Layer 1 checks only if the target implements extensions.
2. Whitepaper baseline: verify one-time keys, ring-sig/LNK behaviour, key images and Appendix A properties against code.
3. Confirm key-image insertion/erasure paths for every input variant.
4. Trace every mutation of m_heatSupply / equivalent supply counters through pushTransaction, popTransaction, pushBlock, popBlock, and epoch boundary handling.
5. Verify fee-only claim math and vault/fee-pool caps.
6. Check for missing reverse paths in popBlock (compare against EpochStateSnapshot fields).
7. Review any auth-tag / mint-auth validation for re-derivation of amounts.
8. Cross-check against general crypto skills (Ed25519, constant-time, secret-scan) and web3-audit-skills patterns for economic attacks.

## Finding Reporting Format

Every privacy/consensus finding must state:

1. Invariant violated (Layer 0 property or Layer 1 derivative check).
2. Evidence: file, line range, function, exact condition.
3. Affected code path (pool / block connect / pop / RPC / deserialization / alt-chain).
4. Exploitability: preconditions, attacker model, impact on untraceability/unlinkability/double-spend/supply.
5. Severity and confidence.

## Residual High-Risk Areas

- Complexity of multi-accumulator state under adversarial reorg + mixed tx types.
- Bounded epoch snapshot retention.
- Pool-rate dependence of mint ratio (economic, not pure cryptographic).
- Any future input type that bypasses the shared spentKeys map.
- Orderbook / limit-deposit ownership if still using weak proofs.

## References

See references/ for additional checklists and CryptoNote-specific notes. Combine with web3-audit-skills, senior-security, and crypto (OWASP A02) skills for full coverage.
