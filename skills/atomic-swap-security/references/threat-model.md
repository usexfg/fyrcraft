# Threat Model

## Table of contents

1. Assets
2. Actors
3. Trust boundaries
4. Attack classes
5. STRIDE-style map
6. Griefing vs theft
7. Residual risks that are often accepted

---

## 1. Assets

| Asset | Why it matters |
|-------|----------------|
| Locked escrow (XFG / home) | Principal loss |
| Locked HTLC (CTR) | Principal loss |
| Adaptor secret `t` / preimage | Completing claim; theft if leaked early |
| Spend keys / swap session keys | Direct theft |
| Partial signatures / nonces | Forgery or key leak if mishandled |
| Offer inventory / rates | Economic loss, unfair trades |
| Privacy (linkability) | Surveillance, targeting |

---

## 2. Actors

| Actor | Capabilities |
|-------|----------------|
| **Malicious peer** | Arbitrary P2P messages; refuse steps; race timeouts; front-run claims |
| **Network adversary** | Drop/delay/reorder messages; eclipse if applicable |
| **Malicious/compromised chain RPC** | Lie about balances, inclusion, heights (unless SPV/full node) |
| **Local attacker** | Read disk, memory scraping, log files |
| **Public observer** | Chain analysis; mempool watching |
| **MEV / searcher** | Front-run EVM claims; sandwich if applicable |
| **Insider protocol fee path** | Mis-set fee addresses (governance/ops) |

Assume **malicious peer** by default for atomicity. Assume **untrusted RPC** unless SPV/full verification is proven.

---

## 3. Trust boundaries

```
[Wallet keys] --RPC auth--> [SwapDaemon] --P2P--> [Peer daemon]
       |                        |  \
       |                        |   \-- chain RPC / SPV --> [Foreign chain]
       |                        \-- local DB (secrets at rest)
       \-- user OS
```

Cross each boundary: What is authenticated? What is verified on-chain? What is merely believed?

---

## 4. Attack classes

### 4.1 Theft (CRITICAL)

- Claim both legs by learning `t` early (log leak, plaintext DB, P2P leak)
- Fake `verifyLock` → peer locks real funds against vapor escrow
- Wrong hashlock → attacker-chosen preimage
- Signature/adaptor bug → forge spend without `t`
- Refund race: claim after counterparty timeout window mis-ordered

### 4.2 Permanent lock / denial of funds (CRITICAL/HIGH)

- Timelock ordering inverted
- Unspendable script (wrong pubkey, wrong CLTV unit)
- Nonce desync / state machine brick without refund path
- Contract that cannot refund (Solidity/program bug)

### 4.3 Griefing (MED)

- Force lock then stall until near timeout (capital lockup)
- Spam unauthenticated key exchange / offers
- Slowloris on swap P2P
- Reserve-proof fake without sig verify → fake liquidity

### 4.4 Privacy loss (LOW/MED)

- Same hashlock across chains
- Distinctive tx_extra tags
- Verbose logs and broadcast metadata

### 4.5 Economic (MED/HIGH)

- Oracle manipulation for automated pricing
- Fee calculation draining dust or blocking refunds
- Confirmation games / reorg double-spend of “verified” lock

---

## 5. STRIDE-style map

| Category | Swap examples |
|----------|----------------|
| Spoofing | Unauthenticated peer identity; fake reserve proofs |
| Tampering | Modified DLEQ/partials accepted; DB bit-flips without MAC |
| Repudiation | Missing signed transcripts for disputes (ops) |
| Info disclosure | Plaintext `adaptorSecret`; debug RPC |
| DoS | Unbounded queues; single-threaded accept; RPC floods |
| Elevation | Unauthed RPC claim/refund; binding all interfaces |

---

## 6. Griefing vs theft

| | Griefing | Theft |
|--|----------|-------|
| Goal | Waste time/capital | Steal principal |
| Typical sev | MED | CRITICAL/HIGH |
| Mitigation | Bonds, reputation, shorter offer TTL, DoS limits | Crypto + verifyLock + timelock + secret hygiene |

Do not under-severity griefing that **forces timeout races** into theft (e.g. griefing that only works because timelock margin is zero → treat as HIGH).

---

## 7. Often-accepted residual risks

Document explicitly if accepted:

- Reliance on honest majority full nodes / SPV assumptions
- User operational errors (wrong chain ID, wrong address paste)
- Extreme fee market liveness on congested chains
- Regulatory/compliance non-goals
- Chain consensus failure / deep reorgs beyond designed depth

Acceptance does **not** excuse missing safety margin or missing verifyLock.
