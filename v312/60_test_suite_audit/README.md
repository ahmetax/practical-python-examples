# Project 60: Audit a Test Suite — Coverage, Mutation Score and a "Known Bug" Check

Claude (Claude Code 2.1.351, `claude-opus-5-5`) was asked 30 times to write pytest tests for three older projects (31 sorting, 32 binary search tree, 38 regex validators), each with a known bug. All 30 suites reached 100% branch coverage and an average mutmut score of 97.9%, but 0 of 30 caught the known bug, and 4 pinned the buggy behaviour as expected. Mutation testing measures deviation from the current code; it cannot see code that is missing (a missing copy, a missing bound).

This script audits one suite: it runs the tests against the original code and against a copy with only the known bug fixed, then reports branch coverage and the mutmut score.

## Usage
Requires `pytest`, `pytest-cov` and `mutmut` 3.x on PATH.
```bash
python3 main.py <project_dir> <fixed_main.py>
```
`project_dir` holds the buggy `main.py` and `tests/`. The output is JSON, including `catches_known_bug` (passes on fixed, fails on original) and `pins_buggy_behaviour` (fails on fixed, passes on original).

## Limits
- One model, one version, `-p` mode, 5 runs per cell.
- The fixed versions were written by hand; "catches the bug" means "passes fully on the fixed version and fails on the original".
- A first fixed version of project 38 was too broad (`[ ]` instead of `\s`) and misclassified a suite; it was corrected and re-measured.

## Project Structure
```text
60_test_suite_audit/
├── main.py
├── README.md
└── README_TR.md
```
