# Module 0: What an Agent Is

An agent is a model in a loop with tools. This exercise builds the smallest version: the model picks a tool, your code runs it, the result goes back to the model, and it repeats until the model gives a final answer.

The lesson is on the course site: [Agents 101](https://fynesforge.dev/agents_101/intro). Read it first, then come back here.

## Exercise

Complete the `# TODO:` markers in `exercise.py`: `instructions` and `run_agent`.

```bash
TARGET=exercise uv run pytest modules/00-what-is-an-agent   # your code
uv run pytest modules/00-what-is-an-agent                   # the reference solution
```

Try the exercise before you open `solution.py`. The tests use a scripted fake client, so no model is needed.
