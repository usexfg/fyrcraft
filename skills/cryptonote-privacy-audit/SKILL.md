---
name: cryptonote-privacy-audit
description: Specialized security and privacy audit skill for CryptoNote-family privacy coins and derivatives (Fuego, Monero-like). Focuses on key-image uniqueness for all spend types, supply conservation across mint burn claim and reorg, commitment spends, ring signatures, BankingIndex and EpochStateSnapshot integrity, HEAT-style flatcoin mint paths, and network-layer privacy. Use when auditing Fuego-suite, CryptoNote core, key images, double-spend prevention, reorg safety, or privacy-coin economic invariants.
license: MIT
metadata:
  version: "1.0"
  type: domain-audit
  focus: cryptonote, privacy-coin, key-image, supply-conservation
---

# CryptoNote / Privacy-Coin Security & Privacy Audit

Use this skill for deep review of CryptoNote-based codebases (Fuego-suite, historical Monero/Bytecoin derivatives, custom privacy coins with ring signatures + key images + commitments).

## Core Invariants to Verify

### 1. Key-Image Uniqueness (Double-Spend Prevention)

- Every spendable input type (KeyInput, TransactionInputCommitmentSpend, TransactionInputCommitmentTransfer, MultisignatureInput) must produce a unique key image.
- Intra-transaction uniqueness: no two inputs in the same tx share a key image.
- Global uniqueness: `have_tx_keyimg_as_spent` / spentKeys map must reject any previously seen key image.
- Domain check: key image must satisfy scalarmultKey(keyImage, L) == I (reject invalid subgroup elements).
- On pushTransaction: insert into spentKeys; fail and roll back prior inserts on collision.
- On popTransaction / popBlock: erase corresponding key images with consistency asserts.
- Commitment spends and transfers must use the same spentKeys map as ordinary KeyInputs.

### 2. Supply Conservation (Mint / Burn / Claim / Reorg)

- HEAT (or equivalent flatcoin) mint: heatMinted <= floor(actualXfgBurned / redemptionPrice). Re-derive amounts from on-chain inputs/outputs; do not trust wallet declarations alone.
- Over-burn is non-inflationary; under-burn or over-mint must be rejected.
- AMM / LP claims: fee-only proportional to accumulatedLpFees * (claimShares / totalLpShares). Never drain full reserves without burning shares.
- CD / deposit interest claims: capped by fee-pool + vault available balance.
- Per-asset balance checks: for ordinary txs inAssets.heat == outAssets.heat (and equivalent for XFG/LP).
- Reorg / popBlock: full EpochStateSnapshot restore of m_heatSupply, heatOnDeposit, fee pools, treasury slices, AMM reserves, TWAP, BankingIndex burned amounts, and CommitmentIndex.
- Bounded snapshot window is a residual risk for very deep reorgs.

### 3. Commitment and Privacy Paths

- Commitment spends must verify ring signatures against the correct set of commitment outputs.
- Reject rings where all members are burned outputs.
- Term / amount validation on deposits and unlocks.
- BankingIndex is single source of truth for burned XFG; rescan path on empty index is acceptable recovery.
- Eternal Flame / burned tracking must stay consistent with Currency after rollback.

### 4. Network & RPC Surface

- Restricted RPC / localhost binding for wallet and sensitive endpoints.
- No plaintext spend/view keys or mnemonics returned on public interfaces.
- Dandelion++ or equivalent propagation where claimed.
- P2P / orderbook / limit-deposit ownership proofs must not rely on keys-in-extra.

## Audit Workflow

1. Locate Core.cpp, Blockchain.cpp, HeatMintEngine (or equivalent), BankingIndex, CommitmentIndex, AmmPool.
2. Confirm key-image insertion/erasure paths for every input variant.
3. Trace every mutation of m_heatSupply / equivalent supply counters through pushTransaction, popTransaction, pushBlock, popBlock, and epoch boundary handling.
4. Verify fee-only claim math and vault/fee-pool caps.
5. Check for missing reverse paths in popBlock (compare against EpochStateSnapshot fields).
6. Review any auth-tag / mint-auth validation for re-derivation of amounts.
7. Cross-check against general crypto skills (Ed25519, constant-time, secret-scan) and web3-audit-skills patterns for economic attacks.

## Residual High-Risk Areas

- Complexity of multi-accumulator state under adversarial reorg + mixed tx types.
- Bounded epoch snapshot retention.
- Pool-rate dependence of mint ratio (economic, not pure cryptographic).
- Any future input type that bypasses the shared spentKeys map.
- Orderbook / limit-deposit ownership if still using weak proofs.

## References

See references/ for additional checklists and CryptoNote-specific notes. Combine with web3-audit-skills, senior-security, and crypto (OWASP A02) skills for full coverage.
