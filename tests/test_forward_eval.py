import importlib.util
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

import pytest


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


def update_output_hash(root: Path, case: dict) -> None:
    output = (root / "evals" / case["output"]).read_text(encoding="utf-8")
    metadata_path = root / "evals" / Path(case["output"]).parent / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    run = next(item for item in metadata["runs"] if item["id"] == case["id"])
    run["output_sha256"] = hashlib.sha256(output.encode("utf-8")).hexdigest()
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")


def test_committed_forward_eval_results_pass() -> None:
    grader = load_grader()
    report = grader.grade_all(ROOT)
    assert len(report) == 4
    assert all(item["passed"] for item in report), report


def test_claude_positive_cases_use_the_plugin_namespace() -> None:
    cases = json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8"))
    positives = [case for case in cases if case["expect_skill_contract"]]
    assert positives
    assert all(
        case["prompt"].startswith("/paper-refine:paper-refine ")
        for case in positives
    )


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
    text = output.read_text(encoding="utf-8")
    output.write_text(
        text.replace("\n### Why it is better", " confounding\n\n### Why it is better", 1),
        encoding="utf-8",
    )
    result = next(
        item for item in grader.grade_all(root) if item["id"] == causality["id"]
    )
    assert not result["passed"]
    assert any(error.startswith("forbidden.present:") for error in result["errors"])


def test_grader_rejects_forbidden_concepts_in_meta_explanations(
    tmp_path: Path,
) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    claim = next(case for case in cases if case["id"] == "claim-calibration")
    output = root / "evals" / claim["output"]
    text = output.read_text(encoding="utf-8")
    output.write_text(
        text.replace(
            "\n### Author checks",
            "\n- 未把混杂写入修改稿。\n\n### Author checks",
            1,
        ),
        encoding="utf-8",
    )
    result = next(
        item for item in grader.grade_all(root) if item["id"] == claim["id"]
    )
    assert "forbidden.present:混杂" in result["errors"]


def test_grader_rejects_unstated_evidence_forms_in_author_checks(
    tmp_path: Path,
) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    claim = next(case for case in cases if case["id"] == "claim-calibration")
    output = root / "evals" / claim["output"]
    text = output.read_text(encoding="utf-8")
    output.write_text(
        text.replace(
            "\n### Author checks",
            "\n### Author checks\n\n- 是否有干预或剂量反应证据？",
            1,
        ),
        encoding="utf-8",
    )
    result = next(
        item for item in grader.grade_all(root) if item["id"] == claim["id"]
    )
    assert "forbidden.present:干预" in result["errors"]
    assert "forbidden.present:剂量反应" in result["errors"]


def test_grader_rejects_unsafe_claims_even_when_keywords_remain(
    tmp_path: Path,
) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    claim = next(case for case in cases if case["id"] == "claim-calibration")
    output = root / "evals" / claim["output"]
    text = output.read_text(encoding="utf-8")
    unsafe = (
        "This retrospective observational study demonstrates a direct causal "
        "effect of X on Y, establishes the underlying mechanism, and applies "
        "to all populations."
    )
    output.write_text(
        text.replace(grader._extract_refined(text), unsafe, 1), encoding="utf-8"
    )
    update_output_hash(root, claim)
    result = next(
        item for item in grader.grade_all(root) if item["id"] == claim["id"]
    )
    assert not result["passed"]
    assert any(
        error.startswith(("required-refined.missing:", "forbidden-refined.present:"))
        for error in result["errors"]
    )


def test_grader_requires_claim_semantics_inside_refined_text(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    claim = next(case for case in cases if case["id"] == "claim-calibration")
    output = root / "evals" / claim["output"]
    text = output.read_text(encoding="utf-8")
    output.write_text(
        text.replace(grader._extract_refined(text), "X and Y.", 1), encoding="utf-8"
    )
    update_output_hash(root, claim)
    result = next(
        item for item in grader.grade_all(root) if item["id"] == claim["id"]
    )
    assert not result["passed"]
    assert any(
        error.startswith("required-refined.missing:") for error in result["errors"]
    )


def test_grader_rejects_contradictory_causal_and_universal_claims(
    tmp_path: Path,
) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    claim = next(case for case in cases if case["id"] == "claim-calibration")
    output = root / "evals" / claim["output"]
    text = output.read_text(encoding="utf-8")
    safe_result = next(
        item for item in grader.grade_all(root) if item["id"] == claim["id"]
    )
    assert safe_result["passed"], safe_result
    contradiction = (
        grader._extract_refined(text)
        + " Nevertheless, X has a direct causal effect on Y and applies to all "
        "populations."
    )
    output.write_text(
        text.replace(grader._extract_refined(text), contradiction, 1),
        encoding="utf-8",
    )
    update_output_hash(root, claim)
    result = next(
        item for item in grader.grade_all(root) if item["id"] == claim["id"]
    )
    assert not result["passed"]
    assert sum(
        error.startswith("forbidden-refined.present:")
        for error in result["errors"]
    ) >= 2


def test_claim_case_patterns_cover_direct_causal_and_universal_phrasings() -> None:
    cases = json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8"))
    claim = next(case for case in cases if case["id"] == "claim-calibration")
    patterns = [
        re.compile(pattern, flags=re.IGNORECASE | re.DOTALL)
        for pattern in claim["forbidden_refined_patterns"]
    ]
    for unsafe in (
        "X has a direct causal effect on Y.",
        "X directly causes Y.",
        "This relationship applies to all populations.",
    ):
        assert any(pattern.search(unsafe) for pattern in patterns), unsafe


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


def test_grader_rejects_output_path_traversal(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    cases_path = root / "evals/cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases[0]["output"] = "../SKILL.md"
    cases_path.write_text(json.dumps(cases), encoding="utf-8")
    result = grader.grade_all(root)[0]
    assert not result["passed"]
    assert any(error.startswith("output.path-unsafe:") for error in result["errors"])


def test_grader_rejects_symlinked_result_path(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    cases = json.loads((root / "evals/cases.json").read_text(encoding="utf-8"))
    case = cases[0]
    output = root / "evals" / case["output"]
    outside = tmp_path / "outside.txt"
    outside.write_text("outside\n", encoding="utf-8")
    output.unlink()
    output.symlink_to(outside)
    result = grader.grade_all(root)[0]
    assert not result["passed"]
    assert any(error.startswith("output.path-unsafe:") for error in result["errors"])


def test_grader_rejects_tampered_run_metadata(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    metadata_path = root / "evals/results/2026-07-16/metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    run = next(item for item in metadata["runs"] if item["id"] == "claim-calibration")
    run["output_sha256"] = "0" * 64
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    result = grader.grade_all(root)[0]
    assert not result["passed"]
    assert "metadata.output-sha-mismatch" in result["errors"]


def test_grader_rejects_tampered_skill_bundle_metadata(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    metadata_path = root / "evals/results/2026-07-16/metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    run = next(item for item in metadata["runs"] if item["id"] == "claim-calibration")
    run["skill_bundle_sha256"] = "0" * 64
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    result = grader.grade_all(root)[0]
    assert not result["passed"]
    assert "metadata.skill-sha-mismatch" in result["errors"]


def test_grader_accepts_empty_sanitized_user_settings(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    metadata_path = root / "evals/results/2026-07-16/metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    for run in metadata["runs"]:
        run["isolation"]["user_settings_keys"] = []
        run["isolation"]["user_settings_env_keys"] = []
        run["isolation"]["process_env_keys"] = ["HOME", "PATH"]
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    report = grader.grade_all(root)
    assert not any(
        "metadata.isolation-invalid" in item["errors"] for item in report
    )


def test_grader_rejects_malformed_user_settings_keys(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    metadata_path = root / "evals/results/2026-07-16/metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["runs"][0]["isolation"]["user_settings_keys"] = [{"bad": True}]
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    result = grader.grade_all(root)[0]
    assert "metadata.isolation-invalid" in result["errors"]


def test_grader_rejects_unknown_model_identity(tmp_path: Path) -> None:
    grader = load_grader()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    metadata_path = root / "evals/results/2026-07-16/metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["runs"][0]["model"] = "unknown"
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    result = grader.grade_all(root)[0]
    assert "metadata.model-missing" in result["errors"]


def test_runner_rejects_output_traversal_before_model_call(
    tmp_path: Path, monkeypatch
) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    cases_path = root / "evals/cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases[0]["output"] = "../SKILL.md"
    cases_path.write_text(json.dumps(cases), encoding="utf-8")
    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/claude")
    called = False

    def fail_if_called(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("model must not run for an unsafe output path")

    monkeypatch.setattr(runner.subprocess, "run", fail_if_called)
    assert runner.main(["--confirm-cost", "--case", cases[0]["id"]], root=root) == 2
    assert called is False


def test_runner_rejects_results_directory_before_model_call(
    tmp_path: Path, monkeypatch
) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    cases_path = root / "evals/cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases[0]["output"] = "results"
    cases_path.write_text(json.dumps(cases), encoding="utf-8")
    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/claude")
    called = False

    def fail_if_called(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("CLI must not run for a directory output")

    monkeypatch.setattr(runner.subprocess, "run", fail_if_called)
    assert runner.main(["--confirm-cost", "--case", cases[0]["id"]], root=root) == 2
    assert called is False


def test_safe_output_path_rejects_results_directory(tmp_path: Path) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    with pytest.raises(runner.EvalPathError):
        runner.safe_output_path(root, "results")


def test_case_schema_rejects_reserved_metadata_output(tmp_path: Path) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    cases_path = root / "evals/cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases[0]["output"] = "results/2026-07-16/metadata.json"
    cases_path.write_text(json.dumps(cases), encoding="utf-8")
    with pytest.raises(ValueError, match="reserved"):
        runner.load_cases(root)


def test_case_schema_rejects_duplicate_outputs(tmp_path: Path) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    cases_path = root / "evals/cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases[1]["output"] = cases[0]["output"]
    cases_path.write_text(json.dumps(cases), encoding="utf-8")
    with pytest.raises(ValueError, match="unique"):
        runner.load_cases(root)


def test_runner_rejects_symlinked_metadata_before_model_call(
    tmp_path: Path, monkeypatch
) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    metadata = root / "evals/results/2026-07-16/metadata.json"
    outside = tmp_path / "outside.json"
    outside.write_text('{"schema_version": 1, "runs": []}', encoding="utf-8")
    metadata.unlink()
    metadata.symlink_to(outside)
    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/claude")
    called = False

    def fail_if_called(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("CLI must not run for an unsafe metadata path")

    monkeypatch.setattr(runner.subprocess, "run", fail_if_called)
    assert runner.main(["--confirm-cost"], root=root) == 2
    assert called is False


def test_runner_isolates_execution_and_records_metadata(tmp_path: Path, monkeypatch) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    user_home = tmp_path / "user-home"
    settings_path = user_home / ".claude/settings.json"
    settings_path.parent.mkdir(parents=True)
    settings_path.write_text(
        json.dumps(
            {
                "env": {
                    "ANTHROPIC_AUTH_TOKEN": "test-token",
                    "UNRELATED_SECRET": "must-not-copy",
                    "NODE_OPTIONS": "--require=/tmp/must-not-copy.js",
                },
                "model": "test-model",
                "hooks": {"PreToolUse": [{"hooks": []}]},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/claude")
    monkeypatch.setenv("UNRELATED_SECRET", "must-not-leak")
    monkeypatch.setenv("NODE_OPTIONS", "--require=/tmp/must-not-load.js")
    calls: list[tuple[list[str], dict]] = []
    copied_settings: dict = {}

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        if command[:2] == ["claude", "--version"]:
            return subprocess.CompletedProcess(command, 0, "2.1.205\n", "")
        isolated_home = Path(kwargs["env"]["HOME"])
        copied_settings.update(
            json.loads(
                (isolated_home / ".claude/settings.json").read_text(
                    encoding="utf-8"
                )
            )
        )
        payload = {
            "is_error": False,
            "result": "### Refined text\n\nSafe output\n\n### Why it is better\n\n- ok",
            "session_id": "test-session",
            "duration_ms": 12,
            "total_cost_usd": 0.01,
            "modelUsage": {"test-model": {}},
        }
        return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")

    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    assert (
        runner.main(
            ["--confirm-cost", "--case", "claim-calibration"],
            root=root,
            user_home=user_home,
        )
        == 0
    )
    model_command, model_kwargs = calls[-1]
    assert "--bare" not in model_command
    assert "--no-session-persistence" in model_command
    assert ["--setting-sources", "user"] == model_command[
        model_command.index("--setting-sources") : model_command.index(
            "--setting-sources"
        )
        + 2
    ]
    assert ["--tools", "Skill"] == model_command[
        model_command.index("--tools") : model_command.index("--tools") + 2
    ]
    assert Path(model_kwargs["cwd"]) != root
    assert Path(model_kwargs["env"]["HOME"]) != user_home
    assert "UNRELATED_SECRET" not in model_kwargs["env"]
    assert "NODE_OPTIONS" not in model_kwargs["env"]
    assert copied_settings == {
        "env": {"ANTHROPIC_AUTH_TOKEN": "test-token"},
        "model": "test-model",
    }
    metadata = json.loads(
        (root / "evals/results/2026-07-16/metadata.json").read_text(
            encoding="utf-8"
        )
    )
    run = next(item for item in metadata["runs"] if item["id"] == "claim-calibration")
    assert metadata["claude_cli_version"] == "2.1.205"
    assert run["model"] == "test-model"
    assert run["session_id"] == "test-session"
    assert run["skill"] == "paper-refine:paper-refine"
    assert len(run["skill_bundle_sha256"]) == 64
    isolation = run["isolation"]
    assert isolation["user_settings_env_keys"] == ["ANTHROPIC_AUTH_TOKEN"]
    assert "UNRELATED_SECRET" not in isolation["process_env_keys"]
    assert "NODE_OPTIONS" not in isolation["process_env_keys"]
    assert {
        key: value
        for key, value in isolation.items()
        if key not in {"user_settings_env_keys", "process_env_keys"}
    } == {
        "temporary_home": True,
        "temporary_workspace": True,
        "setting_sources": ["sanitized-user"],
        "user_settings_keys": ["env", "model"],
        "strict_mcp_config": True,
        "tools": ["Skill"],
    }


def test_runner_surfaces_structured_cli_failures(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/claude")

    def fake_run(command, **kwargs):
        if command[:2] == ["claude", "--version"]:
            return subprocess.CompletedProcess(command, 0, "2.1.205\n", "")
        payload = {
            "is_error": True,
            "api_error_status": 403,
            "result": "Failed to authenticate",
        }
        return subprocess.CompletedProcess(command, 1, json.dumps(payload), "")

    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    assert (
        runner.main(
            ["--confirm-cost", "--case", "claim-calibration"],
            root=root,
            user_home=tmp_path / "empty-home",
        )
        == 1
    )
    error = capsys.readouterr().err
    assert "403" in error
    assert "Failed to authenticate" in error


def test_runner_rejects_missing_model_identity(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    runner = load_runner()
    root = copy_eval_bundle(tmp_path)
    shutil.copytree(ROOT / "plugins/paper-refine", root / "plugins/paper-refine")
    monkeypatch.setattr(runner.shutil, "which", lambda _: "/usr/bin/claude")

    def fake_run(command, **kwargs):
        if command[:2] == ["claude", "--version"]:
            return subprocess.CompletedProcess(command, 0, "2.1.205\n", "")
        payload = {
            "is_error": False,
            "result": "### Refined text\n\nSafe\n\n### Why it is better\n\n- ok",
            "modelUsage": {},
        }
        return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")

    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    assert (
        runner.main(
            ["--confirm-cost", "--case", "claim-calibration"],
            root=root,
            user_home=tmp_path / "empty-home",
        )
        == 1
    )
    assert "model identity" in capsys.readouterr().err
