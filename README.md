<p align="center">
  <img src="assets/fynes-forge-wordmark.svg" alt="Fynes Forge" width="560" />
</p>

# Agents 101 — Practice Repo

> **Fynes Forge** · Official practice repository for the Fynes Forge Agents 101 course.

This is the companion repository for the [Agents 101 course](https://fynesforge.dev/agents_101/intro). Fork this repo to save your exercise solutions as you work through each module.

> **New here?** Head to the course site, read the intro, then come back here to set up.

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/tomfynes)

---

## How to use this repo

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

1. **Fork** this repository to your own GitHub account.
2. **Clone** your fork locally.
3. Run `uv sync`, then `uv run pytest` to confirm everything works. The tests use scripted fake clients, so no model or network is needed.
4. Work through the modules in order, starting at Module 0, reading each lesson on the course site first.
5. Save your work in the matching `modules/*/exercise.py` and check it with `TARGET=exercise uv run pytest modules/01-the-prompt-loop`.
6. Commit and push as you go. Your fork becomes your own portfolio of agent work.

Running `uv run pytest` without `TARGET` tests the reference `solution.py` files, so try each exercise before opening them.

---

## Repo Structure

```
agents-101/
├── README.md
├── CONTRIBUTING.md
├── modules/
│   ├── 00-what-is-an-agent/         exercise.py, solution.py, tests
│   ├── 01-the-prompt-loop/          exercise.py, solution.py, loop_prompt.md, tests
│   ├── 02-structured-outputs/
│   ├── 03-portable-skill-md/        includes sample-skill/
│   ├── 04-guardrails-and-budgets/
│   ├── 05-context-and-disclosure/
│   └── 06-evals-and-observability/
└── starter-kit/
    ├── prompts/                     loop and verification-gate prompts
    ├── skills/                      loop-engineering, workspace-inspector, sql-sanity-check
    ├── runner/                      the small Python runner and its adapters
    ├── tests/
    └── harnesses.md                 where each harness looks for skills
```

---

## Modules Overview

| Module | Topic | Key Concepts |
| ------ | ----- | ------------ |
| 0 | What an Agent Is | Model, tools, loop, harness; a minimal agent |
| 1 | The Prompt Loop | Loop contract, carried state, explicit exit |
| 2 | Structured Outputs | Pydantic schemas, repair loop |
| 3 | Portable Skills | `SKILL.md`, validation, scripts |
| 4 | Guardrails and Budgets | Iteration cap, token budget, circuit breaker |
| 5 | Context and Disclosure | Metadata first, load on selection, visible truncation |
| 6 | Evals and Observability | Precision, recall, iterations, token use |
| 7 | The Loop in Your Harness | The loop-engineering skill (lesson only) |

---

## Your First Skill (Ten Minutes)

Module 0 ends with a quick win, and you don't need the runner for it. Install a small read-only skill in the harness you already use and watch it trigger.

```bash
cp -r starter-kit/skills/workspace-inspector /path/to/your-repo/.github/skills/
```

Then the same goes for `loop-engineering` once you reach Module 7.

```bash
cp -r starter-kit/skills/loop-engineering /path/to/your-repo/.github/skills/
```

Use `.claude/skills/`, `.agents/skills/` or `.cursor/skills/` instead if that's what your tool reads. See [`starter-kit/harnesses.md`](starter-kit/harnesses.md) for the full table. A test in the repo fails if a bundled skill starts depending on the runner.

---

## Design Boundaries

- No LangChain, LlamaIndex, CrewAI, AutoGen or similar.
- Runtime dependencies are Pydantic, HTTPX and PyYAML. Pytest is dev-only.
- Token limits are only enforced when the provider reports usage. Missing counts are reported as unknown, never estimated.
- Skill scripts are never executed automatically. Read them, then run them deliberately.
- Model output and workspace files are untrusted input.

## Tips

- **Stuck?** Re-read the lesson, then look at the matching test. It shows exactly what is expected.
- **Test incrementally.** Implement one TODO at a time and run the tests after each.
- **Read the scripts.** Before running any skill's script, open it.

---

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.

---

<p align="center"><sub>FYNES FORGE · Crafting tools. Forging solutions.</sub></p>
