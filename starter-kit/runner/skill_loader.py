"""Progressive disclosure for SKILL.md bundles.

discover_skills  frontmatter only: name + description (cheap, always loaded)
load_skill       full body + references/ (only once a skill is selected)
validate_skill_dir  checks a bundle before you hand it to any harness
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

NAME = re.compile(r"^[a-z0-9-]+$")
SCRIPT_REF = re.compile(r"\b((?:scripts|references)/[A-Za-z0-9_./-]+)")


class SkillValidationError(ValueError):
    pass


def _read_frontmatter(path: Path) -> tuple[dict[str, Any], int]:
    """Stream lines until the closing '---'. The body is never read here."""
    lines: list[str] = []
    try:
        with path.open(encoding="utf-8", newline=None) as handle:
            if handle.readline().strip() != "---":
                raise SkillValidationError(f"{path}: missing YAML frontmatter")
            for line in handle:
                if line.strip() == "---":
                    break
                lines.append(line)
            else:
                raise SkillValidationError(f"{path}: frontmatter is never closed")
    except UnicodeDecodeError as exc:
        raise SkillValidationError(f"{path}: not valid UTF-8") from exc
    try:
        data = yaml.safe_load("".join(lines))
    except yaml.YAMLError as exc:
        raise SkillValidationError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise SkillValidationError(f"{path}: frontmatter must be a mapping")
    return data, len(lines) + 2


def _metadata_errors(meta: dict[str, Any], directory: Path) -> list[str]:
    errors = []
    name, desc = meta.get("name"), meta.get("description")
    if not isinstance(name, str) or not NAME.fullmatch(name):
        errors.append("name must match ^[a-z0-9-]+$")
    elif len(name) > 64 or name.startswith("-") or name.endswith("-") or "--" in name:
        errors.append("name must be 64 chars or fewer, with no leading, trailing or doubled hyphens")
    elif name != directory.name:
        errors.append("frontmatter name must match the skill directory name")
    if not isinstance(desc, str) or not 20 <= len(desc.strip()) <= 1024:
        errors.append("description must be 20-1024 characters saying what the skill does and when to use it")
    return errors


def discover_skills(skills_root: Path) -> list[dict[str, str]]:
    """Return name/description/path for each valid skill. Invalid ones are skipped, not fatal."""
    catalogue = []
    for path in sorted(skills_root.glob("*/SKILL.md")) if skills_root.exists() else []:
        try:
            meta, _ = _read_frontmatter(path)
        except SkillValidationError:
            continue
        if not _metadata_errors(meta, path.parent):
            catalogue.append({
                "name": meta["name"],
                "description": meta["description"].strip(),
                "path": str(path.parent),
            })
    return catalogue


def load_skill(skill_dir: Path) -> dict[str, Any]:
    """Load the full instructions and references. Raises if the metadata is invalid."""
    path = skill_dir / "SKILL.md"
    meta, body_start = _read_frontmatter(path)
    errors = _metadata_errors(meta, skill_dir)
    if errors:
        raise SkillValidationError(f"{path}: " + "; ".join(errors))
    body = "".join(path.read_text(encoding="utf-8").splitlines(keepends=True)[body_start:])

    references: dict[str, str] = {}
    root = skill_dir.resolve()
    ref_dir = skill_dir / "references"
    for ref in sorted(ref_dir.rglob("*")) if ref_dir.exists() else []:
        # resolve() so a symlink pointing outside the bundle can't be read
        if ref.is_file() and ref.resolve().is_relative_to(root):
            references[str(ref.relative_to(skill_dir))] = ref.read_text(encoding="utf-8")
    return {
        "name": meta["name"],
        "description": meta["description"].strip(),
        "instructions": body.strip(),
        "references": references,
        "directory": skill_dir,
    }


def validate_skill_dir(skill_dir: Path) -> list[str]:
    """Return a list of problems. An empty list means the bundle is valid."""
    path = skill_dir / "SKILL.md"
    if not path.is_file():
        return ["SKILL.md is missing"]
    try:
        meta, body_start = _read_frontmatter(path)
    except SkillValidationError as exc:
        return [str(exc)]
    errors = _metadata_errors(meta, skill_dir)

    body = "".join(path.read_text(encoding="utf-8").splitlines(keepends=True)[body_start:])
    root = skill_dir.resolve()
    for target in sorted(set(SCRIPT_REF.findall(body))):
        target = target.rstrip(".")  # sentence punctuation, not part of the path
        resolved = (skill_dir / target).resolve()
        if not resolved.is_relative_to(root):
            errors.append(f"path escapes skill directory: {target}")
        elif not resolved.is_file():
            errors.append(f"referenced file does not exist: {target}")
    return errors
