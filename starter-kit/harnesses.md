# Using the skills in your own harness

The runner in this repo exists so you can see every moving part. In day-to-day work the loop usually lives in the harness, whether that's GitHub Copilot, Claude Code, Cursor, Codex or OpenCode, and what you carry between them is the skill and the prompt. Everything in `skills/` is a plain Agent Skills folder with no dependency on this repo, and a test enforces that.

## Which skills to take

| Skill | What it gives a harness |
|---|---|
| `loop-engineering` | The loop contract, a state file, a pass counter with stuck detection, and a verification gate. The harness supplies the loop; this supplies the discipline. |
| `workspace-inspector` | Read-only directory inventory. |
| `sql-sanity-check` | Conservative static SQL checks. |

## Where each harness looks

Checked against each vendor's documentation in December 2026. Skill support is moving quickly, so confirm against the docs for the version you run.

| Harness | Project skills | Personal skills |
|---|---|---|
| GitHub Copilot | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.copilot/skills/`, `~/.claude/skills/`, `~/.agents/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Cursor | `.cursor/skills/`, also reads `.claude/skills/` and `.codex/skills/` | `~/.cursor/skills/`, also `~/.claude/skills/` and `~/.codex/skills/` |
| OpenCode | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.config/opencode/skills/` |

Sources: Copilot and Codex paths come from the VS Code and GitHub Copilot docs, Cursor's from its skills docs. The Claude Code row matches what those pages list. OpenCode's come from community documentation, so check its own docs. I haven't verified the Copilot desktop app separately. It should read the same directories as Copilot in VS Code, but confirm with `/skills` or its skills panel.

`.claude/skills/` is the widest overlap: Claude Code, Copilot, Cursor and OpenCode all read it. Codex reads `.agents/skills/`. If you use both groups, keep one copy and symlink the other.

## Install

Validate first, then copy. The runner's validator checks frontmatter, naming and referenced files:

```bash
uv run python -c "
import sys; sys.path.insert(0, 'starter-kit')
from pathlib import Path
from runner.skill_loader import validate_skill_dir
print(validate_skill_dir(Path('starter-kit/skills/loop-engineering')) or 'valid')"

cp -r starter-kit/skills/loop-engineering /path/to/your-repo/.github/skills/
```

Swap `.github/skills/` for whichever location your harness reads. For GitHub Copilot CLI, `copilot skill add <DIRECTORY>` is also documented. Once copied, ask the agent to list its skills to confirm it found the new one.

## Check the copy works

1. Ask for something the description should trigger: "fix the failing tests and keep going until they pass".
2. Watch for the agent writing `.loop/contract.md` and running `loop_state.py`. If it doesn't, your harness may not have loaded the skill, so check the skill location and the `name` matching its folder.
3. Confirm it ends with an exit tag and lists evidence for each check.

Scripts need `python` on the path. The agent runs them from the skill's directory, and your harness may ask you to approve the command.

## If your harness has no skills

Paste `skills/loop-engineering/references/loop-contract.md` into your project's `AGENTS.md`, or the instructions file your tool reads (Copilot reads `.github/copilot-instructions.md`). You lose the state script and the on-demand loading, but the contract and the exit rule still apply.

## What stays here

The prompts in `prompts/` use `{{placeholders}}` filled in by `runner.loop.render_prompt`. They're for the runner. Harness users should take the skill, which is the same contract written for an agent to fill in itself.

## Limits

- Whether a harness *triggers* the skill depends on its description and the model behind it. Module 06 shows how to measure that.
- `loop_state.py` records what the agent tells it. It can't stop an agent that ignores the skill or logs a pass it didn't earn, so keep your acceptance checks runnable and look at the evidence.
- Skills can run scripts. Read `scripts/` before you copy a skill from anyone, including this repo.
