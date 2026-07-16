from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_release_identity() -> None:
    assert (ROOT / "VERSION").read_text(encoding="utf-8").strip() == "0.1.0"
    assert "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8")


def test_repository_scaffold() -> None:
    assert (ROOT / "requirements-dev.txt").is_file()
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".venv/", "__pycache__/", ".pytest_cache/", "dist/"):
        assert pattern in ignore


def test_ci_runs_the_complete_repository_gate() -> None:
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(
        encoding="utf-8"
    )
    for command in (
        "pip install -r requirements-dev.txt",
        "scripts/sync_plugin.py --check",
        "scripts/validate_repo.py",
        "scripts/grade_forward_eval.py",
        "pytest -v",
    ):
        assert command in workflow
    assert '"3.10"' in workflow
    assert '"3.12"' in workflow
    assert "cache-dependency-path: requirements-dev.txt" in workflow
    assert "tags:" in workflow
    assert '"v*"' in workflow


def test_release_plan_waits_for_the_exact_commit() -> None:
    plan = (ROOT / "docs/plans/2026-07-16-paper-refine-implementation.md").read_text(
        encoding="utf-8"
    )
    maintenance = (ROOT / "docs/maintenance.md").read_text(encoding="utf-8")
    assert 'COMMIT_SHA="$(git rev-parse HEAD)"' in plan
    assert '--commit "$COMMIT_SHA"' in plan
    assert '"$COMMIT_SHA"' in plan
    assert "附注版本标签" in maintenance
    assert "签名版本标签" not in maintenance
