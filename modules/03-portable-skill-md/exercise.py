from pathlib import Path

HERE = Path(__file__).parent


def make_skill(directory: Path, name: str, description: str, script_body: str) -> Path:
    """Write a skill bundle: SKILL.md plus scripts/run.py. Return the skill directory."""
    # TODO: create directory/name/scripts/run.py containing script_body
    # TODO: write SKILL.md with name + description frontmatter, and a body that
    #       tells the agent to run `python scripts/run.py`
    raise NotImplementedError


def validate(directory: Path) -> list[str]:
    """Return a list of problems; an empty list means the skill is valid."""
    # TODO: reuse runner.skill_loader.validate_skill_dir rather than re-implementing it
    raise NotImplementedError
