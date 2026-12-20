from pathlib import Path

from runner.skill_loader import discover_skills, load_skill, validate_skill_dir

SKILLS = Path(__file__).resolve().parents[1] / "skills"
GOOD = "---\nname: {name}\ndescription: A clear description that is long enough.\n---\n{body}"


def make(tmp_path, name="test-skill", body="", text=None):
    folder = tmp_path / name
    folder.mkdir(exist_ok=True)
    (folder / "SKILL.md").write_text(text or GOOD.format(name=name, body=body))
    return folder


def test_discovery_returns_metadata_only():
    catalogue = discover_skills(SKILLS)
    assert {s["name"] for s in catalogue} == {"workspace-inspector", "sql-sanity-check", "loop-engineering"}
    assert all(set(s) == {"name", "description", "path"} for s in catalogue)


def test_discovery_skips_broken_skills_instead_of_failing(tmp_path):
    make(tmp_path, "good-skill")
    make(tmp_path, "bad-skill", text="no frontmatter here")
    assert [s["name"] for s in discover_skills(tmp_path)] == ["good-skill"]


def test_selected_skill_loads_body_and_references():
    skill = load_skill(SKILLS / "sql-sanity-check")
    assert "pattern-based lint" in skill["instructions"]
    assert "references/checklist.md" in skill["references"]


def test_bundled_skills_are_valid():
    assert all(validate_skill_dir(p) == [] for p in SKILLS.iterdir())


def test_missing_skill_md(tmp_path):
    assert validate_skill_dir(tmp_path) == ["SKILL.md is missing"]


def test_missing_script_reported_without_trailing_punctuation(tmp_path):
    errors = validate_skill_dir(make(tmp_path, body="Run `python scripts/nope.py`. Then see scripts/also.py.\n"))
    assert "referenced file does not exist: scripts/nope.py" in errors
    assert "referenced file does not exist: scripts/also.py" in errors


def test_path_escape_rejected(tmp_path):
    errors = validate_skill_dir(make(tmp_path, body="scripts/../../secrets.txt\n"))
    assert any("escapes" in e for e in errors)


def test_bad_names(tmp_path):
    for bad in ("Bad_Name", "-lead", "trail-", "dou--ble"):
        folder = tmp_path / bad
        folder.mkdir()
        (folder / "SKILL.md").write_text(GOOD.format(name=bad, body=""))
        assert validate_skill_dir(folder), bad


def test_name_must_match_directory(tmp_path):
    folder = make(tmp_path, "real-name")
    (folder / "SKILL.md").write_text(GOOD.format(name="other-name", body=""))
    assert any("directory name" in e for e in validate_skill_dir(folder))


def test_crlf_frontmatter(tmp_path):
    folder = tmp_path / "crlf-skill"
    folder.mkdir()
    (folder / "SKILL.md").write_bytes(GOOD.format(name="crlf-skill", body="x").replace("\n", "\r\n").encode())
    assert validate_skill_dir(folder) == []


def test_references_outside_bundle_are_not_read(tmp_path):
    folder = make(tmp_path)
    outside = tmp_path / "secret.txt"
    outside.write_text("secret")
    (folder / "references").mkdir()
    (folder / "references" / "link.md").symlink_to(outside)
    assert load_skill(folder)["references"] == {}
