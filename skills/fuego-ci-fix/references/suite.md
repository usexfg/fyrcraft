# fuego-suite workflow map

Read this before editing `.github/workflows/*` in `usexfg/fuego-suite`.
Everything here was read from the tree; re-verify with
`scripts/ci_doctor.py --root /home/ar/fuego inventory` if it drifts.

## Workflows

| File | Trigger | Jobs |
|---|---|---|
| `check.yml` | push to any non-tag branch, `pull_request` | `build-windows`, `build-ubuntu24`, `sanitizers-ubuntu`, `build-macos` |
| `release.yml` | push tag `*` | `build-macos`, `build-ubuntu`, `build-windows`, `build-raspberry-pi`, `build-appimage`, `build-docker`, `release` |
| `docs.yml` | push/PR touching `docs/**`, `tests/docs/**`, `src/CryptoNoteConfig.h`, itself | `docs-alignment`, `mintlify-validate` |
| `docs-deploy-reminder.yml` | push to master/main touching `docs/**`, `workflow_dispatch` | deploy notes only — it publishes nothing |

`check.yml` is the gate that runs on every PR. A red `check.yml` blocks
everything else; fix it first.

## job → command → output map

| Job | Runner | Configure | Build | Runs |
|---|---|---|---|---|
| `build-ubuntu24` | `ubuntu-24.04` | `cmake -B build -DCMAKE_BUILD_TYPE=Release -DUSE_VENDORED_SECP256K1=OFF -G Ninja` | `cmake --build build -j$(nproc)` | — |
| `sanitizers-ubuntu` | `ubuntu-24.04` | Debug + `-fsanitize=address,undefined`, `--target CryptoNoteCore core_tests test_orderbook` | binaries in `build-san/src/test_daemons/` | `core_tests`, `test_orderbook` |
| `build-macos` | `macos-14`, `macos-15` | Ninja, Release, `-DCMAKE_OSX_ARCHITECTURES=arm64`, boost/openssl@3/icu4c prefixes | `cmake --build build` | — |
| `build-windows` | `windows-2025` | VS generator, vcpkg toolchain, Boost 1.85 prebuilt, `BOOST_ROOT`/`OPENSSL_ROOT_DIR` | `cmake --build build --config Release` | — |
| `build-raspberry-pi` | `ubuntu-latest` + `arm64-toolchain.cmake` | cross toolchain + Boost 1.85 built from source into `/tmp/boost-arm64` | `cmake --build build` | — |
| `build-appimage` | `ubuntu-24.04` | `CMAKE_INSTALL_PREFIX=/usr`, no Ninja | copies `build/src/*` into `Fuego.AppDir` | `./appimagetool` (see live defects) |

## Output binary names — the packaging contract

`src/CMakeLists.txt` sets these `OUTPUT_NAME`s. Anything a job ships, a
Dockerfile copies, or a Homebrew formula installs must be one of them:

| Target | Binary |
|---|---|
| `Daemon` | `fuegod` |
| `SimpleWallet` | `fire_wallet` |
| `TestnetDaemon` | `testnetd` |
| `testnet-wallet-cli` | `test_wallet` |
| `PaymentGateService` | `unified` |
| `Optimizer` | `optimizer` |
| `SwapDaemon` | `xfg-swapd` |
| `FuegoI2P` | `FuegoI2P` (target name, no OUTPUT_NAME) |

`walletd` is **not** a binary in this repo. `release.yml` still references it in
the Dockerfile `COPY` list and in `bin.install`.

Test executables land in `<build>/src/test_daemons/` (see the
`_TEST_DAEMON_TARGETS` loop in `src/CMakeLists.txt`). A CI step that invokes a
test binary from `<build>/src/` instead of `<build>/src/test_daemons/` is a
workflow defect.

## Non-CMake components built by CI

| Component | Build | Output |
|---|---|---|
| TUI | `cd tui && go build -o ../fuego-tui` | `fuego-tui` |
| swap CLI | `cd swapxfg && go build -o ../swapxfg .` | `swapxfg` |
| dashboard | `cd dashboard && go build -o fuego-dashboard .` | `fuego-dashboard` |
| adaptor sigs | `cargo build` in `fuego-swapd-adaptor/` | rust cdylib/staticlib |
| docs gate | `python3 tests/docs/test_docs_fee_routing_alignment.py` | — |
| docs validate | `npx --yes mint@latest validate` and `broken-links` | — |

The docs gate reads `docs/docs.json` and fails hard if a nav page path does not
resolve on disk. Moving a page without updating `docs.json` turns `docs.yml`
red — that is a workflow/asset-consistency defect, fix the path.

## Local reproduction

```bash
# exactly what build-ubuntu24 runs
cmake -B build -DCMAKE_BUILD_TYPE=Release -DUSE_VENDORED_SECP256K1=OFF -G Ninja
cmake --build build -j"$(nproc)"

# exactly what sanitizers-ubuntu runs
cmake -B build-san -DCMAKE_BUILD_TYPE=Debug -DUSE_VENDORED_SECP256K1=OFF \
  -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" \
  -DCMAKE_C_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" \
  -DCMAKE_EXE_LINKER_FLAGS="-fsanitize=address,undefined" -G Ninja
cmake --build build-san -j"$(nproc)" --target CryptoNoteCore core_tests test_orderbook
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ./build-san/src/test_daemons/core_tests
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ./build-san/src/test_daemons/test_orderbook

# the docs gate
python3 tests/docs/test_docs_fee_routing_alignment.py

# the gtest suite (only built when BUILD_TESTS=ON)
cmake -B build/plugin-check -DBUILD_TESTS=ON
cmake --build build/plugin-check --target CryptoNoteCore
ctest --test-dir build/plugin-check -N     # confirm the count before trusting a pass
```

`ctest` exiting zero with zero registered tests is not a pass. Check `-N`
first.

## Cross-compile trap

`arm64-toolchain.cmake` sets `CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY` but never
sets `CMAKE_FIND_ROOT_PATH`. With `ONLY` and no root path, host libraries can be
silently picked up and the ARM binary gets linked against x86 objects. If the
Raspberry Pi job starts failing at link time with host libs, fix the toolchain
file before touching anything else.

## Submodules

`.gitmodules` declares exactly one: `external/secp256k1` (bitcoin-core). Any job
that builds vendored secp256k1 (`USE_VENDORED_SECP256K1` default ON) or reaches
into `external/` needs `submodules: recursive` on its checkout. `lint` flags a
checkout without it.

## Live defects in `release.yml`

1. `build-appimage` runs `./appimagetool` and nothing downloads it → the job
   always exits 127.
2. The `release` job publishes `xfg-macos-intel-${ver}` shas and the Homebrew
   formula installs them, but the `build-macos` matrix only produces
   `arch: apple` (arm64). The formula ships `sha256 "PENDING"`.
3. `walletd` is referenced by the Dockerfile `COPY` list and `bin.install` but
   no target emits it.

All three are reported by `ci_doctor.py lint`.