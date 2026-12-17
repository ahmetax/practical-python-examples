# Project 61: Compare Models on the Same Coding Tasks — Score, Cost, Spread

Opus, Sonnet and Haiku (Claude Code 2.1.351) each wrote three older tasks (regex validators, merge sort, binary search tree) 5 times: 45 answers checked by 27 tests. Passed tests: Haiku 97/135, Sonnet 94/135, Opus 97/135. Cost of 15 answers: $0.010, $0.117, $0.372 (Opus is 35.8x Haiku). Four tests failed in all 45 answers, and the spread inside one model (regex: 5 to 10 passed) was larger than the gap between models.

`main.py` takes a directory of `claude -p --output-format json` results named `<task>_<model>_<n>.json` and a checker script, extracts the Python block from each answer, runs the checker and prints a per-model table (passed tests, cost, tokens, time) and the per-task spread.

## Usage
```bash
python3 main.py <outputs_dir> sina.py
```

## Limits
- Small single-file tasks, 5 runs per cell: counts, not rates.
- The tests are our own earlier findings; multi-step agent work was not tested.
- Cost is Claude Code's reported `total_cost_usd` on 7 January 2027 prices.

## Project Structure
```text
61_model_comparison/
├── main.py
├── sina.py
├── README.md
└── README_TR.md
```
