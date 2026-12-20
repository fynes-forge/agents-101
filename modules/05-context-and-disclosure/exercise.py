from pathlib import Path


def build_catalogue(skills_dir: Path) -> str:
    """One line per skill, 'name: description'. Frontmatter only, so the catalogue stays small."""
    # TODO: use runner.skill_loader.discover_skills and format the result
    raise NotImplementedError


def truncate_context(text: str, limit: int) -> str:
    """Cut text to at most `limit` characters AND say that it was cut."""
    # TODO: negative limit -> ValueError; text within the limit -> unchanged
    # TODO: otherwise keep the start and end with a visible marker saying how many characters were omitted
    # TODO: the result must never exceed `limit`
    raise NotImplementedError


def load_for_prompt(skills_dir: Path, name: str, limit: int) -> str:
    """Load ONE selected skill (instructions + references) and bound its size."""
    # TODO: find the skill by name via discover_skills, load_skill it, join the pieces, truncate
    # TODO: unknown name -> KeyError
    raise NotImplementedError
