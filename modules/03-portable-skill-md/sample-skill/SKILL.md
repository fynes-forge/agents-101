---
name: sample-skill
description: Report the byte and line counts of a supplied text file. Use it when asked how big a text file is, as a minimal example of a portable skill.
---

# Sample skill

A deliberately small skill: one instruction file, one deterministic script.

## Inputs

- Path to a UTF-8 text file.

## Steps

1. Confirm a file path was supplied. If not, ask for one.
2. Run `python scripts/check.py path/to/file.txt`.
3. Report the printed `bytes=` and `lines=` values as they are.

## Output

A single line: `bytes=<n> lines=<n>`. Non-UTF-8 files exit with an error message instead.

## Rules

- Do not modify the input file.
