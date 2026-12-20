import subprocess
import sys
from pathlib import Path

SAMPLE = Path(__file__).parent / "sample-skill"
DESCRIPTION = "Print a greeting so the skill bundle can be validated end to end."


def test_sample_skill_is_valid(target):
    assert target.validate(SAMPLE) == []


def test_missing_skill_md(target, tmp_path):
    assert target.validate(tmp_path) == ["SKILL.md is missing"]


def test_generated_skill_validates_and_runs(target, tmp_path):
    skill = target.make_skill(tmp_path, "greeter", DESCRIPTION, 'print("hello")\n')
    assert target.validate(skill) == []
    out = subprocess.run([sys.executable, "scripts/run.py"], cwd=skill, capture_output=True, text=True)
    assert out.stdout.strip() == "hello"


def test_deleting_the_script_breaks_validation(target, tmp_path):
    skill = target.make_skill(tmp_path, "greeter", DESCRIPTION, 'print("hello")\n')
    (skill / "scripts" / "run.py").unlink()
    assert any("does not exist" in e for e in target.validate(skill))


def test_sample_script_counts_bytes_and_lines(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("one\ntwo\n")
    out = subprocess.run([sys.executable, str(SAMPLE / "scripts" / "check.py"), str(f)], capture_output=True, text=True)
    assert out.stdout.strip() == "bytes=8 lines=2"


def test_sample_script_rejects_binary(tmp_path):
    f = tmp_path / "b.bin"
    f.write_bytes(b"\xff\xfe")
    out = subprocess.run([sys.executable, str(SAMPLE / "scripts" / "check.py"), str(f)], capture_output=True, text=True)
    assert out.returncode == 1
