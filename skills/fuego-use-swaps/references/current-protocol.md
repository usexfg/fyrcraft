# Source baseline — 2026-10-05

Use this as a pinned development baseline. Verify the installed wallet, network, activation height, and live quote before acting. Source presence does not prove deployment.

| Item | Verified source baseline |
| --- | --- |
| Hearth | Constant-product AMM with a funded limit-order overlay; block-time execution at live pool spot price. Old VWAP/CLOB narrative is retired in AGENTS.md. |
| Hearth taker fee | 100 bps total; 70% of that fee to CD yield, 30% maker/LP allocation. Confirm quote output denomination and rounding. |
| HEAT mint | XFG is consumed to mint HEAT with current protocol pricing. Premium constant is zero. Minting is irreversible; buying HEAT through Hearth is a separate operation. |
| HEAT reference | `HEAT_PEG_USD = 1.58` is a reference, not a guaranteed market price or fiat redemption promise. The configuration still documents an FCI adjustment TODO; verify the active consensus and RPC path before claiming an operating CPI adjustment. |
| HEAT units | Seven decimal places; 10,000,000 atomic units per HEAT. Legacy 10M-to-1 XFG conversion is not the current mint formula. |
| CDs | Lock already held HEAT, not XFG. Mainnet tiers 6, 18, 36, 72 epochs; an epoch is 900 blocks, nominally five days at 480 seconds per block. Use block heights for maturity. |
| CD returns | Fee-derived base interest is bounded by maturity. A reserve-funded floor uses `CD_YIELD_FLOOR_RATE = 111` with 1e6 precision. An underfunded reserve can produce a haircut; do not promise a floor payout or fixed APY. |
| Atomic fees | Configured 100 bps per charged Fuego leg. AGENTS.md describes initiation plus claim; establish actual signed quote fees and refund treatment. Distribution is 69/11/20 to CD yield/bonus vault/treasury. External chain costs remain separate. |
| Privacy | Never infer hidden amounts, unlinkable subaddresses, or indistinguishable external-chain activity from the presence of ring signatures. The FFI skill records linkable subaddresses and ABI/security debt. |

## Resolve disagreements

Treat executed implementation and network activation as stronger evidence than narrative documentation. `DEPOSIT_ARCHITECTURE.md`, archived RAG material, the old GUI skill, and some AGENTS.md descriptions disagree with newer constants or code. Specifically reject XFG CDs, 80/20 swap routing, guaranteed duration-tier bonuses, fixed legacy mint conversions, and an automatic one-epoch CD term.

Inspect fee deductions, vault payout limits, and mint pricing in source before doing arithmetic. Never turn this table into a substitute for a live quote. Separate the DIGM music project from a similarly named monetary asset; retrieve each project's actual source.

## Primary sources

- [Suite configuration](https://github.com/usexfg/fuego-suite/blob/a36eccb5b246e2a9dbdcc9285ae35ac6a4012b98/src/CryptoNoteConfig.h)
- [Suite consensus](https://github.com/usexfg/fuego-suite/blob/a36eccb5b246e2a9dbdcc9285ae35ac6a4012b98/src/CryptoNoteCore/Blockchain.cpp)
- [CD calculation](https://github.com/usexfg/fuego-suite/blob/a36eccb5b246e2a9dbdcc9285ae35ac6a4012b98/src/CryptoNoteCore/Currency.cpp)
- [Suite operating instructions](https://github.com/usexfg/fuego-suite/blob/a36eccb5b246e2a9dbdcc9285ae35ac6a4012b98/AGENTS.md)
- [Valise FFI source skill](https://github.com/usexfg/fuego-valise/blob/75034c0c2715562ebfad6438cadedaaadb1b402a/.claude/skills/fuego-ffi/SKILL.md)
