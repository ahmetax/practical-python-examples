# Author: Ahmet Aksoy & Claude
# Date: 07.01.2027
# Python3.12 Ubuntu 24.04
"""
Compare models on the same coding tasks: score, cost, tokens and run-to-run spread.

Usage:
    python3 main.py <outputs_dir> <checker.py>

<outputs_dir> holds `claude -p --output-format json` results named
<task>_<model>_<n>.json (the answer must contain one ```python block).
<checker.py> is run as `python3 -I checker.py <task> <file.py>` and prints
tab-separated lines: <test name> <TAB> GEÇTİ|KALDI <TAB> <detail>.
"""
import concurrent.futures as cf
import json
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


def evaluate(json_file: Path, checker: Path) -> dict:
    task, model, n = json_file.stem.split("_")
    data = json.loads(json_file.read_text(encoding="utf-8"))
    block = re.search(r"```python\n(.*?)```", data["result"], re.S)
    code_file = json_file.with_suffix(".py")
    code_file.write_text(block.group(1) if block else "# NO CODE BLOCK\n", encoding="utf-8")
    row = {"task": task, "model": model, "n": int(n), "cost": data.get("total_cost_usd") or 0.0,
           "tokens": data.get("usage", {}).get("output_tokens") or 0,
           "ms": data.get("duration_ms") or 0, "tests": {}}
    try:
        p = subprocess.run(["python3", "-I", str(checker), task, str(code_file)],
                           capture_output=True, text=True, timeout=180)
        for line in p.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                row["tests"][parts[0]] = parts[1] == "GEÇTİ"
    except subprocess.TimeoutExpired:
        pass
    return row


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    folder, checker = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    with cf.ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(lambda f: evaluate(f, checker), sorted(folder.glob("*.json"))))
    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_model[r["model"]].append(r)
    print(f"{'model':8} {'runs':>4} {'passed':>9} {'cost $':>8} {'$/run':>8} {'tokens/run':>10} {'s/run':>6}")
    for model, rs in sorted(by_model.items()):
        passed, total = sum(sum(r["tests"].values()) for r in rs), sum(len(r["tests"]) for r in rs)
        cost = sum(r["cost"] for r in rs)
        print(f"{model:8} {len(rs):>4} {passed:>4}/{total:<4} {cost:>8.3f} {cost/len(rs):>8.4f} "
              f"{statistics.mean(r['tokens'] for r in rs):>10.0f} {statistics.mean(r['ms'] for r in rs)/1000:>6.1f}")
    print("\nPer task: spread of passed tests across runs (min-max)")
    for task in sorted({r["task"] for r in rows}):
        for model, rs in sorted(by_model.items()):
            sc = [sum(r["tests"].values()) for r in rs if r["task"] == task]
            print(f"  {task:9} {model:8} {min(sc)}-{max(sc)} of {max(len(r['tests']) for r in rs if r['task'] == task)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
