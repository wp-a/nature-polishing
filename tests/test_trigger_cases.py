import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests" / "trigger_cases.json"
REQUIRED_KEYS = {"id", "query", "should_trigger", "category"}


def load_cases() -> list[dict]:
    return json.loads(CASES.read_text(encoding="utf-8"))


def test_trigger_fixture_schema_and_identity() -> None:
    cases = load_cases()
    assert len(cases) >= 24
    assert all(set(case) == REQUIRED_KEYS for case in cases)
    assert len({case["id"] for case in cases}) == len(cases)
    assert all(case["id"] and case["query"] and case["category"] for case in cases)
    assert all(isinstance(case["should_trigger"], bool) for case in cases)


def test_trigger_fixture_is_balanced_and_diverse() -> None:
    cases = load_cases()
    positives = [case for case in cases if case["should_trigger"]]
    negatives = [case for case in cases if not case["should_trigger"]]
    assert len(positives) >= 12
    assert len(negatives) >= 12
    assert len({case["category"] for case in cases}) >= 8
