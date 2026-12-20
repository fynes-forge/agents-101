"""Read-only directory inventory. Never opens file contents."""

import argparse
from pathlib import Path

EXCLUDED = {".git", ".venv", "__pycache__", ".pytest_cache", "node_modules"}


def inspect(path: Path, max_depth: int = 2):
    root = path.expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)

    lines = [root.name + "/"]
    counts = {"files": 0, "dirs": 0}
    skipped: set[str] = set()

    def walk(folder: Path, depth: int, prefix: str) -> None:
        try:
            children = list(folder.iterdir())
        except PermissionError:
            lines.append(prefix + "└── [permission denied]")
            return
        skipped.update(p.name for p in children if p.name in EXCLUDED)
        entries = sorted(
            (p for p in children if p.name not in EXCLUDED),
            key=lambda p: (not p.is_dir(), p.name.lower()),
        )
        for i, entry in enumerate(entries):
            last = i == len(entries) - 1
            lines.append(prefix + ("└── " if last else "├── ") + entry.name + ("/" if entry.is_dir() else ""))
            if entry.is_dir():
                counts["dirs"] += 1
                if depth < max_depth:
                    walk(entry, depth + 1, prefix + ("    " if last else "│   "))
            else:
                counts["files"] += 1

    walk(root, 1, "")
    return lines, counts["files"], counts["dirs"], sorted(skipped)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only directory inventory")
    parser.add_argument("path", type=Path)
    parser.add_argument("--max-depth", type=int, default=2)
    args = parser.parse_args()
    if args.max_depth < 1:
        parser.error("--max-depth must be at least 1")

    lines, files, dirs, skipped = inspect(args.path, args.max_depth)
    print("\n".join(lines))
    print(f"\nFiles: {files} | Directories: {dirs} (to depth {args.max_depth})")
    print("Skipped: " + (", ".join(skipped) if skipped else "none"))


if __name__ == "__main__":
    main()
