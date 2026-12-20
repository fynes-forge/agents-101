---
name: workspace-inspector
description: Summarise a workspace directory's file layout and counts when an engineer needs a quick, read-only inventory before making changes.
---

# Workspace inspector

Gives a read-only inventory of a directory: the tree, file and directory counts, and which folders were skipped. It never opens file contents.

## Inputs

- A directory path.
- Optional `--max-depth` (default 2, minimum 1).

## Steps

1. Confirm the target directory with the user if it is not obvious.
2. Run `python scripts/inspect_dir.py PATH --max-depth 2`.
3. Report the tree, the counts and the skipped folders exactly as printed.
4. If the tree was cut off at the depth limit, say so. Offer a deeper run rather than guessing.

## Output

A tree, then `Files: N | Directories: N`, then the list of skipped folders. Counts only cover what was shown.

## Rules

- Do not infer a project's purpose from its filenames.
- Do not read, modify or delete anything.
