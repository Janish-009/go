#!/usr/bin/env python3
"""Verification runner for R63-T041 (exercises/practice/perfect-numbers)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


def run_cmd(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    exercise_dir = repo_root / "exercises" / "practice" / "perfect-numbers"
    work_dir = repo_root / "work" / "R63-T041"
    work_dir.mkdir(parents=True, exist_ok=True)

    config_path = exercise_dir / ".meta" / "config.json"
    tests_toml_path = exercise_dir / ".meta" / "tests.toml"

    config = json.loads(config_path.read_text(encoding="utf-8"))
    toml_raw = tests_toml_path.read_text(encoding="utf-8")
    toml_data = tomllib.loads(toml_raw)

    files_cfg = config.get("files", {})
    solution_files = files_cfg.get("solution", [])
    example_files = files_cfg.get("example", [])
    test_files = files_cfg.get("test", [])

    if not solution_files or not example_files or not test_files:
        print("Missing solution/example/test entries in .meta/config.json", file=sys.stderr)
        return 1

    target_uuids = [
        "163e8e86-7bfd-4ee2-bd68-d083dc3381a3",
        "169a7854-0431-4ae0-9815-c3b6d967436d",
        "ee3627c4-7b36-4245-ba7c-8727d585f402",
    ]

    go_ver = run_cmd(["go", "version"], repo_root)
    py_ver_str = sys.version.replace("\n", " ")

    cases_list = []
    if isinstance(toml_data, dict):
        for k, v in toml_data.items():
            if isinstance(v, dict) and "description" in v:
                cases_list.append((k, v))
            elif isinstance(v, list):
                for item in v:
                    if isinstance(item, dict):
                        cases_list.append((k, item))

    included_count = sum(1 for _, c in cases_list if c.get("include", True) is not False)
    excluded_count = sum(1 for _, c in cases_list if c.get("include", True) is False)

    with tempfile.TemporaryDirectory(prefix="r63_t041_") as tmp:
        tmp_path = Path(tmp)
        scratch_dir = tmp_path / "perfect-numbers"
        shutil.copytree(exercise_dir, scratch_dir, symlinks=True)

        if not (scratch_dir / "go.mod").exists():
            root_gomod = repo_root / "go.mod"
            if root_gomod.exists():
                shutil.copy2(root_gomod, scratch_dir / "go.mod")
            else:
                init_res = run_cmd(["go", "mod", "init", "perfectnumbers"], scratch_dir)
                if init_res.returncode != 0:
                    print(init_res.stderr, file=sys.stderr)
                    return init_res.returncode

        for idx, sol_rel in enumerate(solution_files):
            ex_rel = example_files[min(idx, len(example_files) - 1)]
            src_example = scratch_dir / ex_rel
            dst_solution = scratch_dir / sol_rel
            dst_solution.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_example, dst_solution)

        test_proc = run_cmd(["go", "test", "-v", "-count=1", "./..."], scratch_dir)

    combined_output = (test_proc.stdout or "") + "\n" + (test_proc.stderr or "")
    passed_tests = re.findall(r"^--- PASS:\s+(\S+)", combined_output, flags=re.MULTILINE)
    executed_count = len(passed_tests)

    assertions = {
        "toml_valid": True,
        "target_uuids_present_in_toml": all(u in toml_raw for u in target_uuids),
        "go_test_exit_zero": test_proc.returncode == 0,
        "non_zero_tests_executed": executed_count > 0,
    }

    report = {
        "task": "R63-T041",
        "exercise": "exercises/practice/perfect-numbers",
        "tool_versions": {
            "python": py_ver_str,
            "go": go_ver.stdout.strip(),
        },
        "inputs": {
            "config_path": str(config_path.relative_to(repo_root)),
            "tests_toml_path": str(tests_toml_path.relative_to(repo_root)),
            "target_uuids": target_uuids,
        },
        "expected": {
            "go_test_returncode": 0,
            "min_passed_tests": 1,
            "all_target_uuids_documented": True,
        },
        "actual": {
            "go_test_returncode": test_proc.returncode,
            "passed_test_count": executed_count,
            "passed_tests": passed_tests,
            "included_cases_in_toml": included_count,
            "excluded_cases_in_toml": excluded_count,
            "assertions": assertions,
        },
        "go_test_output": combined_output,
    }

    (work_dir / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (work_dir / "tool_versions.txt").write_text(
        f"Python: {py_ver_str}\nGo: {go_ver.stdout.strip()}\n", encoding="utf-8"
    )

    print(f"Executed/passed test entries: {executed_count} (included={included_count}, excluded={excluded_count})")
    if not all(assertions.values()):
        print(f"Assertion failed: {assertions}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
