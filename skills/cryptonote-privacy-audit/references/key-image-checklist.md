# Key-Image Audit Checklist (CryptoNote-family)

- [ ] All input types produce key images
- [ ] Intra-tx uniqueness (unordered_set or equivalent)
- [ ] Domain / subgroup check (L * KI == I)
- [ ] Global spentKeys insert on push, erase on pop
- [ ] CommitmentSpend and CommitmentTransfer use same map
- [ ] Collision aborts the entire pushTransaction with rollback of prior inserts
- [ ] Load / index rebuild also inserts from historical commitment spends
- [ ] No alternative path that can spend without recording a key image
