---
name: fuego-build
description: Build and diagnose Fuego Suite C++, Go and Rust targets and Valise native integration. Use for compiler, CMake, linker, CI, submodule or platform build failures.
---

# Fuego build gates

Read AGENTS.md, the affected CMake/Makefile target, submodule pins and CI workflow. Detect the real OS, architecture, compiler and installed dependencies. Use a fresh build directory when necessary; preserve existing files. Do not change cryptographic expectations to make a test pass.

For suite native work, configure a build with `cmake -S . -B build/plugin-check -DBUILD_TESTS=ON`, build the affected target, then inspect `ctest --test-dir build/plugin-check -N` before selecting tests. A successful command with zero matching tests is not a test pass. Do not use the repository's default make target blindly: it includes multiple services and cleanup commands. Build Go/Rust components with their own manifests and the pinned toolchain.

For Valise FFI, run the bundled boundary checker and fuego-ffi cargo tests. Match the suite submodule when CryptoNight changes. Require portable-path known-answer tests for consensus-relevant hashing. Report missing platform toolchains, dependencies and gates without claiming a full build.

Read [current-protocol.md](references/current-protocol.md) and [workflow.md](references/workflow.md). Run `python3 scripts/harness.py --root /absolute/fuego-suite` for source gates; add `--execute-gates` only with the selected build already configured.
