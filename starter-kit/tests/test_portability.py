"""Every bundled skill must work in a harness that has never heard of this repo.

If a skill passes these checks it can be copied into .github/skills, .claude/skills,
.agents/skills or .cursor/skills as is.
"""

import ast
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
BUNDLES = sorted(p for p in SKILLS.iterdir() if p.is_dir())
LOOP_STATE = SKILLS / "loop-engineering" / "scripts" / "loop_state.py"


def md_files(bundle):
    return [bundle / "SKILL.md", *sorted((bundle / "references").glob("*.md"))]


@pytest.mark.parametrize("bundle", BUNDLES, ids=lambda p: p.name)
def test_skill_md_is_short_enough(bundle):
    assert len((bundle / "SKILL.md").read_text().splitlines()) < 500


@pytest.mark.parametrize("bundle", BUNDLES, ids=lambda p: p.name)
def test_instructions_do_not_depend_on_this_repo(bundle):
    forbidden = ["runner", "starter-kit", "agents-101", "{{", "/home/", "C:\\"]
    for md in md_files(bundle):
        text = md.read_text()
        assert not [f for f in forbidden if f in text], md


@pytest.mark.parametrize("bundle", BUNDLES, ids=lambda p: p.name)
def test_scripts_use_only_the_standard_library(bundle):
    for script in (bundle / "scripts").glob("*.py"):
        for node in ast.walk(ast.parse(script.read_text())):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module or ""] if isinstance(node, ast.ImportFrom) and node.level == 0 else []
            for name in names:
                assert name.split(".")[0] in sys.stdlib_module_names, f"{script.name} imports {name}"


def run_state(tmp_path, *args):
    return subprocess.run([sys.executable, str(LOOP_STATE), "--dir", str(tmp_path), *args],
                          capture_output=True, text=True)


def test_loop_state_continues_then_stops_at_the_cap(tmp_path):
    run_state(tmp_path, "init", "--max-passes", "2")
    assert run_state(tmp_path, "log", "--step", "a", "--result", "fail", "--evidence", "A").returncode == 0
    last = run_state(tmp_path, "log", "--step", "b", "--result", "fail", "--evidence", "B")
    assert last.returncode == 2 and "stop-max-passes" in last.stdout


def test_loop_state_detects_the_same_failure_twice(tmp_path):
    run_state(tmp_path, "init", "--max-passes", "9")
    run_state(tmp_path, "log", "--step", "a", "--result", "fail", "--evidence", "E1 boom")
    second = run_state(tmp_path, "log", "--step", "b", "--result", "fail", "--evidence", "e1  BOOM")
    assert second.returncode == 2 and "stop-stuck" in second.stdout


def test_loop_state_refuses_to_log_after_a_stop(tmp_path):
    run_state(tmp_path, "init", "--max-passes", "1")
    run_state(tmp_path, "log", "--step", "a", "--result", "fail", "--evidence", "x")
    assert run_state(tmp_path, "log", "--step", "b", "--result", "fail", "--evidence", "y").returncode != 0


def test_a_pass_means_ready_to_verify_not_complete(tmp_path):
    run_state(tmp_path, "init")
    out = run_state(tmp_path, "log", "--step", "a", "--result", "pass", "--evidence", "ok")
    assert out.returncode == 0 and "ready-to-verify" in out.stdout


def test_status_without_init_fails(tmp_path):
    assert run_state(tmp_path, "status").returncode != 0
