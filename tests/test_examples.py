from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = (
    "abstract-before-after.md",
    "chinese-to-english.md",
    "claim-calibration.md",
    "latex-preservation.md",
)


def test_example_index_links_every_example() -> None:
    index = (ROOT / "examples" / "README.md").read_text(encoding="utf-8")
    for name in EXAMPLES:
        assert f"]({name})" in index


def test_examples_follow_visible_output_contract() -> None:
    for name in EXAMPLES:
        text = (ROOT / "examples" / name).read_text(encoding="utf-8")
        for heading in ("## Input", "## Refined text", "## Why it is better"):
            assert heading in text, f"{name} missing {heading}"


def test_claim_calibration_exposes_author_checks() -> None:
    text = (ROOT / "examples" / "claim-calibration.md").read_text(
        encoding="utf-8"
    )
    assert "## Author checks" in text
    assert "回顾性观察研究" in text


def test_chinese_example_does_not_invent_per_dataset_consistency() -> None:
    text = (ROOT / "examples" / "chinese-to-english.md").read_text(
        encoding="utf-8"
    )
    assert "consistent gains across the evaluated datasets" not in text
    assert "an average of 4.2 percentage points" in text
    assert "does not by itself establish generalization" in text


def test_latex_example_preserves_protected_tokens_before_and_after() -> None:
    text = (ROOT / "examples" / "latex-preservation.md").read_text(
        encoding="utf-8"
    )
    tokens = (
        r"\cite{smith2025}",
        r"\ref{fig:main}",
        r"$p < 0.05$",
        r"95\%",
    )
    for token in tokens:
        assert text.count(token) >= 2, f"protected token not preserved: {token}"
