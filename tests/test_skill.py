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
    for phrase in ("润色论文", "学术润色", "中文转学术英文", "过度主张"):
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


def test_file_output_never_overwrites_an_existing_revision() -> None:
    skill = SKILL.read_text(encoding="utf-8")
    latex = (ROOT / "references" / "latex-preservation.md").read_text(
        encoding="utf-8"
    )
    for text in (skill, latex):
        assert "Never overwrite" in text
        assert "already exists" in text
        assert "_refined_2" in text


def test_minimal_safe_revision_does_not_invent_plausible_limitations() -> None:
    text = " ".join(SKILL.read_text(encoding="utf-8").split())
    for phrase in (
        "confounders",
        "bias types",
        "study structure",
        "future study designs",
    ):
        assert phrase in text
    for priming_example in (
        "`confounding`",
        "`reverse causation`",
        "`selection bias`",
        "`prospective studies`",
        "`interventional studies`",
    ):
        assert priming_example not in text
    for phrase in (
        "all output sections",
        "specific new experiments",
        "exact English heading labels",
        "does not imply `one cohort`",
        "must start with `### Refined text`",
        "does not establish generalization to all populations",
        "the supplied text does not establish the mechanism",
        "Do not present hypothetical alternatives or limitations absent from the source as facts",
        "Explain only changes that appear in the delivered revision",
        "Do not prescribe new evidence collection, study designs, or validation approaches",
        "Do not name examples of evidence forms, analyses, or study designs",
    ):
        assert phrase in text


def test_revision_prioritizes_high_risk_claims_and_cars_structure() -> None:
    skill = " ".join(SKILL.read_text(encoding="utf-8").split())
    guide = " ".join(
        (ROOT / "references/section-revision-guides.md")
        .read_text(encoding="utf-8")
        .split()
    )
    for phrase in (
        "Risk triage",
        "causal, mechanistic, novelty, generalization, and performance claims",
        "title, abstract conclusion, and contribution statements",
    ):
        assert phrase in skill
    for phrase in (
        "CARS",
        "Establish the territory",
        "Establish the niche",
        "Occupy the niche",
        "contribution-evidence map",
    ):
        assert phrase in guide
