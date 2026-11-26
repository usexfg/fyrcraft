#!/usr/bin/env python3
"""Deterministic triage for usexfg GitHub Actions CI.

Three jobs, no model calls:

  inventory   what workflows/jobs/steps exist, and what each one assumes
  lint        workflow-layer defects that can be proven from the repo alone
  classify    turn a CI failure log into (layer, owner skill, evidence)

Layer is the whole point. `workflow` means the YAML/run-script is wrong and
this skill fixes it. `source` means the workflow did its job and the compiler,
linker or test caught a real defect -- that goes to fuego-orchestrator, not
here. Never "fix CI" by weakening a build or a test to make a red step green.

Usage:
  ci_doctor.py --root /abs/path --repo suite|valise inventory
  ci_doctor.py --root /abs/path lint [--workflow .github/workflows/check.yml]
  ci_doctor.py --root /abs/path classify --log failed.log
  ci_doctor.py --root /abs/path classify --log -            # read stdin
  ci_doctor.py --root /abs/path classify --run 123456       # needs gh
  ci_doctor.py --root /abs/path catalog                     # target/name tables
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover
    sys.stderr.write("ci_doctor: PyYAML is required (pip install pyyaml)\n")
    raise SystemExit(2)

WORKFLOW_DIR = Path(".github/workflows")
SKILL = "fuego-ci-fix"

# ──────────────────────────────────────────────────────────────────────────────
# Layer classification
# ──────────────────────────────────────────────────────────────────────────────
# Ordered most-specific first. A source signature outranks a generic
# workflow signature so a compiler error inside a `run:` step is never
# misrouted to "workflow problem".
SOURCE_SIGNATURES: list[tuple[str, str, str]] = [
    # (regex, owner skill, note)
    (r"\berror:.*\bnot a member of\b", "fuego-swaps", "enum/constant mismatch in source"),
    (r"\berror:.*\bno member named\b", "fuego-swaps", "missing declaration"),
    (r"\berror:.*\bunable to deduce\b", "fuego-build", "template deduction failure"),
    (r"\berror:.*\binvalid conversion from\b", "fuego-build", "type mismatch"),
    (r"\berror:.*\bconflicting declaration\b", "fuego-build", "ODR/duplicate definition"),
    (r"\berror:.*\bundefined reference to\b", "fuego-build", "link failure"),
    (r"\berror:.*\bundefined symbol\b", "fuego-build", "link failure"),
    (r"\bmultiple definition of\b", "fuego-build", "duplicate symbol at link"),
    (r"\bfatal error:.*\bNo such file or directory\b", "fuego-build", "missing header in source tree"),
    (r"\bfatal error:.*has no member named\b", "fuego-build", "API drift"),
    (r"error:.*was not declared in this scope", "fuego-build", "missing symbol in source"),
    (r"\berror\[E\d+\]", "fuego-build", "rustc error"),
    (r"error: linking with `rustc` failed", "fuego-ffi", "native link failure"),
    (r"error: undefined reference to", "fuego-ffi", "native symbol missing"),
    (r"Failed to lookup symbol", "fuego-ffi", "Dart/Rust ABI drift"),
    (r"Failed to load dynamic library", "fuego-ffi", "libfuego_ffi missing or unbundled"),
    (r"__uint128_t", "fuego-build", "MSVC/GCC type width mismatch"),
    (r"undefined symbol:\s+_", "fuego-build", "macOS link failure"),
    (r"ld: (library not found|framework not found|symbol\(s\) not found)", "fuego-build", "macOS link failure"),
    (r"clang:\s+error:", "fuego-build", "macOS/Xcode compile failure"),
    (r"error: linker `.*` command failed", "fuego-build", "link failure"),
    (r"error:.*\.go:\d+:\d+", "fuego-gui", "Go compile error"),
    (r"^\S+\.dart:\d+:\d+:\s+(error|Error)", "fuego-gui", "Dart analyze/test error"),
    (r"Error: (Compilation failed|.*\.dart)", "fuego-gui", "flutter build failure"),
    (r"flutter analyze .* found [1-9]\d* (warning|error)", "fuego-gui", "lints are source debt, not workflow"),
    (r"\b\d+ (test|tests) failed", "fuego-gui", "test assertions failed"),
    (r"FAILED:\s+\S+_test|\bTest failed\b", "fuego-gui", "test failure"),
    (r"\bAssert(?:ion)?Error\b|\bassertion failed\b", "fuego-orchestrator", "logic defect in source"),
    (r"\btest_[a-z0-9_]+ failed\b", "fuego-orchestrator", "regression in source"),
    (r"Segmentation fault|core dumped|AddressSanitizer|UndefinedBehaviorSanitizer|runtime error:", "fuego-orchestrator", "runtime defect in source"),
    (r"Assertion .* failed", "fuego-orchestrator", "logic defect in source"),
    (r"Traceback \(most recent call last\)", "fuego-orchestrator", "python gate failure"),
]

WORKFLOW_SIGNATURES: list[tuple[str, str, str]] = [
    (r"Invalid (workflow file|yaml)|error parsing", SKILL, "YAML does not parse"),
    (r"Unexpected value '(on|jobs|runs-on|uses)'|mapping values are not allowed", SKILL, "indentation / tab damage"),
    (r"Required property is missing: (runs|steps|uses|run)", SKILL, "malformed step"),
    (r"Unable to resolve action `([^`]+)`", SKILL, "bad or missing action ref"),
    (r"Error: Input required and not supplied|Unexpected input(s)?", SKILL, "action input mismatch"),
    (r"template is not valid|failed to parse template|startup_container", SKILL, "invalid expression"),
    (r"The workflow is not valid\. .*\.github/workflows", SKILL, "workflow rejected by GitHub"),
    (r"##\[error\]Process completed with exit code", SKILL, "run-script step failed"),
    (r"##\[error\]The runner has received a shutdown signal", SKILL, "runner/infra, not code"),
    (r"no space left on device|Out of memory|Killed process", SKILL, "runner resources"),
    (r"Unable to locate package|command not found: (cmake|ninja|go|cargo|flutter|python3|jq|yq)", SKILL, "missing dependency install step"),
    (r"E:\s*unable to find|libboost|OPENSSL_ROOT_DIR|Boost.*not found", SKILL, "toolchain/dependency wiring"),
    (r"Could not find a package configuration file provided by|Could NOT find (Boost|OpenSSL|JSONCPP|ICU)", SKILL, "dependency wiring"),
    (r"fatal: could not read Username|Repository not found|Submodule .* not found|paths? with .* not initialized", SKILL, "checkout/submodule problem"),
    (r"Permission denied \(publickey\)|403 Resource not accessible by integration", SKILL, "permissions or secrets"),
    (r"Resource not accessible by integration", SKILL, "missing permissions block"),
    (r"No space left|Disk quota exceeded", SKILL, "runner resources"),
    (r"docker: (Error response from daemon|permission denied)", SKILL, "docker/dockerfile"),
    (r"appimagetool: not found|No such file or directory: './appimagetool'", SKILL, "tool never downloaded"),
    (r"npm ERR!|npx ERR!|ENOTFOUND registry", SKILL, "unpinned tool fetch failed"),
    (r"mintlify|Error: .*\.mdx", SKILL, "docs tooling"),
]

# A run-script that dies with a compiler/linker/test signature is a SOURCE
# failure even though it lives in a `run:` step. This list exists so the
# classifier reports `source` when the only evidence is generic
# "Process completed with exit code" plus a real source signature.
STEP_FAILED_PREFIX = re.compile(r"^##\[error\]Process completed with exit code", re.I)


def find_workflows(root: Path) -> list[Path]:
    d = root / WORKFLOW_DIR
    if not d.is_dir():
        return []
    return sorted(p for p in d.iterdir() if p.suffix in (".yml", ".yaml"))


# ──────────────────────────────────────────────────────────────────────────────
# inventory
# ──────────────────────────────────────────────────────────────────────────────
def detect_repo(root: Path) -> str:
    remote = ""
    if (root / ".git").exists():
        try:
            remote = subprocess.run(
                ["git", "-C", str(root), "remote", "get-url", "origin"],
                capture_output=True, text=True, timeout=20,
            ).stdout
        except (OSError, subprocess.SubprocessError):
            remote = ""
    if "fuego-valise" in remote or (root / "pubspec.yaml").is_file():
        return "valise"
    if "fuego-suite" in remote or (root / "src/CryptoNoteCore").is_dir():
        return "suite"
    return "unknown"


def steps_of(job: dict) -> list[dict]:
    return list(job.get("steps") or [])


def action_ref(step: dict) -> str:
    return str(step.get("uses") or "")


def local_actions(root: Path) -> set[str]:
    out: set[str] = set()
    base = root / ".github/actions"
    if base.is_dir():
        for d in base.iterdir():
            if d.is_dir() and (d / "action.yml").is_file():
                out.add(f"./.github/actions/{d.name}")
    return out


def inventory(root: Path, repo: str) -> dict:
    wf_paths = find_workflows(root)
    loc = local_actions(root)
    workflows = []
    for p in wf_paths:
        try:
            cfg = yaml.safe_load(p.read_text())
        except yaml.YAMLError as exc:
            workflows.append({"file": str(p.relative_to(root)), "parse_error": str(exc)})
            continue
        cfg = cfg or {}
        jobs_in = cfg.get("jobs") or {}
        jobs = []
        for jname, job in jobs_in.items():
            job = job or {}
            steps = steps_of(job)
            jobs.append({
                "job": jname,
                "name": job.get("name"),
                "runs_on": job.get("runs-on"),
                "needs": job.get("needs"),
                "if": job.get("if"),
                "permissions": job.get("permissions"),
                "step_count": len(steps),
                "actions": sorted({action_ref(s) for s in steps if action_ref(s)}),
                "missing_local_actions": sorted(
                    a for a in {action_ref(s) for s in steps if action_ref(s).startswith("./")}
                    if a not in loc
                ),
                "shell_steps": [s.get("name") or (str(s.get("run", "")).strip().splitlines() or [""])[0][:70]
                                for s in steps if s.get("run")],
                "runs_submodules": any(
                    action_ref(s) == "actions/checkout" and ((s.get("with") or {}).get("submodules"))
                    for s in steps
                ),
            })
        workflows.append({
            "file": str(p.relative_to(root)),
            "name": cfg.get("name"),
            "triggers": cfg.get(True) or cfg.get("on"),
            "jobs": jobs,
            "job_names": list(jobs_in.keys()),
        })
    return {"repo": repo, "root": str(root), "workflow_count": len(wf_paths),
            "local_actions": sorted(loc), "workflows": workflows}


# ──────────────────────────────────────────────────────────────────────────────
# lint -- workflow-layer defects provable from the repo alone
# ──────────────────────────────────────────────────────────────────────────────
def cmake_targets(root: Path) -> set[str]:
    names: set[str] = set()
    for cm in ("CMakeLists.txt", "src/CMakeLists.txt", "external/CMakeLists.txt"):
        f = root / cm
        if not f.is_file():
            continue
        txt = f.read_text(errors="replace")
        names |= set(re.findall(r"add_(?:executable|library)\s*\(\s*([A-Za-z0-9_\-]+)", txt))
        names |= set(re.findall(r"set\s*\(\s*([A-Za-z0-9_\-]+)\s+.*OUTPUT_NAME", txt))
    return names


def output_names(root: Path) -> set[str]:
    f = root / "src/CMakeLists.txt"
    if not f.is_file():
        return set()
    return set(re.findall(r'OUTPUT_NAME\s+"([^"]+)"', f.read_text(errors="replace")))


def _cmake_executable_names(root: Path) -> set[str]:
    """Names of executables the build actually emits.

    A static/shared library target has no runtime file, so packaging one
    (`COPY .../libFuegoI2P`) is a guaranteed failure. Only add_executable
    targets and their OUTPUT_NAMEs count.
    """
    names: set[str] = set()
    for cm in sorted(root.rglob("CMakeLists.txt")):
        if ".git" in cm.parts:
            continue
        txt = cm.read_text(errors="replace")
        exec_targets = set(re.findall(r"add_executable\(\s*([A-Za-z0-9_\-]+)", txt))
        names |= exec_targets
        for target, out in re.findall(
            r"set(?:_target_properties|_property)\s*\(\s*(?:TARGET\s+)?([A-Za-z0-9_\-]+)[^)]*?OUTPUT_NAME\s+\"([^\"]+)\"",
            txt,
            re.S,
        ):
            if target in exec_targets:
                names.add(out)
    return names


def binary_names(root: Path) -> set[str]:
    """Every filename the build can actually emit: CMake executables and Go
    `go build -o` outputs. Library targets are excluded on purpose."""
    names: set[str] = _cmake_executable_names(root)
    for p in list(root.rglob("*.go")) + [root / "Makefile"]:
        if ".git" in p.parts or not p.is_file():
            continue
        try:
            txt = p.read_text(errors="replace")
        except OSError:
            continue
        names |= set(re.findall(r"go\s+build[^\n]*?-o\s+[\"']?([A-Za-z0-9_.-]+)", txt))
    for wf in find_workflows(root):
        names |= set(re.findall(r"go build[^\n]*?-o\s+[\"']?([A-Za-z0-9_.-]+)", wf.read_text(errors="replace")))
    names -= {"", ".", ".."}
    return names


def library_names(root: Path) -> set[str]:
    """Library targets: real build products, but not runnable binaries."""
    names: set[str] = set()
    for cm in sorted(root.rglob("CMakeLists.txt")):
        if ".git" in cm.parts:
            continue
        txt = cm.read_text(errors="replace")
        for target in re.findall(r"add_library\(\s*([A-Za-z0-9_\-]+)", txt):
            names.add(target)
    return names


def iter_steps_with_context(root: Path):
    """Every runnable step in the repo, with the file and job it belongs to.

    Composite actions count: they execute on the runner exactly like a
    workflow step does, and they are where the interesting shell lives.
    """
    for p in find_workflows(root):
        try:
            cfg = yaml.safe_load(p.read_text()) or {}
        except yaml.YAMLError:
            continue
        rel = str(p.relative_to(root))
        for jname, job in (cfg.get("jobs") or {}).items():
            job = job or {}
            for idx, step in enumerate(steps_of(job)):
                yield rel, jname, idx, (step.get("name") or f"step[{idx}]"), step
    actions_dir = root / ".github/actions"
    if actions_dir.is_dir():
        for p in sorted(actions_dir.glob("*/action.yml")):
            try:
                cfg = yaml.safe_load(p.read_text()) or {}
            except yaml.YAMLError:
                continue
            rel = str(p.relative_to(root))
            for idx, step in enumerate(list((cfg.get("runs") or {}).get("steps") or [])):
                yield rel, "composite", idx, (step.get("name") or f"step[{idx}]"), step


def lint(root: Path, repo: str, only: str | None) -> dict:
    findings: list[dict] = []

    def add(fid: str, severity: str, workflow: str, where: str, msg: str, fix: str, evidence: str = ""):
        findings.append({"id": fid, "severity": severity, "workflow": workflow,
                         "where": where, "message": msg, "fix": fix, "evidence": evidence})

    loc = local_actions(root)
    targets = cmake_targets(root)
    binaries = binary_names(root)
    libraries = library_names(root)
    go_mod_dirs = {str(p.parent.relative_to(root)) for p in root.rglob("go.mod") if ".git" not in p.parts}
    worktrees = {p for p in find_workflows(root)}

    # Tools the repo installs somewhere: a toolchain action in any workflow, or
    # an apt/brew/choco line in any workflow or composite action.
    TOOL_HINTS = {
        "ninja": r"ninja-build|brew install[^\n]*\bninja\b|apt[^\n]*\bninja\b|choco[^\n]*\bninja\b|ninja-build",
        "cmake": r"apt[^\n]*cmake|brew install[^\n]*cmake|setup-cmake|choco[^\n]*cmake|use_.*cmake",
        "cargo": r"rust-toolchain|apt[^\n]*cargo|brew install[^\n]*rust|setup-go",
        "flutter": r"flutter-action|apt[^\n]*flutter|brew install[^\n]*flutter|setup-flutter",
        "vcpkg": r"vcpkg",
        "dart": r"flutter-action|dart-lang|apt[^\n]*dart|brew install[^\n]*dart",
        "go": r"setup-go|apt[^\n]*golang|brew install[^\n]*\bgo\b",
    }
    repo_text = "\n".join(
        p.read_text(errors="replace")
        for p in list(find_workflows(root))
        + (sorted((root / ".github/actions").glob("*/action.yml")) if (root / ".github/actions").is_dir() else [])
    )
    repo_tools = {tool for tool, hint in TOOL_HINTS.items() if re.search(hint, repo_text, re.I)}

    for rel, jname, idx, sname, step in iter_steps_with_context(root):
        wf = rel
        uses = action_ref(step)
        run = str(step.get("run") or "")
        where = f"{wf}:{jname}:{sname}"

        if only and only not in wf:
            continue

        # 1. local composite action that does not exist
        if uses.startswith("./") and uses not in loc:
            add("WF-LOCAL-ACTION", "error", wf, where,
                f"local action '{uses}' has no .github/actions/*/action.yml",
                "restore the composite action or repoint the step at a published action")

        # 2. cmake target that does not exist in the tree
        for m in re.finditer(r"--target\s+([A-Za-z0-9_\- ]+)", run):
            for t in m.group(1).split():
                if targets and t not in targets:
                    add("WF-CMAKE-TARGET", "error", wf, where,
                        f"--target {t} is not an add_executable/add_library in CMake",
                        "use the real target name, or build the default target")

        # 3. repo-relative path referenced by a run step that does not exist
        # Strip Windows absolute paths first: C:\vcpkg\scripts\buildsystems\vcpkg.cmake
        # contains "scripts/" but is not a path inside the repo.
        run_paths = re.sub(r"[A-Za-z]:\\[^\s\"']*", " ", run)
        run_paths = re.sub(r"\$[A-Za-z_][A-Za-z0-9_]*(\\[^\s\"']*)+", " ", run_paths)
        run_paths = re.sub(r"\$\{[^}]*\}[/\\][^\s\"']*", " ", run_paths)
        # Paths owned by a tool, not the repo (vcpkg's scripts/buildsystems/...).
        if "vcpkg" in run.lower():
            run_paths = run_paths.replace("scripts/buildsystems/", "vcpkg_toolchain/")
        for m in re.finditer(r"(?:^|[\s\"'(])(tests/[\w./-]+|scripts/[\w./-]+|\.github/actions/[\w./-]+|[\w-]+/Cargo\.toml|[\w-]+/go\.mod|pubspec\.yaml|Makefile|cliff\.toml)(?=[\s\"')]|$)", run_paths):
            relp = m.group(1).rstrip("'\"")
            if relp.startswith("./") and relp in loc:
                continue
            if not (root / relp).exists():
                add("WF-MISSING-PATH", "error", wf, where,
                    f"run step references '{relp}' which is not in the repo",
                    "fix the path, or add the missing file")

        # 4. go build in a directory that is not a module
        for m in re.finditer(r"cd\s+([\w./-]+)\s*&&\s*go build", run):
            d = m.group(1).rstrip("/.")
            if d in (".", ".."):
                continue
            if d not in go_mod_dirs and not (root / d / "go.mod").is_file():
                add("WF-GO-MODULE", "error", wf, where,
                    f"`cd {d} && go build` but {d}/go.mod does not exist",
                    "build from the module directory, or run `go build ./...` at the root")

        # 5. packaging references a binary CMake never produces
        # Docker COPY --from=<stage> <src> <dst>: only <src> is a repo artifact.
        copy_srcs = re.findall(r"COPY\s+--from=\S+\s+(\S+)", run)
        brew_bins = re.findall(r"bin\.install\s+(.*)", run)
        pack_candidates = copy_srcs + [b for line in brew_bins
                                       for b in re.findall(r"[A-Za-z0-9_.-]+", line)
                                       if not b.startswith("#")]
        for cand in pack_candidates:
            cand = cand.rstrip("\"',")
            if not cand or cand.endswith("/"):
                continue
            base = Path(cand).name
            if not base or base.endswith((".zip", ".tar.gz", ".sh", ".rb", ".plist")):
                continue
            if binaries and base in binaries:
                continue
            if base in libraries:
                add("WF-PACKAGED-LIBRARY", "error", wf, where,
                    f"packaging installs '{base}' but it is a CMake library target, not a runnable binary",
                    "drop it from the shipped set, or build the executable that links it",
                    f"libraries: {', '.join(sorted(libraries))}")
                continue
            if binaries and base not in binaries:
                add("WF-PACKAGED-BINARY", "warn", wf, where,
                    f"packaging references '{base}' which no CMake target produces",
                    "drop it, or set OUTPUT_NAME on the intended target",
                    f"known: {', '.join(sorted(binaries))}")

        # 6. tool used with no install step anywhere in the repo
        #    The install may live in the calling workflow, not this file:
        #    a composite action can rely on a toolchain the job set up.
        for tool, hint in TOOL_HINTS.items():
            if tool not in repo_tools and re.search(rf"(^|[\s/\"']){tool}([\s\"']|$)", run):
                add("WF-MISSING-TOOLCHAIN", "warn", wf, where,
                    f"uses `{tool}` but nothing in this repo installs it",
                    hint)

        # 7. ./appimagetool style tool that is never fetched
        for m in re.finditer(r"^\s*\.?/?([\w./-]*(?:appimagetool|linuxdeploy[\w.-]*))\s", run, re.M):
            tool = m.group(1)
            if tool.endswith(".sh"):
                continue
            if not re.search(rf"(curl|wget|Invoke-WebRequest|apt-get install|brew install)[^\n]*{re.escape(Path(tool).name)}", repo_text):
                add("WF-UNDOWNLOADED-TOOL", "error", wf, where,
                    f"runs '{tool}' but nothing in this repo downloads or installs it",
                    "add the download step (or install the package) before use")

    # 8. artifact name symmetry
    for p in find_workflows(root):
        if only and only not in str(p.relative_to(root)):
            continue
        rel = str(p.relative_to(root))
        try:
            cfg = yaml.safe_load(p.read_text()) or {}
        except yaml.YAMLError:
            continue
        jobs = cfg.get("jobs") or {}
        produced = set()
        needed = {}
        for jname, job in jobs.items():
            job = job or {}
            for dep in ([job["needs"]] if isinstance(job.get("needs"), str) else (job.get("needs") or [])):
                needed.setdefault(str(dep), []).append(jname)
            for step in steps_of(job):
                u = action_ref(step)
                if u.startswith("actions/upload-artifact"):
                    produced.add(str((step.get("with") or {}).get("name") or ""))
                if u.startswith("actions/download-artifact"):
                    needed.setdefault("__download__" + str(jname), set())
                    needed["__download__" + str(jname)].add(str((step.get("with") or {}).get("name") or ""))
        for jname, artifact in list(needed.items()):
            if jname.startswith("__download__"):
                for a in artifact:
                    if a and a not in produced:
                        add("WF-ARTIFACT", "error", rel, f"{rel}:{jname}",
                            f"downloads artifact '{a}' that no job in this workflow uploads",
                            "align artifact names or split the workflow")
        for dep, consumers in needed.items():
            if dep.startswith("__download__") or dep not in jobs:
                continue
        # unreachable release steps
        triggers = cfg.get(True) or cfg.get("on") or {}
        trigger_names = set(triggers.keys()) if isinstance(triggers, dict) else set()
        for jname, job in (cfg.get("jobs") or {}).items():
            job = job or {}
            for idx, step in enumerate(steps_of(job)):
                cond = str(step.get("if") or "")
                m = re.search(r"github\.event_name\s*==\s*['\"](\w+)['\"]", cond)
                if m and trigger_names and m.group(1) not in trigger_names:
                    add("WF-UNREACHABLE", "warn", rel, f"{rel}:{jname}:{step.get('name') or idx}",
                        f"step is gated on github.event_name == '{m.group(1)}' but this workflow "
                        f"only triggers on {sorted(trigger_names)}",
                        "add the missing trigger, or move the release upload into a release workflow")

    # 9. matrix that produces duplicate outputs
    for p in find_workflows(root):
        rel = str(p.relative_to(root))
        if only and only not in rel:
            continue
        try:
            cfg = yaml.safe_load(p.read_text()) or {}
        except yaml.YAMLError:
            continue
        for jname, job in (cfg.get("jobs") or {}).items():
            strat = (job or {}).get("strategy") or {}
            include = strat.get("matrix", {}).get("include") if isinstance(strat.get("matrix"), dict) else None
            if not include:
                continue
            keys = [k for k in ("os", "arch") if any(k in e for e in include)]
            seen: dict[tuple, int] = {}
            for e in include:
                sig = tuple(e.get(k) for k in ("arch", "os", "platform", "abi"))
                seen[sig] = seen.get(sig, 0) + 1
            dupes = {k: v for k, v in seen.items() if v > 1 and all(x for x in k)}
            if dupes:
                add("WF-MATRIX-DUP", "error", rel, f"{rel}:{jname}",
                    f"matrix entries {dupes} produce the same output; a consumer expects a variant that is never built",
                    "give each entry a distinct os/arch, or add the missing variant",
                    f"entries: {json.dumps(include)}")

    # 10. release job writing without permissions
    for p in find_workflows(root):
        rel = str(p.relative_to(root))
        if only and only not in rel:
            continue
        try:
            cfg = yaml.safe_load(p.read_text()) or {}
        except yaml.YAMLError:
            continue
        for jname, job in (cfg.get("jobs") or {}).items():
            job = job or {}
            perms = job.get("permissions")
            uses_release = any(action_ref(s) in (
                "softprops/action-gh-release@v2",
                "actions/create-release",
                "gh-release",
            ) for s in steps_of(job))
            pushes_git = any(re.search(r"\bgit push\b", str(s.get("run") or "")) for s in steps_of(job))
            if (uses_release or pushes_git) and perms is None:
                add("WF-PERMISSIONS", "warn", rel, f"{rel}:{jname}",
                    f"job '{jname}' publishes or pushes but declares no permissions block",
                    "add `permissions: {contents: write}`")

    # 11. multi-line shell that can swallow a non-zero exit code
    # Counting/display pipelines (| wc, | sort, | head -N on a listing) are
    # harmless; a build/test command routed through tee/grep is not.
    benign = re.compile(r"\|\s*(?:wc|sort|uniq|cat|xargs|basename|dirname)\b[^\n]*")
    for rel, jname, idx, sname, step in iter_steps_with_context(root):
        if only and only not in rel:
            continue
        run = str(step.get("run") or "")
        if len(run.splitlines()) < 4:
            continue
        shell = step.get("shell")
        if shell:
            continue
        if run.lstrip().startswith(("set -", "bash -", "sh -")) or "set -euo pipefail" in run:
            continue
        gated = benign.sub(" ", run)
        gated = re.sub(r"\|\s*head\s+-\d+\s*$", " ", gated, flags=re.M)
        # A pipeline inside an `if`/`while`/`until` condition is a test whose
        # exit code is the point. That usage is correct.
        gated = re.sub(r"^\s*(?:if|while|until|elif)\s.*$", " ", gated, flags=re.M)
        if re.search(r"\|\s*(tee|grep|head|tail)\b", gated) and "PIPESTATUS" not in run and "set -o pipefail" not in run and "||" not in run:
            # Severity depends on what is being piped: losing the exit code of a
            # build/verify/publish command hides a real failure; losing it on a
            # version-string lookup only costs a fallback path.
            piped = " ".join(re.findall(r"([A-Za-z0-9_.\-/]+)[^\n|]*\|", gated))
            loud = re.search(r"\b(cmake|make|ninja|cargo|rustc|clang|gcc|g\+\+|go|flutter|dart|pytest|ctest|gh|curl|wget|unzip|tar|zip|shasum|sha256sum|git-cliff|appimagetool|codesign|xcodebuild|rsync|scp)\b", piped)
            add("WF-PIPEFAIL", "error" if loud else "warn", rel, f"{rel}:{jname}:{sname}",
                f"'{piped.strip()}' is piped without pipefail or PIPESTATUS"
                + (", so a non-zero exit code is discarded and the step can report success "
                   "while the command failed" if loud else "; only a fallback path is lost here"),
                "add `set -o pipefail`, then capture the real code with `${PIPESTATUS[0]}` and exit with it")

    # 12. build step that compiles the vendored submodule without checkout
    #     Only build invocations count: a release body full of
    #     github.com/usexfg/fuego-suite URLs is not a submodule build.
    SUBMODULE_RE = r"external/secp256k1|fuego-suite/|libsecp256k1|USE_VENDORED_SECP256K1"
    BUILD_RE = r"\b(cmake|cargo|make|ninja|go\s+build|flutter\s+build|dotnet|gradle)\b"
    for p in find_workflows(root):
        rel = str(p.relative_to(root))
        if only and only not in rel:
            continue
        try:
            cfg = yaml.safe_load(p.read_text(errors="replace")) or {}
        except yaml.YAMLError:
            continue
        for jname, job in (cfg.get("jobs") or {}).items():
            job = job or {}
            steps = steps_of(job)
            co = [s for s in steps if action_ref(s).startswith("actions/checkout")]
            if co and not any((s.get("with") or {}).get("submodules") for s in co):
                build_lines = [
                    ln for ln in " ".join(str(s.get("run") or "") for s in steps).splitlines()
                    if re.search(BUILD_RE, ln) and not re.search(r"https?://|github\.com", ln)
                ]
                joined = "\n".join(build_lines)
                if joined and re.search(SUBMODULE_RE, joined):
                    add("WF-SUBMODULES", "error", rel, f"{rel}:{jname}",
                        "builds a submodule/vendored path (USE_VENDORED_SECP256K1 defaults to ON) "
                        "but checkout does not fetch submodules",
                        "add `with: {submodules: recursive}`")

    # 13. an asset variant that a consumer expects but no job builds
    #     (e.g. a macos-intel URL/sha in the Homebrew formula when the matrix
    #      only produces arm64 artifacts)
    for p in find_workflows(root):
        rel = str(p.relative_to(root))
        if only and only not in rel:
            continue
        txt = p.read_text(errors="replace")
        # Literal variant names only (skip `xfg-macos-${{ matrix.arch }}-`,
        # which is a template rather than a concrete asset name).
        literal = set(re.findall(r"xfg-((?:[a-z0-9]+-)*[a-z0-9]+)(?=-)", txt))
        literal = {v for v in literal if "${" not in v}
        cfg = yaml.safe_load(txt) or {}
        produced: set[str] = set()
        for jname, job in (cfg.get("jobs") or {}).items():
            steps = steps_of(job or {})
            body = " ".join(
                str(s.get("run") or "") + " " + str((s.get("with") or {}).get("name") or "")
                for s in steps
            )
            builds_artifact = (
                re.search(r"\bzip\s+-|\btar\s+-[a-z]*c|Compress-Archive|appimagetool|"
                          r"docker/build-push-action|actions/upload-artifact", body)
                is not None
            )
            if not builds_artifact:
                continue
            matrix_values = {
                str(val)
                for entry in (((job or {}).get("strategy") or {}).get("matrix") or {}).get("include") or []
                for val in entry.values()
            } | {
                str(val)
                for key, vals in (((job or {}).get("strategy") or {}).get("matrix") or {}).items()
                if isinstance(vals, list) and key != "include"
                for val in vals
            }
            for v in literal:
                if re.search(rf"xfg-{re.escape(v)}(?:-|$)", body):
                    produced.add(v)
                    continue
                head, _, tail = v.partition("-")
                # `xfg-macos-${{ matrix.arch }}` only covers macos-<arch> when the
                # matrix actually offers <arch>.
                if tail and re.search(rf"xfg-{re.escape(head)}-\$\{{", body) and (
                    tail in matrix_values
                    or any(mv in tail or tail in mv for mv in matrix_values if mv)
                ):
                    produced.add(v)
        unbuilt = sorted(v for v in literal if v not in produced)
        if unbuilt and produced:
            add("WF-ASSET-VARIANT", "error", rel, rel,
                f"workflow references asset variant(s) {unbuilt} that no build job produces "
                f"(built: {sorted(produced)})",
                "add the missing matrix entry/job, or stop publishing a variant you never build",
                "a formula or release body pointing at an unbuilt asset installs a broken sha")

# 14. a dependency install whose failure is swallowed
    #     `brew install ... || true` turns a missing package into a confusing
    #     CMake error three steps later instead of a clear one here.
    INSTALL_RE = r"\b(apt-get|apt|brew|pip3?|npm|yarn|cargo\s+install|go\s+install|gem|pkg_add|dnf|yum)\b"
    for rel, jname, idx, sname, step in iter_steps_with_context(root):
        if only and only not in rel:
            continue
        run = str(step.get("run") or "")
        for m in re.finditer(rf"({INSTALL_RE}[^\n]*?)\|\|\s*(true|:)\b", run):
            cmd = m.group(1).strip()
            add("WF-SWALLOWED-INSTALL", "error", rel, f"{rel}:{jname}:{sname}",
                f"'{cmd}' is followed by `|| true`, so a failed dependency install is ignored",
                "drop the `|| true` so the step fails where the problem is, "
                "or use `|| echo` with an explicit fallback that is verified later",
                "a missing dependency should fail here, not as a CMake error later")
    for p in sorted((root / ".github/actions").glob("*/action.yml")) if (root / ".github/actions").is_dir() else []:
        rel = str(p.relative_to(root))
        try:
            cfg = yaml.safe_load(p.read_text(errors="replace")) or {}
        except yaml.YAMLError:
            continue
        for step in list((cfg.get("runs") or {}).get("steps") or []):
            run = str(step.get("run") or "")
            for m in re.finditer(rf"({INSTALL_RE}[^\n]*?)\|\|\s*(true|:)\b", run):
                add("WF-SWALLOWED-INSTALL", "error", rel, f"{rel}:{step.get('name') or 'step'}",
                    f"'{m.group(1).strip()}' is followed by `|| true`, so a failed dependency install is ignored",
                    "drop the `|| true` so the step fails where the problem is")

    findings.sort(key=lambda f: (f["severity"] != "error", f["workflow"], f["id"]))
    # Collapse repeats: one line that trips the same rule six times is one defect.
    seen: set[tuple] = set()
    unique: list[dict] = []
    for f in findings:
        sig = (f["id"], f["workflow"], f["where"], f["message"])
        if sig in seen:
            continue
        seen.add(sig)
        unique.append(f)
    findings = unique
    return {"repo": repo, "root": str(root),
            "status": "FAIL" if any(f["severity"] == "error" for f in findings) else ("WARN" if findings else "PASS"),
            "finding_count": len(findings),
            "errors": sum(1 for f in findings if f["severity"] == "error"),
            "findings": findings}


# ──────────────────────────────────────────────────────────────────────────────
# classify -- log -> layer + owner
# ──────────────────────────────────────────────────────────────────────────────
ERROR_LINE = re.compile(
    r"(?:^|\s)(?:error|Error|ERROR|fatal error|FAILED|Exception|assertion failed|Assertion)"
    r"[^\n]{0,400}"
)


def first_meaningful_errors(text: str, limit: int = 12) -> list[str]:
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("##[group]") or s.startswith("##[endgroup]"):
            continue
        if re.match(r"^\s*\d+:\d+ ", s):  # GH annotation prefix
            s = s.split(" ", 1)[-1]
        if ERROR_LINE.search(s) or re.search(r"\b(error|Error):", s):
            out.append(s[:300])
        if len(out) >= limit:
            break
    return out


def classify_text(text: str) -> dict:
    hits_source: list[dict] = []
    hits_workflow: list[dict] = []
    for pat, owner, note in SOURCE_SIGNATURES:
        for m in re.finditer(pat, text, re.I | re.M):
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            evidence = text[line_start:line_end if line_end > 0 else len(text)].strip()[:300]
            hits_source.append({"owner": owner, "note": note, "signature": pat, "evidence": evidence})
            break
    for pat, owner, note in WORKFLOW_SIGNATURES:
        for m in re.finditer(pat, text, re.I | re.M):
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            evidence = text[line_start:line_end if line_end > 0 else len(text)].strip()[:300]
            hits_workflow.append({"owner": owner, "note": note, "signature": pat, "evidence": evidence})
            break

    if hits_source:
        layer = "source"
        owner = hits_source[0]["owner"]
    elif hits_workflow:
        layer = "workflow"
        owner = hits_workflow[0]["owner"]
    elif STEP_FAILED_PREFIX.search(text):
        layer = "unknown"
        owner = SKILL
    else:
        layer = "unknown"
        owner = SKILL

    return {
        "layer": layer,
        "owner_skill": owner,
        "confidence": "high" if (hits_source or hits_workflow) else "low",
        "source_signatures": hits_source[:6],
        "workflow_signatures": hits_workflow[:6],
        "errors": first_meaningful_errors(text),
        "next_step": {
            "workflow": "fix the workflow YAML/run-script in this repo; re-run lint; never relax the build to go green",
            "source": f"STOP. This is a source defect. Hand off to fuego-orchestrator -> {owner}. Do not edit the workflow to mask it.",
            "unknown": "extract the failing step and job, then re-classify with more log context",
        }[layer],
    }


def classify_from_gh(root: Path, run_id: str) -> dict:
    """Fetch a run's failing logs via gh. gh is optional."""
    try:
        proc = subprocess.run(
            ["gh", "run", "view", run_id, "--log-failed"],
            cwd=str(root), capture_output=True, text=True, timeout=180,
        )
    except (OSError, FileNotFoundError) as exc:
        return {"layer": "unknown", "owner_skill": SKILL, "error": f"gh unavailable: {exc}"}
    except subprocess.TimeoutExpired:
        return {"layer": "unknown", "owner_skill": SKILL, "error": "gh run view timed out"}
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"layer": "unknown", "owner_skill": SKILL,
                "error": proc.stderr.strip()[:500] or "no failed logs returned"}
    out = classify_text(proc.stdout)
    out["source"] = f"gh run view {run_id} --log-failed"
    return out


# ──────────────────────────────────────────────────────────────────────────────
# catalog -- ground truth the model must not guess
# ──────────────────────────────────────────────────────────────────────────────
def catalog(root: Path, repo: str) -> dict:
    return {
        "repo": repo,
        "root": str(root),
        "workflows": [str(p.relative_to(root)) for p in find_workflows(root)],
        "cmake_targets": sorted(cmake_targets(root)),
        "cmake_output_names": sorted(binary_names(root)),
        "go_modules": sorted(str(p.parent.relative_to(root)) for p in root.rglob("go.mod") if ".git" not in p.parts),
        "cargo_manifests": sorted(str(p.relative_to(root)) for p in root.rglob("Cargo.toml") if ".git" not in p.parts)[:40],
        "local_actions": sorted(local_actions(root)),
    }


# ──────────────────────────────────────────────────────────────────────────────
# brewcheck -- do the brew packages the workflows install still exist?
# Network-dependent, and the only command in this tool that is.
# ──────────────────────────────────────────────────────────────────────────────
BREW_API = "https://formulae.brew.sh/api/formula/{name}.json"
# brew packages the workflows use that are not from homebrew-core.
BREW_IGNORED = {"mas", "cask"}


def brew_packages(root: Path) -> list[tuple[str, str, str]]:
    """(package, workflow, job) for every `brew install` token.

    Composite actions count too: they run on the runner exactly like a
    workflow step does.
    """
    found: list[tuple[str, str, str]] = []
    sources: list[tuple[str, str, list[dict]]] = []
    for p in find_workflows(root):
        rel = str(p.relative_to(root))
        try:
            cfg = yaml.safe_load(p.read_text(errors="replace")) or {}
        except yaml.YAMLError:
            continue
        for jname, job in (cfg.get("jobs") or {}).items():
            sources.append((rel, jname, steps_of(job or {})))
    for p in sorted((root / ".github/actions").glob("*/action.yml")) if (root / ".github/actions").is_dir() else []:
        rel = str(p.relative_to(root))
        try:
            cfg = yaml.safe_load(p.read_text(errors="replace")) or {}
        except yaml.YAMLError:
            continue
        steps = list((cfg.get("runs") or {}).get("steps") or [])
        sources.append((rel, "composite", steps))
    for rel, jname, steps in sources:
        for step in steps:
            run = str(step.get("run") or "")
            for m in re.finditer(r"brew\s+install\s+([^\n|;&]+)", run):
                for tok in m.group(1).split():
                    tok = tok.strip("'\"")
                    if not tok or tok.startswith("-"):
                        continue
                    if tok in BREW_IGNORED:
                        continue
                    found.append((tok, rel, jname))
    return found


def _brew_formula(name: str):
    """Fetch a homebrew-core formula, resolving versioned aliases.

    homebrew-core moved to versioned ICU formulae: the canonical name is
    `icu4c@78` and it lists `icu4c` as an alias, so `brew install icu4c`
    still works even though /formula/icu4c.json 404s. A 404 is only a defect
    when no versioned formula claims the name as an alias.
    """
    import urllib.error
    import urllib.request

    def get(n: str):
        try:
            with urllib.request.urlopen(BREW_API.format(name=n), timeout=20) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError:
            return None
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            return "UNREACHABLE"

    data = get(name)
    if data == "UNREACHABLE":
        return None, "unreachable", "could not reach the Homebrew API"
    if data is not None:
        return data, "OK", ""
    for major in list(range(95, 60, -1)) + list(range(9, 0, -1)):
        data = get(f"{name}@{major}")
        if data == "UNREACHABLE":
            return None, "unreachable", "could not reach the Homebrew API"
        if data and name in (data.get("aliases") or []):
            return data, "OK", f"alias of {data.get('full_name')}"
    return None, "MISSING", f"homebrew-core has no formula '{name}' and no versioned alias claims it"


def brewcheck(root: Path) -> dict:
    pkgs = brew_packages(root)
    results = []
    for name, wf, job in pkgs:
        entry = {"package": name, "workflow": wf, "job": job, "status": "UNKNOWN", "detail": ""}
        data, status, detail = _brew_formula(name)
        if status == "OK":
            if data.get("disabled"):
                entry["status"] = "DISABLED"
                entry["detail"] = "formula is disabled in homebrew-core"
            elif data.get("deprecated"):
                entry["status"] = "DEPRECATED"
                entry["detail"] = f"deprecated: {data.get('deprecated')}"
            else:
                entry["status"] = "OK"
                entry["detail"] = f"stable {data.get('versions', {}).get('stable')}"
                if detail:
                    entry["detail"] += f" ({detail})"
        else:
            entry["status"] = "UNVERIFIED" if status == "unreachable" else "MISSING"
            entry["detail"] = detail
        results.append(entry)
    bad = [r for r in results if r["status"] in ("MISSING", "DISABLED")]
    deprecated = [r for r in results if r["status"] == "DEPRECATED"]
    unverified = [r for r in results if r["status"] == "UNVERIFIED"]
    return {
        "repo": detect_repo(root),
        "status": "FAIL" if bad else ("WARN" if deprecated or unverified else "PASS"),
        "checked": len(results),
        "packages": results,
        "notes": [
            "a versioned formula can still answer to its unversioned alias "
            "(icu4c@78 lists 'icu4c' as an alias), so a 404 on the plain name "
            "is only a defect when the package has no alias either",
        ],
    }


# ──────────────────────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path.cwd())
    ap.add_argument("--repo", choices=["suite", "valise", "auto"], default="auto")
    ap.add_argument("--json", action="store_true", help="emit JSON only")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("inventory")
    lp = sub.add_parser("lint")
    lp.add_argument("--workflow")
    cp = sub.add_parser("classify")
    cp.add_argument("--log", help="path to a CI log, or - for stdin")
    cp.add_argument("--run", help="GitHub Actions run id (requires gh)")
    sub.add_parser("catalog")
    sub.add_parser("brewcheck")
    args = ap.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        sys.stderr.write(f"ci_doctor: --root {root} is not a directory\n")
        return 2
    repo = detect_repo(root) if args.repo == "auto" else args.repo

    if args.cmd == "inventory":
        print(json.dumps(inventory(root, repo), indent=2))
        return 0
    if args.cmd == "lint":
        result = lint(root, repo, args.workflow)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"ci_doctor lint: {result['status']}  "
                  f"({result['errors']} error / {result['finding_count']} total)")
            if not result["findings"]:
                print("no workflow-layer defects found from static evidence")
            for f in result["findings"]:
                print(f"  [{f['severity']}] {f['id']} {f['workflow']}")
                print(f"      at    {f['where']}")
                print(f"      why   {f['message']}")
                print(f"      fix   {f['fix']}")
                if f["evidence"]:
                    print(f"      note  {f['evidence'][:200]}")
        return 1 if result["status"] == "FAIL" else 0
    if args.cmd == "classify":
        if args.run:
            result = classify_from_gh(root, args.run)
        else:
            log = args.log
            if not log:
                sys.stderr.write("ci_doctor classify: pass --log <file>|- or --run <id>\n")
                return 2
            text = sys.stdin.read() if log == "-" else Path(log).read_text(errors="replace")
            result = classify_text(text)
        print(json.dumps(result, indent=2))
        return 0
    if args.cmd == "catalog":
        print(json.dumps(catalog(root, repo), indent=2))
        return 0
    if args.cmd == "brewcheck":
        result = brewcheck(root)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"ci_doctor brewcheck: {result['status']} ({result['checked']} packages)")
            for r in result["packages"]:
                print(f"  [{r['status']:10}] {r['package']:14} {r['detail']}")
        return 1 if result["status"] == "FAIL" else 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())