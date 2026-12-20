# Starter kit

The small reference implementation behind the lessons: a chat-client protocol, a skill loader, a bounded loop and two HTTP adapters. It's framework-free on purpose, so you can see what a harness does for you.

**The skills don't need any of it.** They're ordinary Agent Skills folders you can drop into GitHub Copilot, Claude Code, Cursor, Codex or OpenCode. See [harnesses.md](harnesses.md).

## How a run is assembled

1. **Discover.** Read only each skill's frontmatter, so the catalogue stays small.
2. **Select.** Choose a skill from its name and description.
3. **Load.** Read the full `SKILL.md` and its references, but only for the selected skill.
4. **Prompt.** Render goal, skills, state and verification rules into `prompts/base_loop.md`.
5. **Run and verify.** `run_loop` takes a bounded number of steps. Your `verify` callable, not the model's wording, decides whether `COMPLETE` is true. `prompts/verify_and_exit.md` is a second-pass gate you can send before accepting a completion.

## What the loop enforces

| Bound | Parameter | Stop status |
|---|---|---|
| Iterations | `max_iterations` | `max_iterations` |
| Total tokens (when reported) | `token_budget` | `token_budget_exceeded` |
| Repeated output | `stuck_threshold` | `stuck` |
| Unverified completion claim | `verify` | `verification_failed`, then retry |

`max_tokens` is a per-call cap passed to the model, separate from the budget across the whole run. The exit tag is read from the *last* `<exit_status>` in a reply, so a model quoting the instructions back doesn't end the run.

## Included skills

- `loop-engineering`: the loop contract as a skill. A written contract, a `.loop/` state file, a pass counter that detects repeated failures, and a verification gate. For harnesses that already own the loop.
- `workspace-inspector`: read-only directory inventory, including what it skipped.
- `sql-sanity-check`: conservative static SQL checks. It ignores comments and string literals, flags `DELETE`/`UPDATE` without `WHERE`, and never executes anything.

Read a skill's script before running it. The loader never does. `tests/test_portability.py` checks that every skill is free of repo-specific references and that its scripts use only the standard library.

## Limits

- Conversation history is the only state carried between steps. For longer runs, summarise into `state_summary`.
- Stuck detection compares whitespace-normalised output. It won't catch a model looping with varied wording.
- `lint_sql.py` is pattern matching, not a parser.
- The adapters are tested against mocked HTTP. Try them against the endpoint and model you actually use.

## Verify

```bash
uv run pytest starter-kit/tests
```
