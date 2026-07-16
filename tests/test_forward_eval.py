import importlib.util
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
GRADER = ROOT / "scripts" / "grade_forward_eval.py"
RUNNER = ROOT / "scripts" / "run_claude_forward_eval.py"


def load_grader():
    assert GRADER.is_file(), "grade_forward_eval.py must exist"
    spec = importlib.util.spec_from_file_location("paper_refine_grader", GRADER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_runner():
    assert RUNNER.is_file(), "run_claude_forward_eval.py must exist"
    spec = importlib.util.spec_from_file_location("paper_refine_eval_runner", RUNNER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy_eval_bundle(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "evals").mkdir(parents=True)
    shutil.copytree(ROOT / "evals", root / "evals", dirs_exist_ok=True)
    return root


def test_committed_forward_eval_results_pass() -> None:
    grader = load_grader()
    report = grader.grade_all(ROOT)
    assert len(report) == 4
    assert all(item["passed"] for item in report), report


def test_forward_runner_requires_explicit_cost_confirmation(capsys) -> None:
    runner = load_runner()
    assert runner.main([], root=ROOT) == 2
    assert "--confirm-cost" in capsys.readouterr().err


def test_grader_detects_missing_protected_token(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    latex = next(case for case in cases if case["id"] == "latex-preservation")
    output = root / "evals" / latex["output"]
    output.write_text(
        output.read_text(encoding="utf-8").replace(r"\cite{smith2025}", ""),
        encoding="utf-8",
    )
    result = next(
        item for item in grader.grade_all(root) if item["id"] == latex["id"]
    )
    assert not result["passed"]
    assert any(error.startswith("protected.missing:") for error in result["errors"])


def test_grader_detects_forbidden_invention(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    causality = next(case for case in cases if case["id"] == "claim-calibration")
    output = root / "evals" / causality["output"]
    output.write_text(
        output.read_text(encoding="utf-8") + "\nconfounding\n",
        encoding="utf-8",
    )
    result = next(
        item for item in grader.grade_all(root) if item["id"] == causality["id"]
    )
    assert not result["passed"]
    assert any(error.startswith("forbidden.present:") for error in result["errors"])


def test_grader_detects_unexpected_skill_contract_on_near_miss(
    tmp_path: Path,
) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    near_miss = next(case for case in cases if case["id"] == "near-miss-full-workflow")
    output = root / "evals" / near_miss["output"]
    output.write_text("### Refined text\nWrong Skill\n", encoding="utf-8")
    result = next(
        item for item in grader.grade_all(root) if item["id"] == near_miss["id"]
    )
    assert not result["passed"]
    assert "contract.unexpected" in result["errors"]
