# Supply Conservation Checklist

Scope: derivative / extension checklist (Layer 1). Mint-burn, HEAT/flatcoin, AMM/LP, CD interest and reorg restore are Fuego-style extensions over CryptoNote, not strict CryptoNote v2.0 whitepaper requirements.

- [ ] Mint: heatMinted <= floor(burned / price); amounts re-derived from tx
- [ ] Claim: fee-only, proportional to LP shares * accumulated fees
- [ ] CD interest: capped by fee pool + vault partition
- [ ] Ordinary balance: heat/XFG/LP conserved except explicit mint/claim paths
- [ ] pushTransaction increments supply only on valid mint outputs
- [ ] popTransaction decrements the same amounts
- [ ] Epoch boundary: full EpochStateSnapshot of all supply-related counters
- [ ] popBlock restores snapshot when height matches
- [ ] BankingIndex burned amounts re-synced after rollback
- [ ] No path that increases supply without corresponding burn or authorized mint
