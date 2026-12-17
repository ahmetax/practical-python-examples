# Author: Ahmet Aksoy & Claude
# Date: 31.12.2026
# Python3.12 Ubuntu 24.04
"""
Test suite audit: coverage, mutation score and "known bug" check.

Usage:
    python3 main.py <project_dir> <fixed_main.py>

<project_dir> must contain main.py (the code with a known bug) and tests/.
<fixed_main.py> is the same code with only the known bug fixed.

A suite "catches" the known bug when it passes on the fixed code and fails on
the original. A suite that fails on the fixed code pins the buggy behaviour.
Requires pytest, pytest-cov and mutmut (mutmut 3.x) on PATH.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PYPROJECT = """[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]

[tool.mutmut]
source_paths = ["main.py"]
pytest_add_cli_args_test_selection = ["tests/"]

[tool.coverage.report]
exclude_also = ["if __name__ == .__main__.:"]
"""


def run(cmd: list[str], cwd: Path, timeout: int = 1500) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def pytest_summary(cwd: Path) -> dict[str, int]:
    out = run(["pytest", "-q", "-p", "no:cacheprovider"], cwd).stdout
    count = lambda word: int(m.group(1)) if (m := re.search(rf"(\d+) {word}", out)) else 0
    return {"passed": count("passed"), "failed": count("failed"), "errors": count("error")}


def make_copy(project: Path, main_py: Path, dest: Path) -> Path:
    shutil.copytree(project, dest, ignore=shutil.ignore_patterns(
        "__pycache__", ".pytest_cache", "mutants", ".coverage", "main.py"))
    shutil.copy(main_py, dest / "main.py")
    (dest / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    return dest


def clean(r: dict[str, int]) -> bool:
    return r["failed"] == 0 and r["errors"] == 0 and r["passed"] > 0


def audit(project: Path, fixed: Path) -> dict:
    result: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        orig = make_copy(project, project / "main.py", Path(tmp) / "orig")
        fix = make_copy(project, fixed, Path(tmp) / "fixed")
        result["original"] = pytest_summary(orig)
        result["fixed"] = pytest_summary(fix)
        result["catches_known_bug"] = clean(result["fixed"]) and not clean(result["original"])
        result["pins_buggy_behaviour"] = not clean(result["fixed"]) and clean(result["original"])
        target = orig if clean(result["original"]) else fix if clean(result["fixed"]) else None
        if target is None:
            return result
        result["mutated"] = "original" if target is orig else "fixed"
        run(["pytest", "-q", "-p", "no:cacheprovider", "--cov=main", "--cov-branch",
             "--cov-report=json:cov.json"], target)
        totals = json.loads((target / "cov.json").read_text())["totals"]
        result["branch_coverage_pct"] = round(
            (totals["covered_lines"] + totals["covered_branches"])
            / (totals["num_statements"] + totals["num_branches"]) * 100, 1)
        run(["mutmut", "run"], target)
        listing = run(["mutmut", "results", "--all", "true"], target).stdout
        counts: dict[str, int] = {}
        for line in listing.splitlines():
            if m := re.match(r"\s*\S+: (\w[\w ]*)$", line):
                counts[m.group(1)] = counts.get(m.group(1), 0) + 1
        total = sum(counts.values())
        killed = counts.get("killed", 0) + counts.get("timeout", 0)
        result["mutants"] = counts
        result["mutation_score_pct"] = round(killed / total * 100, 1) if total else None
    return result


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    project, fixed = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    print(json.dumps(audit(project, fixed), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
