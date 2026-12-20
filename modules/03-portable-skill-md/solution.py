from pathlib import Path

from runner.skill_loader import validate_skill_dir

HERE = Path(__file__).parent


def make_skill(directory: Path, name: str, description: str, script_body: str) -> Path:
    skill = directory / name
    (skill / "scripts").mkdir(parents=True)
    (skill / "scripts" / "run.py").write_text(script_body, encoding="utf-8")
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {description}\n---\n\n"
        f"# {name}\n\nRun `python scripts/run.py` and report its output unchanged.\n",
        encoding="utf-8",
    )
    return skill


def validate(directory: Path) -> list[str]:
    return validate_skill_dir(directory)
