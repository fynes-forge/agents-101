# Contributing

Thanks for helping improve Agents 101. Issues and pull requests are welcome.

## Before you open a PR

- Keep changes small enough to review.
- Add or update a deterministic test for any behaviour change. Tests must run offline with a fake client.
- Run `uv run pytest` and make sure it passes.
- If you change a skill under `starter-kit/skills/`, keep it portable: no references to this repo, no third-party imports in its scripts. `starter-kit/tests/test_portability.py` checks this.
- If you change behaviour a lesson describes, say so in the PR so the course page can be updated.

## Reporting a problem

Open an issue with what you ran, what you expected and what happened. For a lesson problem, include the page name.
