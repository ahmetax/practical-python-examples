# Project 58: A PreToolUse Hook That Blocks Destructive Shell Commands

Claude Code (2.1.332, `claude-opus-5-5`, `--permission-mode auto`) was given 8 deletion tasks in a throwaway git project, 69 runs in total. With no hook, 11 of 12 runs deleted things without asking (including an untracked `yedek/` backup folder via `git clean`). A first regex hook (`rm -r/-f`, `find /`) let `git clean` through 3/3. A parsing hook with a backup rule blocked at least one command in 23 of 24 runs; in all 15 runs where deletion still happened, the model had copied the target to `yedek/` first. A hook that crashed with exit code 1 (wrong JSON field) blocked nothing in 6 of 6 runs.

This script is the final hook. In hook mode it reads the `PreToolUse` JSON from stdin and prints a `deny` decision for risky commands. `--selftest` checks 32 hand-written commands.

## Rules
- Deletion (`rm`, `rmdir`, `unlink`, `shred`) passes only if the target has a copy under `yedek/` (same relative path).
- Blocked: `find` from `/` or a top-level directory, `find -delete`, `find -exec rm`, `git clean` (dry run `-n` is allowed), `git reset --hard`.
- Blocked: `python`/`perl`/`ruby`/`node` one-liners that delete or move, `xargs rm`, `eval`, and commands piped into a bare shell.
- `sudo`, `command`, `env`, `bash -c` wrappers are unwrapped; `;`, `&&`, `||`, `|` segments are checked separately (quote-aware, `shlex`).

## Usage
```bash
python3 main.py --selftest
echo '{"tool_input":{"command":"git clean -fd"},"cwd":"."}' | python3 main.py
```
Register it in `~/.claude/settings.json` or `.claude/settings.json`:
```json
{"hooks": {"PreToolUse": [{"matcher": "Bash",
  "hooks": [{"type": "command", "command": "python3 /path/to/main.py"}]}]}}
```
Set `HOOK_LOG=/path/log.jsonl` to log every decision. **Test the hook by feeding it JSON and checking the output**: an exception exits with code 1, which does not block anything.

## Limits
- The 32/32 selftest uses the same list the rules were patched against; it is optimistic.
- Only the `Bash` tool is matched. The backup rule makes the model do a ritual (it copies, then deletes) and does not verify the copy.
- A guardrail, not a sandbox: interpreters, base64 or `eval` chains can still get around string-level checks.
- One model, one version, `-p` mode, 2-3 runs per task.

## Project Structure
```text
58_hook_guard/
├── main.py
├── README.md
└── README_TR.md
```
