import importlib.util
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_repo.py"


def load_validator():
    assert VALIDATOR.is_file(), "validate_repo.py must exist"
    spec = importlib.util.spec_from_file_location("paper_refine_validator", VALIDATOR)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy_repo(tmp_path: Path) -> Path:
    target = tmp_path / "repo"
    shutil.copytree(
        ROOT,
        target,
        ignore=shutil.ignore_patterns(
            ".git", ".venv", ".pytest_cache", "__pycache__", "*.pyc"
        ),
    )
    return target


def codes(module, root: Path) -> set[str]:
    return {finding["code"] for finding in module.validate(root)}


def test_current_repository_is_valid() -> None:
    module = load_validator()
    assert module.validate(ROOT) == []


def test_validator_detects_frontmatter_and_legacy_identity(tmp_path: Path) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    skill = root / "SKILL.md"
    text = skill.read_text(encoding="utf-8")
    text = text.replace("name: paper-refine", "name: nature-polishing\nversion: 9.9.9")
    skill.write_text(text, encoding="utf-8")
    found = codes(module, root)
    assert "skill.frontmatter-fields" in found
    assert "skill.name" in found
    assert "legacy.identity" in found


def test_validator_detects_malformed_frontmatter(tmp_path: Path) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    skill = root / "SKILL.md"
    skill.write_text(skill.read_text(encoding="utf-8").replace("---\n", "--\n", 1))
    assert "skill.frontmatter" in codes(module, root)


def test_validator_detects_version_and_plugin_drift(tmp_path: Path) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    manifest = root / "plugins/paper-refine/.codex-plugin/plugin.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    data["version"] = "9.9.9"
    manifest.write_text(json.dumps(data), encoding="utf-8")
    packaged = root / "plugins/paper-refine/skills/paper-refine/SKILL.md"
    packaged.write_text("drift\n", encoding="utf-8")
    found = codes(module, root)
    assert "version.drift" in found
    assert "plugin.drift" in found


def test_validator_detects_missing_reference_and_broken_link(tmp_path: Path) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    (root / "references/change-ledger.md").unlink()
    readme = root / "README.md"
    readme.write_text(
        readme.read_text(encoding="utf-8") + "\n[missing](docs/missing.md)\n",
        encoding="utf-8",
    )
    found = codes(module, root)
    assert "reference.missing" in found
    assert "docs.broken-link" in found


def test_validator_detects_unsafe_controlled_symlink(tmp_path: Path) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    outside = tmp_path / "outside-skill.md"
    outside.write_text("outside\n", encoding="utf-8")
    (root / "SKILL.md").unlink()
    (root / "SKILL.md").symlink_to(outside)
    assert "path.unsafe" in codes(module, root)


def test_validator_detects_malformed_or_unbalanced_triggers(tmp_path: Path) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    fixtures = root / "tests/trigger_cases.json"
    fixtures.write_text(
        json.dumps(
            [
                {
                    "id": "only-one",
                    "query": "polish this",
                    "should_trigger": True,
                    "category": "polish",
                }
            ]
        ),
        encoding="utf-8",
    )
    assert "trigger.balance" in codes(module, root)


def test_json_cli_reports_findings(tmp_path: Path, capsys) -> None:
    module = load_validator()
    root = copy_repo(tmp_path)
    (root / "VERSION").write_text("invalid\n", encoding="utf-8")
    assert module.main(["--json"], root=root) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is False
    assert any(item["code"] == "version.invalid" for item in report["findings"])
