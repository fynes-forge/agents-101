# Module 1: The Prompt Loop

Fill the loop contract, carry state forward and let a checker, not the model, decide when the work is done.

The lesson is on the course site: [Agents 101](https://fynesforge.dev/agents_101/intro). Read it first, then come back here.

## Exercise

Complete the `# TODO:` markers in `exercise.py: build_prompt, next_state and run`.

```bash
TARGET=exercise uv run pytest modules/01-the-prompt-loop   # your code
uv run pytest modules/01-the-prompt-loop                   # the reference solution
```

Try the exercise before you open `solution.py`. The tests use a scripted fake client, so no model is needed.
