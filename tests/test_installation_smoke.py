import json
from pathlib import Path
import re
import shutil


ROOT = Path(__file__).resolve().parents[1]


def referenced_files(skill: Path) -> list[Path]:
    text = skill.read_text(encoding="utf-8")
    targets = re.findall(r"\]\((references/[^)]+)\)", text)
    assert len(targets) == 6
    return [skill.parent / target for target in targets]


def test_codex_direct_skill_install_is_self_contained(tmp_path: Path) -> None:
    install = tmp_path / ".codex" / "skills" / "paper-refine"
    install.mkdir(parents=True)
    shutil.copy2(ROOT / "SKILL.md", install / "SKILL.md")
    shutil.copytree(ROOT / "references", install / "references")
    assert all(path.is_file() for path in referenced_files(install / "SKILL.md"))


def test_claude_marketplace_resolves_the_packaged_skill() -> None:
    marketplace = json.loads(
        (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )
    source = ROOT / marketplace["plugins"][0]["source"]
    assert (source / ".claude-plugin" / "plugin.json").is_file()
    skill = source / "skills" / "paper-refine" / "SKILL.md"
    assert skill.is_file()
    assert all(path.is_file() for path in referenced_files(skill))


def test_copied_plugin_archive_is_self_contained(tmp_path: Path) -> None:
    source = ROOT / "plugins" / "paper-refine"
    archive = tmp_path / "paper-refine"
    shutil.copytree(source, archive)
    skill = archive / "skills" / "paper-refine" / "SKILL.md"
    assert (archive / ".codex-plugin" / "plugin.json").is_file()
    assert (archive / ".claude-plugin" / "plugin.json").is_file()
    assert all(path.is_file() for path in referenced_files(skill))


def test_forward_evaluation_has_a_recorded_outcome() -> None:
    evaluation = (ROOT / "docs" / "evaluation.md").read_text(encoding="utf-8")
    assert "## Forward Evaluation" in evaluation
    assert "To be completed" not in evaluation
    assert "Installation smoke tests" in evaluation
    assert "Dynamic outcome" in evaluation
