import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SYNC_SCRIPT = ROOT / "scripts" / "sync_plugin.py"


def load_sync_module():
    assert SYNC_SCRIPT.is_file(), "sync_plugin.py must exist"
    spec = importlib.util.spec_from_file_location("paper_refine_sync", SYNC_SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def seed_root(root: Path) -> None:
    (root / "references").mkdir(parents=True)
    (root / "SKILL.md").write_text("canonical skill\n", encoding="utf-8")
    (root / "references" / "guide.md").write_text(
        "canonical guide\n", encoding="utf-8"
    )


def test_sync_reports_and_repairs_drift(tmp_path: Path) -> None:
    module = load_sync_module()
    seed_root(tmp_path)
    target = tmp_path / module.PLUGIN_SKILL
    target.mkdir(parents=True)
    (target / "SKILL.md").write_text("old\n", encoding="utf-8")

    changes = module.sync(tmp_path, check=True)
    assert "update:plugins/paper-refine/skills/paper-refine/SKILL.md" in changes

    module.sync(tmp_path)
    assert (target / "SKILL.md").read_text(encoding="utf-8") == "canonical skill\n"
    assert (target / "references" / "guide.md").read_text(
        encoding="utf-8"
    ) == "canonical guide\n"
    assert module.sync(tmp_path, check=True) == []


def test_sync_removes_stale_managed_references(tmp_path: Path) -> None:
    module = load_sync_module()
    seed_root(tmp_path)
    module.sync(tmp_path)
    stale = tmp_path / module.PLUGIN_SKILL / "references" / "stale.md"
    stale.write_text("stale\n", encoding="utf-8")
    assert any(item.startswith("remove:") for item in module.sync(tmp_path, check=True))
    module.sync(tmp_path)
    assert not stale.exists()


def test_sync_rejects_symlinked_managed_paths(tmp_path: Path) -> None:
    module = load_sync_module()
    seed_root(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    plugin_parent = tmp_path / "plugins"
    plugin_parent.mkdir()
    (plugin_parent / "paper-refine").symlink_to(outside, target_is_directory=True)
    with pytest.raises(module.SyncSafetyError):
        module.sync(tmp_path)
