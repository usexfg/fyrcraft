import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def run_domain(skill_root: Path, project_root: Path | None = None, execute_gates: bool = False):
    contract = json.loads((skill_root / "references/harness.json").read_text())
    checks = []
    skill = (skill_root / "SKILL.md").read_text()
    checks.append({
        "check": "skill identity",
        "status": "PASS" if re.search(r"^name: " + re.escape(contract["skill"]) + r"$", skill, re.M) else "FAIL",
    })
    for relative in contract["required_resources"]:
        checks.append({
            "check": relative,
            "status": "PASS" if (skill_root / relative).is_file() else "FAIL",
        })
    for source in contract["source_checks"]:
        owner = source.get("only_in")
        if project_root is None:
            checks.append({"check": source["path"], "status": "NOT_RUN",
                           "reason": "Supply --root for source verification"})
            continue
        if owner and not _is_owner_repo(project_root, owner):
            checks.append({"check": source["path"], "status": "SKIP", "reason": f"not a {owner} checkout"})
            continue
        target = (project_root / source["path"]).resolve()
        if not target.is_relative_to(project_root.resolve()):
            raise ValueError("Harness path escapes the project")
        passed = target.is_file() and all(
            re.search(p, target.read_text(errors="replace"), re.S) for p in source["patterns"]
        )
        checks.append({"check": source["path"], "status": "PASS" if passed else "FAIL"})
    for gate in contract["gates"]:
        if not execute_gates or project_root is None:
            checks.append({"check": gate["name"], "status": "NOT_RUN",
                           "reason": "Use --execute-gates to run the self-test"})
            continue
        argv = [value.replace("{skill}", str(skill_root)) for value in gate["argv"]]
        try:
            result = subprocess.run(argv, cwd=project_root, capture_output=True, text=True,
                                    timeout=gate.get("timeout_seconds", 120), shell=False)
            checks.append({
                "check": gate["name"],
                "status": "PASS" if result.returncode == 0 else "FAIL",
                "exit_code": result.returncode,
                "output": (result.stdout + result.stderr)[-5000:],
            })
        except (OSError, subprocess.TimeoutExpired) as error:
            checks.append({"check": gate["name"], "status": "FAIL", "error": str(error)})
    failed = any(c["status"] == "FAIL" for c in checks)
    pending = any(c["status"] == "NOT_RUN" for c in checks)
    return {
        "skill": contract["skill"],
        "status": "FAIL" if failed else "PASS_WITH_GATES_PENDING" if pending else "PASS",
        "checks": checks,
        "model_api_calls": 0,
        "behavior_scenarios": contract["scenarios"],
        "behavior_scenarios_automatically_judged": False,
    }


def _is_owner_repo(project_root: Path, owner: str) -> bool:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ci_doctor  # noqa: PLC0415
    return ci_doctor.detect_repo(project_root) == owner


def main():
    parser = argparse.ArgumentParser(description="Run the fuego-ci-fix skill contract without model API calls")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--skill", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--execute-gates", action="store_true")
    args = parser.parse_args()
    result = run_domain(
        args.skill.resolve(),
        args.root.resolve() if args.root else None,
        args.execute_gates,
    )
    print(json.dumps(result, indent=2))
    return result["status"] == "FAIL"


if __name__ == "__main__":
    sys.exit(main())