"""Static SQL checks. Never connects to a database or executes SQL."""

import argparse
import re
from pathlib import Path

# (pattern, message). Statement-level rules run per statement, see lint().
SELECT_STAR = re.compile(r"\bSELECT\s+(?:DISTINCT\s+)?\*", re.I)
DESTRUCTIVE = [
    (re.compile(r"\bDELETE\s+FROM\b", re.I), "DELETE"),
    (re.compile(r"\bUPDATE\b[^;]*?\bSET\b", re.I | re.S), "UPDATE"),
]
DROP = re.compile(r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b", re.I)
TRUNCATE = re.compile(r"\bTRUNCATE\b", re.I)
WHERE = re.compile(r"\bWHERE\b", re.I)


def strip_noise(text: str) -> str:
    """Blank out comments and string literals, keeping newlines so line numbers hold."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"/\*.*?\*/", blank, text, flags=re.S)
    text = re.sub(r"--[^\n]*", blank, text)
    return re.sub(r"'(?:[^']|'')*'", blank, text)


def lint(text: str) -> list[tuple[int, str]]:
    clean = strip_noise(text)
    found: set[tuple[int, str]] = set()
    line_of = lambda pos: clean.count("\n", 0, pos) + 1

    for m in SELECT_STAR.finditer(clean):
        found.add((line_of(m.start()), "Prefer explicit columns over SELECT *."))
    for m in DROP.finditer(clean):
        found.add((line_of(m.start()), "Destructive DDL requires explicit approval."))
    for m in TRUNCATE.finditer(clean):
        found.add((line_of(m.start()), "TRUNCATE removes every row; verify intent and permissions."))

    for pattern, verb in DESTRUCTIVE:
        for m in pattern.finditer(clean):
            end = clean.find(";", m.end())
            statement = clean[m.start(): end if end != -1 else len(clean)]
            if WHERE.search(statement):
                found.add((line_of(m.start()), f"Review {verb} scope; confirm the WHERE clause is selective."))
            else:
                found.add((line_of(m.start()), f"{verb} has no WHERE clause and will touch every row."))
    return sorted(found)


def main() -> None:
    parser = argparse.ArgumentParser(description="Static SQL checks; never executes SQL")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()

    warnings = lint(args.file.read_text(encoding="utf-8"))
    for line, message in warnings:
        print(f"line {line}: {message}")
    if warnings:
        print(f"Review required: {len(warnings)} warning(s).")
    else:
        print("No configured patterns matched. This is not proof of correctness.")


if __name__ == "__main__":
    main()
