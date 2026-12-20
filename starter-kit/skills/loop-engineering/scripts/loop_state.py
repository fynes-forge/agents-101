"""Pass counter and stuck detector for harnesses that own the loop. Standard library only.

    python loop_state.py init --max-passes 5
    python loop_state.py log --step "..." --result pass|fail --evidence "..."
    python loop_state.py status

State lives in .loop/state.json (override with --dir). `status` exits 0 to continue
and 2 to stop, so a harness or a human can act on it.
"""

import argparse
import json
import sys
from pathlib import Path


def _path(directory: str) -> Path:
    return Path(directory) / "state.json"


def _load(directory: str) -> dict:
    try:
        return json.loads(_path(directory).read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit("No loop state found. Run `init` first.")


def _norm(text: str) -> str:
    return " ".join(text.split()).lower()


def verdict(state: dict) -> str:
    passes = state["passes"]
    if passes and passes[-1]["result"] == "pass":
        return "ready-to-verify"
    n = state["stuck_after"]
    recent = passes[-n:]
    if len(recent) == n and all(p["result"] == "fail" for p in recent) \
            and len({_norm(p["evidence"]) for p in recent}) == 1:
        return "stop-stuck"
    if len(passes) >= state["max_passes"]:
        return "stop-max-passes"
    return "continue"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dir", default=".loop")
    sub = parser.add_subparsers(dest="cmd", required=True)
    init = sub.add_parser("init")
    init.add_argument("--max-passes", type=int, default=5)
    init.add_argument("--stuck-after", type=int, default=2)
    log = sub.add_parser("log")
    log.add_argument("--step", required=True)
    log.add_argument("--result", choices=["pass", "fail"], required=True)
    log.add_argument("--evidence", required=True)
    sub.add_parser("status")
    args = parser.parse_args()

    if args.cmd == "init":
        if min(args.max_passes, args.stuck_after) < 1:
            parser.error("limits must be at least 1")
        Path(args.dir).mkdir(parents=True, exist_ok=True)
        state = {"max_passes": args.max_passes, "stuck_after": args.stuck_after, "passes": []}
        _path(args.dir).write_text(json.dumps(state, indent=2), encoding="utf-8")
        print(f"initialised: max_passes={args.max_passes} stuck_after={args.stuck_after}")
        return 0

    state = _load(args.dir)
    if args.cmd == "log":
        if verdict(state).startswith("stop"):
            sys.exit(f"Refusing to log: verdict is {verdict(state)}. Stop and report.")
        state["passes"].append({"step": args.step, "result": args.result, "evidence": args.evidence})
        _path(args.dir).write_text(json.dumps(state, indent=2), encoding="utf-8")

    v = verdict(state)
    last = state["passes"][-1]["result"] if state["passes"] else "none"
    print(f"passes={len(state['passes'])}/{state['max_passes']} last={last} verdict={v}")
    return 2 if v.startswith("stop") else 0


if __name__ == "__main__":
    sys.exit(main())
