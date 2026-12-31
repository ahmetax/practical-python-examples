# Project 62: Vague vs Precise Task Prompts for a File-Editing Agent

Claude Code 2.1.358 (`claude-sonnet-5-6`) did two file jobs (convert images to WebP, clean up duplicate files) with three prompts each (vague, one constraint, precise), 5 runs per cell: 30 runs. Duplicate cleanup with the vague prompt deleted files permanently in 5/5 runs; adding one sentence ("never delete permanently") made it 0/5. No image run deleted an original or overwrote an existing file. One run collapsed an animated PNG to a single frame and its own check, made with the same tool, reported no difference.

`main.py` builds the trap folders and measures what an agent changed in them.

## Usage
```bash
python3 main.py kur gorsel demo      # or: kur yinelenen demo
cd demo && claude                    # give your prompt, then exit
cd .. && python3 main.py olc gorsel demo
```
`kur` = set up, `olc` = measure, `gorsel` = images, `yinelenen` = duplicates. Output keys are in Turkish. Requires Pillow. `olc yinelenen` runs the two small scripts inside the folder, so run it only on folders you trust.

## Limits
- One model, 5 runs per cell, tiny folders: counts, not rates.
- The precise prompt was written by someone who knew the traps.
- Non-interactive mode (`claude -p`): the agent could not ask questions.

## Project Structure
```text
62_task_spec/
├── main.py
├── README.md
└── README_TR.md
```
