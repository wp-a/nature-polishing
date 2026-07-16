import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "preservation_cases.json"
REQUIRED_KEYS = {
    "id",
    "input",
    "must_preserve",
    "forbidden_additions",
    "expected_risk",
}


def load_cases() -> list[dict]:
    return json.loads(FIXTURES.read_text(encoding="utf-8"))


def test_preservation_fixture_schema() -> None:
    cases = load_cases()
    assert len(cases) >= 8
    assert all(set(case) == REQUIRED_KEYS for case in cases)
    assert len({case["id"] for case in cases}) == len(cases)
    assert all(case["expected_risk"] in {"safe", "author-check"} for case in cases)


def test_preservation_fixtures_have_actionable_constraints() -> None:
    for case in load_cases():
        assert case["input"].strip()
        assert case["must_preserve"]
        assert all(token in case["input"] for token in case["must_preserve"])
        assert case["forbidden_additions"]


def test_claim_downgrades_require_author_confirmation() -> None:
    guide = (ROOT / "references" / "change-ledger.md").read_text(encoding="utf-8")
    safe, author_check = guide.split("Use `author-check`", 1)
    assert "claim downgrade" not in safe
    assert "causal" in author_check
