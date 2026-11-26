# fuego-valise workflow map

Read this before editing `.github/workflows/*` in `usexfg/fuego-valise`.
Verify with `scripts/ci_doctor.py --root /home/ar/fuego-valise inventory`.

Valise is the Flutter wallet. It embeds fuego-suite as a **submodule** and
builds three native backends, so most Valise failures are actually suite or FFI
failures wearing a Valise runner.

## Workflows

| File | Trigger | Jobs |
|---|---|---|
| `fuego-wallet-ci.yml` | push/PR to master, dispatch | `analyze`, `rust-sdk`, `build-macos`, `build-linux`, `ffi-cryptonight-paths`, `fuegod-wire-check` |
| `fuego-wallet-mobile-ci.yml` | push/PR to master, dispatch | `analyze`, `build-android`, `build-ios` |
| `appstore-release.yml` | `release`, dispatch | `build-ios`, `build-macos` |
| `android-playstore-release.yml` | dispatch | `build-android`, `submit-to-play-store` |
| `ios-release.yml` | dispatch | `ios-build` |
| `macos-release.yml` | dispatch | `macos-build` |
| `fdroid-release.yml` | dispatch | `f-droid-build` |
| `linux-flatpak-release.yml` | dispatch | `build-flatpak` |
| `linux-snap-release.yml` | dispatch | `snap-build` |

The two `*-ci.yml` files are the PR gate. The rest are manual release
pipelines — a red one does not block merges, and most of them need credentials
that are not available in a local reproduction.

## Composite actions

| Action | What it does | Fails when |
|---|---|---|
| `.github/actions/build-desktop-backends/action.yml` | installs boost/openssl/icu4c/jsoncpp/cmake/ninja, `cargo build --release` for `fuego_walletd` + `fuego-ffi`, then configures the `fuego-suite` submodule and builds `Daemon SwapDaemon PaymentGateService` | suite CMake fails, or `fuegod`/`xfg-swapd`/`unified` missing after build |
| `.github/actions/build-android-natives/action.yml` | locates the runner NDK, installs `cargo-ndk`, builds `fuego-ffi` + `rust_fuego_wallet` for each ABI at API 25, copies into `jniLibs` | NDK version drift, 16 KB page alignment, cargo-ndk build failure |
| `.github/actions/bundle-desktop-backends/action.yml` | copies built backends into the Flutter app bundle | `flutter build` produced no app dir |

A composite action referenced as `uses: ./.github/actions/<name>` must exist.
`lint` checks that.

## The `-march=native` trap

`build-desktop-backends` explicitly unsets `CI`/`GITHUB_*` before configuring
suite:

```bash
portable_cmake() { env -u CI -u GITHUB_ACTIONS -u GITHUB_REF -u GITHUB_RUN_ID cmake "$@"; }
```

Suite's CMake adds `-march=native` to the Crypto target when CI variables are
present at configure time, which produces binaries that die with SIGILL on CPUs
older than the runner. **Never remove that `env -u` line.** If a Valise desktop
job starts failing with `Illegal instruction`, the `-march=native` guard was
bypassed — restore it rather than pinning a runner CPU.

## Gate commands and what they mean

| Command | Layer | Owner on failure |
|---|---|---|
| `flutter analyze --fatal-warnings --no-fatal-infos` | source (lints are code debt) | `fuego-gui` |
| `dart format --set-exit-if-changed lib/ test/` | source (formatting) | `fuego-gui` |
| `flutter test --coverage` + `test -f coverage/lcov.info` | source (assertions) | `fuego-gui` |
| `cargo test --manifest-path rust-fuego-wallet/Cargo.toml --workspace` | source | `fuego-ffi` |
| `python3 .claude/skills/fuego-ffi/scripts/check_ffi_bindings.py --strict --unused` | source (Dart↔Rust ABI) | `fuego-ffi` |
| `cargo clippy ...` (`continue-on-error: true`) | report only | none |
| `flutter build macos/android/ios --release` | mix | see below |

`flutter build` failures split by stage: Gradle/CocoaPods/Xcode tooling =
workflow layer; a Dart or Rust compile error inside the build = source layer,
route to `fuego-gui` / `fuego-ffi`.

`check_ffi_bindings.py` is the highest-value gate in this repo. A failure means
a Dart `lookupFunction` typedef and a Rust export disagree on arity, width or
signedness — or a `#[repr(C)]` struct and its Dart mirror drifted. That is a
memory-safety defect in the FFI boundary, not a CI problem.

## Submodules are mandatory

Every native job checks out with `submodules: true` or `submodules: recursive`
because `fuego-ffi`'s `build.rs` compiles CryptoNight straight from
`fuego-suite/src/crypto`. A job without it fails in `build.rs` with an
instruction to run `git submodule update --init fuego-suite`. That is a
workflow defect — add the checkout input.

## The `release`-gated step that can never run

`fuego-wallet-ci.yml` triggers on push/PR/dispatch only, but `build-macos` and
`build-linux` each end with

```yaml
- name: Upload to Release
  if: github.event_name == 'release'
  uses: softprops/action-gh-release@v2
```

That condition can never be true for this workflow, so the step is dead. It also
would 403 if it ever ran, because the job declares no `permissions` block.
`lint` reports both (WF-UNREACHABLE, WF-PERMISSIONS). Release uploads belong in
`appstore-release.yml`, which does trigger on `release`.

## Local reproduction

```bash
cd /home/ar/fuego-valise
flutter pub get
flutter analyze --fatal-warnings --no-fatal-infos
dart format --set-exit-if-changed lib/ test/
flutter test --coverage

git submodule update --init --recursive
cargo test --manifest-path rust-fuego-wallet/Cargo.toml --workspace
python3 .claude/skills/fuego-ffi/scripts/check_ffi_bindings.py --strict --unused

# reproduce the desktop backend stage
./.github/actions/build-desktop-backends/action.yml   # not directly runnable; copy the steps
cmake -S fuego-suite -B fuego-suite/build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build fuego-suite/build --target Daemon SwapDaemon PaymentGateService
```

Do not use `fuego-valise`'s valise-side `fuego-suite` submodule for suite source
changes. Fix suite in the suite repo, then bump the submodule pointer.