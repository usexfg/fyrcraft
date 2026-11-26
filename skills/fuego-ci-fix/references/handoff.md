# Source-layer hand-off contract

When `ci_doctor.py classify` returns `layer: "source"`, this skill stops. The
workflow did its job; the defect is in the code. Hand off to
**fuego-orchestrator**, which routes to the domain skill that owns the defect.

## Why the boundary exists

A compiler error inside a `run:` step is the single most misroutable CI failure.
Every generic "Process completed with exit code 1" looks identical from the
outside, so the tempting move is to change the workflow — swap the compiler,
drop the target, add `|| true`. That converts a visible defect into an invisible
one and, in a consensus codebase, a visible defect into a consensus bug.

The classifier resolves this by rank: a source signature always outranks the
generic exit-code signature, and the evidence line is always shown so the
routing is auditable rather than asserted.

## What to send

Verbatim evidence, never a paraphrase. A domain skill cannot route on
"something in swaps broke".

```
CI failure is source-layer, not workflow-layer.
repo:       usexfg/fuego-suite            # or usexfg/fuego-valise
workflow:   .github/workflows/check.yml
job:        build-ubuntu24
step:       Build
command:    cmake --build build -j$(nproc)
evidence:   src/SwapDaemon/SwapTypes.h:161:20: error: 'ZEC' is not a member of 'XfgSwap::SwapPair'
                      |   case SwapPair::ZEC:
classifier: layer=source owner_skill=fuego-swaps confidence=high
reproduce:  cmake -B build -DCMAKE_BUILD_TYPE=Release -DUSE_VENDORED_SECP256K1=OFF -G Ninja
            cmake --build build -j$(nproc)
route to:   fuego-swaps
```

For a test failure include the failing assertion and the exit code, not just the
binary name. For a link failure include the undefined symbol and the object or
static library that should have provided it.

## Routing table

The classifier's `owner_skill` is a proposal, not a verdict. Orchestrator makes
the final call.

| Evidence | Route to |
|---|---|
| `SwapDaemon`, swap pairs, chain clients, adaptor/MuSig2/DLEQ, price oracle, Electrum/SPV | `fuego-swaps` |
| Ed25519/MLSAG/Pedersen/MuSig2/DLEQ, hashing, secp256k1 linkage, ring signatures | `fuego-crypto` |
| RingCT, transaction types, `tx_extra`, limit deposits, v12 activation height | `fuego-tx` |
| CDs, epochs, APY, treasury routing, fee pool, bonus vault | `fuego-currency`, `fuego-heat-and-hearth` |
| HEAT mint, peg, Hearth AMM, LP shares, pool reserve math | `fuego-heat-and-hearth` |
| P2P, peer handshake, consensus, Dandelion++ | `fuego-network` |
| addresses, keys, balances, wallet commands, deposit secrets | `fuego-wallet` |
| difficulty adjustment, PoW, block rewards | `fuego-miner` |
| Dart widgets/blocs/state, `flutter analyze`, `flutter test` | `fuego-gui` |
| `dart:ffi` typedefs, `lookupFunction`, `libfuego_ffi` load/ABI, CryptoNight in `build.rs` | `fuego-ffi` |
| generic C++/Go compile or link failure, CMake configuration, toolchain, test-gate wiring | `fuego-build` |
| runtime defect with no obvious domain home (segfault, assertion, ASan report) | `fuego-orchestrator` decides |

## Coming back

If the domain skill's fix changes something CI depends on — a target name, an
output binary, a dependency, a submodule pin — return here with that as new
evidence and re-run `lint`. Examples:

- a target rename → `WF-CMAKE-TARGET` reappears in `check.yml`
- an `OUTPUT_NAME` change → `WF-PACKAGED-BINARY` in `release.yml`
- a dropped dependency → `WF-MISSING-TOOLCHAIN`

If the domain skill concludes the *workflow* was wrong after all (for example a
runner image that no longer ships a pinned library version), bring the evidence
back and fix it here.

## What never to route

Crypto constants, consensus parameters, protocol activation heights and
protocol economics are not CI problems in any layer. If a "CI fix" would change
one of them, it is not a CI fix. Stop and say so.