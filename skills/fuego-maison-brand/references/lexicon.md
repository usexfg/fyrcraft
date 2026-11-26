# Lexicon — Engineering → House

Live rename table. Enforce in every UI audit. Append, never remove without review.

| Engineering | House | Notes |
|-------------|-------|-------|
| Hearth AMM Swap | **The Hearth Floor** | Floor = trading floor + heritage hearth |
| Deposit | **Reserve** | You reserve, you don't deposit |
| Send / Transfer | **Convey** | Private conveyance, not broadcast |
| Balance | **Holdings** | What the house holds |
| Transaction History | **Ledger** | Timeless record |
| Swap / Atomic Swap | **Exchange** / **Private Exchange** | "Atomic" is engineering |
| Staking / Yield | **Accrual** | Quiet compounding |
| Wallet | **Vault** (custody) / **Atelier** (creation) | Context-dependent |
| Block Explorer Link | **Provenance** | Where it came from |
| Fee | **Tribute** | Small, acknowledged, not hidden |
| Address | **Coordinates** | Where to convey |
| Seed Phrase | **Master Key** | Never "seed" to customer |
| Confirmations | **Confirmations** | Keep — but style as orbs, not numbers shouting |
| SPV Verified | **Verified** | Drop the acronym |
| Refund | **Return** | Softer, more dignified |
| Failed | **Unsettled** | Not failure — not yet settled |

Usage: grep audit should flag leaked engineering terms on customer surfaces.

```bash
# Example audit
rg -n "Atomic Swap|Staking|Seed Phrase" lib/screens lib/widgets
```

## Preferred Vocabulary

Reach for these before inventing a term: maison, atelier, caliber, complication, finishing, limited series, salon, guardianship, continuity, discretion, sovereign privacy, permanent value.

## Naming Rules

- Fuego is the house. XFG is the coin symbol/ticker only — never the name of the house, bank, or company.
- The bank is Fuego Reserve. "Bank of XFG" and "Obsidian Reserve" are rejected. "Maison deXFG" is rejected.
- Avoid speculative and retail-crypto jargon (`🚀`, `LFG`, `degen`, `fam`, `DeFi`, `Web3` are known examples — the list is not exhaustive) and direct competitor comparisons.
