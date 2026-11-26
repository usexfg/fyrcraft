#!/usr/bin/env python3
"""Self-test for fuego-ci-fix.

Builds a synthetic repo whose workflows contain known defects, then asserts
ci_doctor reports exactly those and not others, and that classify routes a
source failure away from this skill. No model calls, no network, no gh.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ci_doctor  # noqa: E402


def write(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def build_fixture(root: Path) -> None:
    write(root / "src/CMakeLists.txt", """
add_executable(Daemon Daemon.cpp)
set_property(TARGET Daemon PROPERTY OUTPUT_NAME "fuegod")
add_library(CryptoNoteCore STATIC core.cpp)
add_executable(SwapDaemon swapd.cpp)
set_property(TARGET SwapDaemon PROPERTY OUTPUT_NAME "xfg-swapd")
""")
    write(root / "go.mod", "module x\n\ngo 1.24\n")
    write(root / "tests/docs/test_gate.py", "pass\n")
    write(root / ".github/actions/real/action.yml", "name: real\nruns:\n  using: composite\n")
    write(root / ".github/workflows/broken.yml", """
name: Broken
on:
  push:
    branches: ["**"]
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - name: Build vendored secp
        run: cmake -B build -DUSE_VENDORED_SECP256K1=ON && cmake --build build
      - name: Build a target that does not exist
        run: cmake --build build --target Daemon SwapDaemon NotARealTarget
      - name: Missing script
        run: python3 scripts/does_not_exist.py
      - name: Missing composite action
        uses: ./.github/actions/ghost
      - name: Go build in a non-module dir
        run: cd tui && go build -o ../fuego-tui
      - name: Tool never downloaded
        run: ./appimagetool Fuego.AppDir out.AppImage
      - name: Pipe that hides failure
        run: |
          echo building
          cmake --build build 2>&1 | tee build.log
          echo "build step finished"
          ls -la | head -20
      - name: Release upload without permissions
        if: github.event_name == 'release'
        uses: softprops/action-gh-release@v2
        with:
          files: out.AppImage
  consumer:
    needs: build
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: never-uploaded
""")
    write(root / ".github/workflows/clean.yml", """
name: Clean
on:
  push:
    branches: ["**"]
jobs:
  ok:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Build with a real target
        run: cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --target Daemon
      - name: Test with pipefail
        run: |
          set -o pipefail
          python3 tests/docs/test_gate.py 2>&1 | tee gate.log
          exit "${PIPESTATUS[0]}"
""")


def main() -> int:
    failures: list[str] = []
    tmp = Path(tempfile.mkdtemp(prefix="ci-doctor-selftest-"))
    try:
        root = tmp / "fixture"
        root.mkdir()
        build_fixture(root)

        result = ci_doctor.lint(root, "suite", None)
        ids = {f["id"] for f in result["findings"] if f["severity"] == "error"}

        expected_errors = {
            "WF-LOCAL-ACTION",      # ./.github/actions/ghost
            "WF-CMAKE-TARGET",      # --target NotARealTarget
            "WF-MISSING-PATH",      # scripts/does_not_exist.py
            "WF-GO-MODULE",         # cd tui && go build (no tui/go.mod)
            "WF-UNDOWNLOADED-TOOL",  # ./appimagetool
            "WF-PIPEFAIL",          # cmake ... | tee build.log
            "WF-ARTIFACT",          # download-artifact never uploaded
            "WF-SUBMODULES",        # checkout without submodules, builds vendored secp
        }
        missing = expected_errors - ids
        if missing:
            failures.append(f"lint missed expected error classes: {sorted(missing)}")

        # The clean workflow must produce no findings of its own.
        clean = [f for f in result["findings"] if "clean.yml" in f["workflow"]]
        if clean:
            failures.append(f"clean.yml should be clean, got {[f['id'] for f in clean]}")

        # Real targets must never be flagged.
        for f in result["findings"]:
            if "NotARealTarget" not in f["message"] and "Nonexistent" in f["message"]:
                failures.append(f"false positive: {f['message']}")

        # classify: a compiler error inside a run step is source-layer
        source_log = """
FAILED: src/CMakeFiles/SwapDaemonLib.dir/swapd.cpp.o
/home/r/fixture/src/SwapTypes.h:161:20: error: 'ZEC' is not a member of 'XfgSwap::SwapPair'
  161 |     case SwapPair::ZEC:
##[error]Process completed with exit code 1.
"""
        verdict = ci_doctor.classify_text(source_log)
        if verdict["layer"] != "source":
            failures.append(f"compiler error classified as {verdict['layer']}, expected source")
        if verdict["owner_skill"] == ci_doctor.SKILL:
            failures.append("source failure routed back to fuego-ci-fix instead of a domain skill")
        if not any("SwapTypes.h" in s["evidence"] for s in verdict["source_signatures"]):
            failures.append("classify lost the evidence line")

        # classify: a workflow-layer failure stays here
        wf_log = """
bash: line 12: ./appimagetool: No such file or directory
##[error]Process completed with exit code 127.
"""
        verdict = ci_doctor.classify_text(wf_log)
        if verdict["layer"] != "workflow":
            failures.append(f"missing-tool failure classified as {verdict['layer']}, expected workflow")

        # classify: no usable evidence must not be guessed
        verdict = ci_doctor.classify_text("all good\nnothing to see\n")
        if verdict["layer"] != "unknown":
            failures.append(f"empty log classified as {verdict['layer']}, expected unknown")

        # classify: a Dart analyze failure belongs to the GUI domain, not CI
        verdict = ci_doctor.classify_text(
            "lib/bloc/wallet.dart:12:3: error - Undefined name 'foo'.\n"
            "1 issue found. (ran in 4.2s)\n"
            "##[error]Process completed with exit code 1.\n"
        )
        if verdict["layer"] != "source" or verdict["owner_skill"] != "fuego-gui":
            failures.append(
                f"dart analyze error routed to {verdict['layer']}/{verdict['owner_skill']}, "
                "expected source/fuego-gui"
            )

        # catalog exposes the real names a packaging step must use
        cat = ci_doctor.catalog(root, "suite")
        for name in ("fuegod", "xfg-swapd", "Daemon", "SwapDaemon"):
            if name not in cat["cmake_output_names"]:
                failures.append(f"catalog missing output name {name}")

        # inventory must not invent local actions
        inv = ci_doctor.inventory(root, "suite")
        ghosts = [a for w in inv["workflows"] for j in w.get("jobs", []) for a in j["missing_local_actions"]]
        if ghosts != ["./.github/actions/ghost"]:
            failures.append(f"inventory missing_local_actions wrong: {ghosts}")

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(json.dumps({
        "skill": "fuego-ci-fix",
        "status": "FAIL" if failures else "PASS",
        "failures": failures,
        "model_api_calls": 0,
    }, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())