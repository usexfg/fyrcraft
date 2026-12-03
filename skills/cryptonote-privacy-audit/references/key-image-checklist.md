# Key-Image Audit Checklist (CryptoNote-family)

Layer 0 — CryptoNote v2.0 whitepaper requirements (mandatory):

- [ ] All input types produce key images
- [ ] Intra-tx uniqueness (unordered_set or equivalent)
- [ ] Domain / subgroup check (L * KI == I) — implementation hardening on top of the whitepaper requirement
- [ ] Global spentKeys insert on push, erase on pop

Layer 1 — Derivative / implementation-layer checks (apply when the target uses commitment, swap escrow or future spend types):

- [ ] CommitmentSpend and CommitmentTransfer use same spentKeys map as ordinary KeyInputs
- [ ] Collision aborts the entire pushTransaction with rollback of prior inserts
- [ ] Load / index rebuild also inserts from historical commitment spends
- [ ] No alternative path that can spend without recording a key image
