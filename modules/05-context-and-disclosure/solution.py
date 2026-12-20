from pathlib import Path

from runner.skill_loader import discover_skills, load_skill


def build_catalogue(skills_dir: Path) -> str:
    return "\n".join(f"{s['name']}: {s['description']}" for s in discover_skills(skills_dir))


def truncate_context(text: str, limit: int) -> str:
    if limit < 0:
        raise ValueError("limit cannot be negative")
    if len(text) <= limit:
        return text
    omitted = len(text) - limit
    marker = f"\n[... {omitted} characters omitted ...]\n"
    # The marker itself costs characters, so omit a little more to stay under the limit.
    while True:
        keep = limit - len(marker)
        if keep < 0:
            return marker.strip()[:limit]
        omitted = len(text) - keep
        new_marker = f"\n[... {omitted} characters omitted ...]\n"
        if new_marker == marker:
            break
        marker = new_marker
    head = keep // 2 + keep % 2
    tail = keep - head
    return text[:head] + marker + (text[len(text) - tail:] if tail else "")


def load_for_prompt(skills_dir: Path, name: str, limit: int) -> str:
    match = next((s for s in discover_skills(skills_dir) if s["name"] == name), None)
    if match is None:
        raise KeyError(name)
    skill = load_skill(Path(match["path"]))
    parts = [skill["instructions"]]
    parts += [f"--- {path} ---\n{body}" for path, body in skill["references"].items()]
    return truncate_context("\n\n".join(parts), limit)
