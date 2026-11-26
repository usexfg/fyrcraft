# Defect classes and fix patterns

Each class below has an id used by `ci_doctor.py lint`. Fix the workflow, not
the build.

## WF-LOCAL-ACTION — composite action missing

`uses: ./.github/actions/<name>` with no `.github/actions/<name>/action.yml`.

Fix: restore the action directory (it must contain `action.yml` with
`name:`, `description:`, `runs: using: composite`), or repoint the step at a
published action. Do not inline the composite body into the job unless the
action was deleted on purpose — moving the logic into one job silently drops it
from the other jobs that call it.

## WF-CMAKE-TARGET — `--target X` with no such target

The build command names a target that no `add_executable`/`add_library`
defines. Usually a renamed or deleted target, or a target that only exists when
`BUILD_TESTS=ON` (which the job never sets).

Fix: use a real target (`ci_doctor.py catalog` lists them), or build the default
target. If the target is a test, pass `-DBUILD_TESTS=ON` — do not silently drop
the test from CI.

## WF-MISSING-PATH — run step references a path that is not in the repo

A `run` script points at `tests/…`, `scripts/…`, `pubspec.yaml`, a
`Cargo.toml`, or a `Makefile` that does not exist at that path.

Fix: correct the path. Windows absolute paths (`C:\vcpkg\scripts/…`) and vcpkg
toolchain paths are excluded from this check.

## WF-GO-MODULE — `cd X && go build` where X has no `go.mod`

Fix: build from the module root, or run `go build ./...` at the workspace root.

## WF-PACKAGED-BINARY — packaging references a binary the build never emits

The most common real-world case: a Dockerfile `COPY`, a Homebrew `bin.install`,
or a packaging script names a binary that no `OUTPUT_NAME` produces.

Fix: either the target lost its `OUTPUT_NAME` (restore it) or the name is stale
(drop it). Check `catalog --repo <repo>` → `cmake_output_names` first. Do not
"fix" it by shipping an empty file.

## WF-PACKAGED-LIBRARY — packaging installs a CMake *library*

`COPY --from=builder /src/build/src/FuegoI2P` or `bin.install "FuegoI2P"`
where `FuegoI2P` is `add_library(FuegoI2P STATIC ...)`. There is no runtime
file to ship: the build produces `libFuegoI2P.a`.

A Docker `COPY` of the path copies the *directory* and lands a `.a` file in
`/usr/local/bin`; a Homebrew `bin.install` fails outright because the name is
not in the archive.

Fix: drop it from the shipped set, or ship the executable that links it.

## WF-SWALLOWED-INSTALL — a dependency install whose failure is ignored

```bash
brew install boost openssl icu4c jsoncpp cmake ninja || true
sudo apt-get update || true
```

The install can fail and the step still reports success. The missing package
then surfaces three steps later as a CMake "Could NOT find" or a linker error,
with the real cause nowhere in the log.

Fix: drop the `|| true`. If a package genuinely may be absent on one
platform, guard the install explicitly and fail with a message that says what
is missing.

Cosmetic `|| true` is fine: `cp ... 2>/dev/null || true` on a logo file,
`security delete-keychain ... || true` as cleanup, `tail ... || true` when
dumping logs. The rule only fires on install commands.

## Missing brew package (`brewcheck`)

`brew install <pkg>` fails if the formula was renamed or removed. `icu4c` and
`openssl` look missing but are not: homebrew-core moved to versioned formulae
(`icu4c@78`, `openssl@4`) that list the plain name as an **alias**, so
`brew install icu4c` still resolves. `ci_doctor.py brewcheck` resolves aliases
before calling a package missing.

A deprecated formula still installs but prints a warning; a *disabled* formula
does not install at all.

## WF-MISSING-TOOLCHAIN — tool used but never installed

`ninja` passed to `cmake -G Ninja` with no `ninja-build` apt / `ninja` brew /
`choco` step. Same shape for `cargo`, `flutter`, `vcpkg`.

Fix: add the install step, or pin an action that provides it
(`jwlawson/actions-setup-cmake`, `dtolnay/rust-toolchain`, …). Do not rely on a
runner image that happens to ship the tool today.

## WF-UNDOWNLOADED-TOOL — a tool is executed but never fetched

`./appimagetool` with no `curl`/`wget`/`apt-get install` anywhere in the
workflow. The job always exits 127.

Fix: add the download step with a pinned version and checksum, or install the
package that provides it.

## WF-ARTIFACT — download without a matching upload

`actions/download-artifact` names an artifact no job in the workflow uploads
(usually after a job rename).

Fix: align the names, or split the workflow. Check `needs:` wiring too — a
consumer that needs a producer's output but never downloads it is equally
broken.

## WF-ASSET-VARIANT — a published asset variant that is never built

A release body or Homebrew formula references `xfg-macos-intel-<ver>.zip` while
the matrix only builds `arch: apple`. The formula then installs with
`sha256 "PENDING"`, which fails for every user on Intel.

Fix: either add the missing matrix entry (and make sure the runner actually
provides that arch) or delete the variant from the formula. Do not leave a
placeholder sha in a published formula.

## WF-PERMISSIONS — a job publishes or pushes with no `permissions`

`softprops/action-gh-release`, `git push` to another repo, or an artifact
upload to `ghcr.io` with no `permissions:` block. If the repository's default
token is read-only, this is a 403 at release time.

Fix: add `permissions: {contents: write}` on the job (or workflow-level
`contents: read` plus job-level elevation). Do not switch to a broader PAT.

## WF-PIPEFAIL — a command's exit code is discarded

```bash
cmake --build build | tee build.log     # step is green when cmake failed
```

Fix:

```bash
set -o pipefail
cmake --build build | tee build.log
exit "${PIPESTATUS[0]}"
```

Severity is `error` only when a build/verify/publish command is on the left of
the pipe; losing the exit code of a version-string lookup is a `warn`.

Pipelines inside `if`/`while` conditions are correct usage and are not flagged.
Steps that already use `||` to handle failure are not flagged.

## WF-UNREACHABLE — step gated on an event the workflow never fires

`if: github.event_name == 'release'` in a workflow triggered only on
push/PR/dispatch. The step is dead code that hides a missing release path.

Fix: add the `release` trigger, or move the step into a workflow that has it.

## WF-SUBMODULES — builds a submodule path with a plain checkout

Any job whose steps mention `fuego-suite`, `external/secp256k1`,
`libsecp256k1` or `USE_VENDORED_SECP256K1=OFF` needs `submodules: recursive`
(or `submodules: true` for Valise, which needs the suite sources only).

Fix: add the checkout input.

## Non-CI-shaped workflow traps `lint` cannot see

- **Secrets/provenance.** A job referencing `${{ secrets.* }}` that no
  environment provides fails only in the real run. Check the secret exists in
  repo settings and in the job's `environment:`.
- **Runner availability.** `windows-2025`, `macos-15`, `ubuntu-22.04` are
  retired on a rolling basis. A deprecation notice in the run log is a
  workflow defect; move to the supported image deliberately and note what
  changed.
- **Action major versions.** Pin `actions/checkout@v4`,
  `actions/upload-artifact@v4`. Artifact v3→v4 changed artifact names and
  hidden-file handling; a v3/v4 mix silently drops uploads.
- **Rate limits.** `npx --yes mint@latest`, `mint@latest` and other unpinned
  fetches turn an unrelated npm outage into a red docs job. Pin the version.
- **Concurrency.** `cancel-in-progress: true` on a shared group means a rapid
  push cancels the previous run. If someone reports "CI never completed", check
  for cancelled runs, not failed ones.