from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[2] / "starter-kit" / "skills"


def test_catalogue_is_small_and_names_every_skill(target):
    catalogue = target.build_catalogue(SKILLS)
    assert "sql-sanity-check:" in catalogue and "workspace-inspector:" in catalogue
    assert "checklist" not in catalogue  # references stay on disk until selected


def test_short_text_untouched(target):
    assert target.truncate_context("abc", 5) == "abc"


@pytest.mark.parametrize("limit", [0, 5, 20, 40, 80])
def test_truncation_never_exceeds_limit_and_is_visible(target, limit):
    cut = target.truncate_context("x" * 500, limit)
    assert len(cut) <= limit
    if limit >= 40:
        assert "omitted" in cut


def test_ends_of_the_text_survive(target):
    cut = target.truncate_context("START" + "-" * 500 + "END", 120)
    assert cut.startswith("START") and cut.endswith("END")


def test_negative_limit_rejected(target):
    with pytest.raises(ValueError):
        target.truncate_context("x", -1)


def test_only_the_selected_skill_is_loaded(target):
    text = target.load_for_prompt(SKILLS, "sql-sanity-check", 5000)
    assert "SQL review checklist" in text and "Workspace inspector" not in text


def test_unknown_skill(target):
    with pytest.raises(KeyError):
        target.load_for_prompt(SKILLS, "nope", 100)
