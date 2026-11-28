# Chain Families — HTLC & Client Audit Notes

## Table of contents

1. Cross-cutting rules
2. Bitcoin-like (BTC, BCH, LTC, DOGE, DASH, KMD, DCR, ZEC transparent…)
3. EVM (ETH, L2s, BSC, Polygon, Avalanche C-Chain, …)
4. CryptoNote / Monero-class (XMR, XFG home leg, Zano…)
5. Solana
6. Other (Tron, TON, Substrate…)
7. Adding a new chain client

---

## 1. Cross-cutting rules

For every chain client implementing `lock / verifyLock / claim / refund / tryExtractClaimedSecret`:

1. **verifyLock is the load-bearing function** — amount, asset, receiver, hashlock, refund path, timeout, confirmations
2. **Hash function must match program** — see hashlock table in crypto-invariants
3. **Timeout unit** — blocks vs absolute locktime vs timestamp vs slot; document and convert to wall-clock for ordering
4. **Finality** — probabilistic (PoW) vs economic (PoS); set `requiredConfirmations` accordingly
5. **Fee / dust** — claim must remain possible; refund must not require more than locked minus dust rules
6. **Address network** — mainnet/testnet version bytes; never accept wrong network silently

---

## 2. Bitcoin-like

### Script pattern (typical Fuego-style P2SH)

```
OP_IF
  OP_SHA256 <hashlock> OP_EQUALVERIFY
  <recipient_pubkey> OP_CHECKSIG
OP_ELSE
  <locktime> OP_CHECKLOCKTIMEVERIFY OP_DROP
  <refund_pubkey> OP_CHECKSIG
OP_ENDIF
```

### Audit focus

- [ ] `OP_SHA256` vs `OP_HASH160` consistency with `bchHashLockHex`-class helpers
- [ ] CLTV: nLockTime vs nSequence; transaction locktime fields set correctly on refund
- [ ] BIP143 (SegWit) vs legacy sighash — signing path must match UTXO type
- [ ] Malleability: prefer SegWit where available for claim/refund txids
- [ ] P2SH redeemScript exactly matching funded output
- [ ] `verifyLock`: outpoint amount, scriptPubKey hash, CSV/CLTV value
- [ ] Extract preimage from claim scriptSig/witness stack position
- [ ] Min relay fee / RBF policy doesn’t strand claims

### Fork-specific

| Coin | Notes |
|------|--------|
| BCH | Different sig hashing (BIP143-like / fork id); cashaddr |
| DOGE/DASH | Often pre-SegWit assumptions; fee markets differ |
| DCR | Decred script/treasury differences — do not copy BTC script blindly |
| ZEC transparent | Transparent only unless shielded path explicitly designed |
| KMD | May inherit BTC-like scripts with chain-specific RPC |

---

## 3. EVM

### Contract HTLC (typical)

`newContract(receiver, hashlock, timelock)` → `claim(preimage)` / `refund()`

Solidity often: `keccak256(abi.encodePacked(preimage)) == hashlock`

### Audit focus

- [ ] Exact hash and preimage encoding (`bytes32` vs dynamic `bytes`)
- [ ] Timelock: `block.timestamp` vs `block.number` — compare wall-clock correctly
- [ ] Reentrancy on claim/refund (checks-effects-interactions)
- [ ] Token vs native ETH: `transfer`/`call` value; ERC20 `approve` races; fee-on-transfer tokens
- [ ] Contract address chain ID; user cannot point at wrong deployment
- [ ] Event logs used for extract include full preimage
- [ ] MEV: claim front-running (usually OK if only rightful preimage holder benefits; ensure no third-party grief with partial info)
- [ ] Proxy/upgradeable contracts: who can upgrade? (prefer non-upgradeable HTLC)

### L2s (Optimism, etc.)

- Withdrawal finality delays if bridging; for **same-L2** HTLC use L2 block time
- Sequencer censorship → extend safety margins

---

## 4. CryptoNote / Monero-class

### Characteristics

- No Bitcoin-style script HTLC on standard outputs
- Swaps use **adaptor signatures**, multisig/MuSig-style constructs, or specialized spend paths
- Ring signatures / stealth addresses: collaborative spends need careful key image handling

### Audit focus

- [ ] Adaptor + DLEQ correctness on Ed25519
- [ ] Escrow output is standard-looking key output to aggregate key (privacy)
- [ ] View/spend separation: daemon does not exfiltrate spend key via logs
- [ ] Unlock time / block maturity rules
- [ ] Peer collaborative rounds: partial key images, nonces persisted correctly
- [ ] Cross-curve to BTC/EVM: secret `t` used as **preimage bytes** on foreign HTLC must match scalar encoding used in DLEQ/adaptor

### XFG home leg (Fuego)

- MuSig2 joint key funding
- Adaptor pre-sigs + optional collaborative ring path
- Protocol fee outputs must not break refundability

---

## 5. Solana

### Audit focus

- [ ] Program PDA derivation seeds bind swap ids correctly
- [ ] Hash function (often keccak256) matches client `solHashLockHex`
- [ ] Account ownership checks; signer privileges
- [ ] Rent exemption; reclaim paths
- [ ] Clock sysvar for timeouts
- [ ] Instruction data encoding stable across program upgrades
- [ ] Extract secret from claim instruction data / inner instructions

---

## 6. Other families

| Family | Focus |
|--------|--------|
| **Tron** | TVM similar to EVM but fee/energy model; address formats |
| **TON** | FunC contracts; different message model; timeout semantics |
| **Substrate** | Extrinsic encoding; runtime version; SS58 |
| **Sia** | File contract heritage — use project-specific HTLC notes |

When unsure, open the on-chain program/script **first**, then reverse the client.

---

## 7. Adding a new chain client (security gate)

Before marking a chain production-ready:

1. Document: hash function, timeout unit, finality, address format, RPC trust
2. Implement full `IChainClient` surface including `tryExtractClaimedSecret`
3. Unit tests for script/ABI lock→claim→refund with fixed vectors
4. Wire `timelockOrderingOk` / block-time entry for the `SwapPair`
5. Hash helper in `SwapHashLock` (or equivalent) — **no silent reuse of wrong H**
6. Negative tests: wrong amount, wrong hash, early refund fail, late claim fail
7. Run atomic-swap audit checklist sections C–E on the new code only + integration points
8. Explicit residual: RPC trust vs SPV

Do not ship “lock only” stubs that return success without verify.
