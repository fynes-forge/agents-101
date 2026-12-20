---
name: sql-sanity-check
description: Run conservative, read-only static checks on a SQL file to catch common safety and style issues before review or execution.
---

# SQL sanity check

A pattern-based lint. It is not a SQL parser, it never connects to a database and it does not prove a query is correct or safe.

## Inputs

- Path to a `.sql` file.

## Steps

1. Read `references/checklist.md`.
2. Run `python scripts/lint_sql.py path/to/query.sql`.
3. Go through each warning against the checklist and explain which ones matter and why.
4. Say which checklist items the script cannot check (joins, null handling, dialect, authorisation).

## Output

One `line N: message` per warning, then a summary line. No warnings means no configured pattern matched, nothing more.

## Rules

- Do not execute or auto-edit the query.
- Comments and string literals are ignored by the script. Check them yourself if they matter.
