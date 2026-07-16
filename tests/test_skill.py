from pathlib import Path
import re

from tests.helpers import load_skill


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"


def test_frontmatter_is_cross_platform() -> None:
    metadata, body = load_skill(SKILL)
    assert set(metadata) == {"name", "description"}
    assert metadata["name"] == "paper-refine"
    assert 1 <= len(metadata["description"]) <= 1024
    assert len(body.splitlines()) <= 260


def test_description_has_positive_and_negative_scope() -> None:
    metadata, _ = load_skill(SKILL)
    description = " ".join(metadata["description"].split()).lower()
    for phrase in ("polish", "revise", "translate", "existing"):
        assert phrase in description
    for phrase in ("not for", "from-scratch", "literature search"):
        assert phrase in description


def test_skill_exposes_the_integrity_and_output_contracts() -> None:
    text = SKILL.read_text(encoding="utf-8")
    for phrase in (
        "Protect",
        "Diagnose",
        "Calibrate",
        "Rewrite",
        "Naturalize",
        "Verify",
        "Refined text",
        "Why it is better",
        "Author checks",
        "Do not fabricate",
    ):
        assert phrase in text


def test_references_are_one_level_and_exist() -> None:
    _, body = load_skill(SKILL)
    links = re.findall(r"\]\((references/[^)]+)\)", body)
    assert len(links) == 6
    assert all(link.count("/") == 1 for link in links)
    assert all((ROOT / link).is_file() for link in links)
