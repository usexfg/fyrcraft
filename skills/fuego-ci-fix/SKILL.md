---
name: fuego-ci-fix
description: Repair GitHub Actions CI for usexfg/fuego-suite and usexfg/fuego-valise. Use whenever a workflow is red, a build job fails on a runner, a release/publish job cannot produce or upload its artifacts, a workflow references a job target, binary, action, path or asset that does not exist, or the user asks to fix/green CI, the workflow, the release pipeline, or a failed Actions run. Classifies every failure as workflow-layer or source-layer and hands source defects to fuego-orchestrator instead of masking them.
---

# fuego-ci-fix

One job: make GitHub Actions green **for the right reason**. The tool exists
because "CI is red" has two completely different causes, and only one of them
belongs here.

| Layer | What it looks like | Who fixes it |
|---|---|---|
| **workflow** | The YAML/run-script is wrong: a broken action ref, a target or binary that does not exist, a missing dependency install, a tool that is never downloaded, an artifact variant nobody builds, swallowed exit codes, missing permissions | **this skill** — edit `.github/workflows/*` |
| **source** | The workflow ran correctly and the compiler/linker/test caught a real defect | **fuego-orchestrator** → domain skill. Not this skill. |

A green run obtained by weakening a build, deleting a test, or pinning CI to an
older toolchain is a **failure**, not a fix. Do not do it. If the source is
wrong, fix the source through the domain skill that owns it.

## Scope

- `usexfg/fuego-suite` — `.github/workflows/{check,release,docs,docs-deploy-reminder}.yml`
- `usexfg/fuego-valise` — `.github/workflows/{fuego-wallet-ci,fuego-wallet-mobile-ci,*-release}.yml`
  plus the composite actions in `.github/actions/{build-desktop-backends,build-android-natives,bundle-desktop-backends}/action.yml`

Out of scope: writing new features, touching consensus/crypto semantics, editing
`CMakeLists.txt` to dodge a compiler error. If the fix needs one of those, it is
a source task — route it.

## Run the doctor first, always

```bash
SKILL=~/.agents/skills/fuego-ci-fix
python3 $SKILL/scripts/ci_doctor.py --root /abs/path --repo auto lint
python3 $SKILL/scripts/ci_doctor.py --root /abs/path inventory
python3 $SKILL/scripts/ci_doctor.py --root /abs/path catalog
python3 $SKILL/scripts/ci_doctor.py --root /abs/path brewcheck   # needs network
```

`lint` returns exit 1 when it finds an error-severity workflow defect, so it can
be used as a gate. `catalog` is the ground truth for target names, output
binary names, Go modules and local actions — read it instead of guessing.
Every finding is provable from the repo; each carries `why` and `fix`.
`brewcheck` is the only network-dependent command: it resolves every
`brew install` token in the workflows (and composite actions) against
homebrew-core, including versioned aliases, so a renamed formula is caught
before a macOS runner dies on it.

## Workflow

1. **Establish the target repo.** `--repo auto` detects suite vs valise from the
   git remote / layout. Ask which repo only if both are plausible and it
   changes the fix.

2. **Get the real failure.** In order of preference:
   - `gh run view <id> --log-failed` (if `gh` is available and authenticated)
   - `python3 scripts/ci_doctor.py --root <repo> classify --run <id>`
   - the log the user pasted → `classify --log <file>` (or `--log -` for stdin)
   - if there is no log at all, run `lint` and `inventory` and look for
     workflow-layer defects that would produce the symptom

3. **Read the verdict.** `classify` returns `layer`, `owner_skill`,
   `confidence` and the exact evidence line. A source signature outranks a
   generic `##[error]Process completed with exit code`, because that line
   appears in both kinds of failure. `confidence: low` means the log had no
   usable signature — pull more log context before touching anything.

4. **Fix it in the right place.**
   - `layer == "workflow"` → edit the workflow here. Re-run `lint`. Keep the
     gate that caught the bug.
   - `layer == "source"` → **stop**. Hand off (see below).
   - `layer == "unknown"` → do not guess. Get the failing job/step and more log.

5. **Verify locally what can be verified.** Reproduce the workflow's exact
   command before claiming a fix. `lint` is not a build. For a compile step,
   configure and build the same targets the workflow builds
   (`references/suite.md` and `references/valise.md` have the commands). A CI
   fix you cannot reproduce locally must be reported as unverified.

6. **Record the change.** Every source-touching change in fuego-suite needs a
   `CHANGELOG.agent.md` task-list entry per AGENTS.md.

## Source-layer hand-off

When `classify` says `layer: "source"`, the workflow is behaving correctly. Pass
to **fuego-orchestrator**, which routes to the domain skill that owns the
defect. Give it the evidence verbatim — file, line, message — not a paraphrase:

```
CI failure is source-layer, not workflow-layer.
repo:     usexfg/fuego-suite
job:      build-ubuntu24 / Build
evidence: src/SwapDaemon/SwapTypes.h:161:20: error: 'ZEC' is not a member of 'XfgSwap::SwapPair'
classify: owner_skill=fuego-swaps confidence=high
route to: fuego-swaps
```

Domain routing used by the classifier:

| Evidence | Owner |
|---|---|
| SwapDaemon, pairs, adapters, adaptor/MuSig2/DLEQ, price oracle | `fuego-swaps` |
| crypto primitives, ring signatures, hashing, secp256k1 | `fuego-crypto` |
| RingCT, tx types, tx_extra, v12 activation | `fuego-tx` |
| CDs, epochs, APY, treasury, fee routing | `fuego-heat-and-hearth`, `fuego-currency` |
| P2P, consensus, peers | `fuego-network` |
| addresses, keys, balances, wallet commands | `fuego-wallet` |
| difficulty, PoW, block rewards | `fuego-miner` |
| Dart widgets, blocs, FFI/dart:ffi, libfuego_ffi load | `fuego-gui`, `fuego-ffi` |
| generic compile/link/CI-gate failures in either repo | `fuego-build` |
| runtime defect with no obvious domain home | `fuego-orchestrator` decides |

Orchestrator returns a domain verdict; this skill does not second-guess the
source fix. If the domain fix requires a workflow change afterwards, come back
here with the new evidence.

## Rules that are not negotiable

- **Never** fix a red CI by relaxing the thing that caught the bug: no deleting
  the failing test, no `-fno-exceptions`, no `--no-fail-fast` on a gate, no
  pinning `ubuntu-20.04` to dodge a compiler bug, no `continue-on-error` on a
  step that exists to fail loudly, no `|| true` over a build command.
- **Never** claim CI is fixed without either a local reproduction of the exact
  command or a green run. Say which one you have.
- **Never** edit crypto, consensus or protocol constants to make a build pass.
  That is a source change and it belongs to a domain skill.
- Pin runner images and action versions deliberately; if a fix is "upgrade the
  runner image", say why and what it changes.
- A workflow that cannot produce an artifact it advertises (Homebrew formula,
  release body, Docker `COPY`) is a release bug, not cosmetics.

## Known live defects (as of this skill's last run)

`lint` reproduces these; re-run it rather than trusting the list.

- `release.yml: build-appimage` ran `./appimagetool` with no download step →
  the job always failed. Fixed: pinned download + checksum, `ARCH`, icon.
- `release.yml` published a `macos-intel` asset variant that no matrix entry
  builds; the Homebrew formula installed with `sha256 "PENDING"`. Fixed:
  arm64-only formula.
- `release.yml` `COPY ... /usr/local/bin/walletd` and `bin.install "walletd"`:
  no CMake target emits a `walletd` binary. Fixed: removed.
- `release.yml` shipped `FuegoI2P`, a **static library**, as if it were a
  binary. Fixed: removed.
- The generated Homebrew formula pointed at a URL containing the literal text
  `${ver}`: the heredoc escaped the shell expansion and Ruby only
  interpolates `#{...}`. Fixed: the shell expands the tag.
- `docs/docs.json` pointed at `fuego-dual-asset-architecture` after the page
  moved to `docs/heat/`, failing the `docs.yml` gate. Fixed: nav path.

Both repos lint clean today. Re-run `lint` — the list above is history, not
state.

## Files

- `scripts/ci_doctor.py` — `inventory` / `lint` / `classify` / `catalog`
- `scripts/harness.py` — self-test for this skill (no model calls)
- `references/suite.md` — fuego-suite workflow map, job→target table, repro commands
- `references/valise.md` — fuego-valise workflow map, composite actions, repro commands
- `references/rules.md` — defect classes, why they break, and the fix pattern
- `references/handoff.md` — the orchestrator hand-off contract
- `agents/openai.yaml` — interface descriptor