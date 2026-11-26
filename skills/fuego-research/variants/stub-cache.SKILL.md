---
name: fuego-research
description: Maintain accurate technical awareness of the Fuego Suite, Bank of XFG, XFG, HEAT flatcoin, Hearth Exchange, DIGM audio platform, PARA, C0DL3 related components, and privacy invariants. Use when drafting communications, proposals, audits, or technical descriptions involving any of these systems. Triggers on Fuego, XFG, HEAT, DIGM, Bank of XFG, Paradio, CryptoNote privacy banking, or related stack questions.
---

# Fuego Research

## Purpose

Provide reliable, up-to-date technical grounding for any work involving the Fuego ecosystem so that descriptions remain accurate and appropriately scoped. Never invent features.

## Core Stack Summary

- **Fuego / fuego-suite**: CryptoNote-based privacy blockchain and p2p sovereign banking network. Ring signatures, dynamic ring size (32/16/8), sub-addresses, Fire Aliases (8-char on-chain @aliases). ASIC-resistant PoW. GitHub: usexfg/fuego-suite. Website resources at usexfg.org and docs.usexfg.org.

- **XFG**: Native privacy cryptocurrency of the Fuego network. Minted via block reward to miners.

- **HEAT (HΞ∆T)**: XFG-colored algorithmic flatcoin. Minted by burning XFG. Target purchasing-power peg approximately $1.58 (inflation-adjusted from 2009 baseline). Used for Certificates of Deposit (CDs) that earn protocol-fee yield, and as gas/utility in related layers.

- **Hearth Exchange**: Block-discrete on-chain CLOB/AMM hybrid with adaptive-spread liquidity bands. Clears at VWAP each block. Supports XFG/HEAT trading and fee routing into CD yield/treasury.

- **Certificates of Deposit (CDs)**: Epoch-locked HEAT deposits (~5-day epochs) that earn yield from protocol fees. Protocol-owned treasury manages collateral and payments.

- **Atomic Swaps (swapxfg / DeXFG)**: Cross-chain swaps via COMIT protocol + adaptor signatures / DLEQ so that swap transactions remain indistinguishable from ordinary private XFG transactions.

- **DIGM**: Decentralized independent artist discovery, curation, and audio-catalogue marketplace + hosting platform. Privacy-preserving payments via Fuego/XFG. Supports FLAC albums, Opus streaming, curator playlists, Paradio music programming, and PARA token rewards for artists/listeners/curators. Alpha stage. Free premium access when holding sufficient XFG/HEAT. Immutable marketplace characteristics. GitHub: usexfg/DIGM.

- **Bank of XFG**: Framing of the Fuego network as a sovereign private banking layer (secure storage of value, untraceable transfers, on-chain yield via CDs, atomic swaps).

- **Additional notes**: C0DL3 appears in related development as a rollup/gas context where HEAT can serve as gas. PARA is the reward/gas token associated with DIGM activity. Network supports pluggable privacy transports (I2P/Tor research).

## Usage Rules

When describing DIGM or Fuego capabilities in external communications:

- Stick to publicly verifiable or user-confirmed features.
- Prefer concrete mechanics (ring signatures, burn-to-mint HEAT, curator playlists + Paradio, client-side encryption intent) over marketing language.
- For storage discussions: DIGM requires durable encrypted hosting of audio catalogues with efficient retrieval for streaming playlists. External decentralized storage (e.g. Sia) can serve as the primary layer; internal seeding bounties and lite-client peer caching can complement for performance and cost.
- Always note current stage (DIGM alpha) when relevant to credibility.
- Cross-check live GitHub or docs.usexfg.org if the claim is time-sensitive or newly added.

## References

Load references/ files only when deeper detail on a specific subsystem is required. Keep primary answers grounded in the summary above.
