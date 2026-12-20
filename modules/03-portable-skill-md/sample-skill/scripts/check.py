"""Report byte and line counts for a text file. Read-only."""

import argparse
import sys
from pathlib import Path


def inspect_file(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    return len(data), len(data.decode("utf-8").splitlines())


def main() -> int:
    parser = argparse.ArgumentParser(description="Byte and line counts for a text file")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        size, lines = inspect_file(args.file)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"bytes={size} lines={lines}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
