from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def markdown_files() -> list[Path]:
    files = [ROOT / "README.md", ROOT / "README.en.md"]
    files.extend(sorted((ROOT / "docs").glob("*.md")))
    files.extend(sorted((ROOT / "examples").glob("*.md")))
    return files


def test_chinese_readme_proves_value_and_installability() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for phrase in (
        "PaperRefine",
        "修改已有论文",
        "Before",
        "After",
        "Codex",
        "Claude Code",
        "不会改动你的科学事实",
        "wp-a/paper-refine",
        "高风险优先",
    ):
        assert phrase in readme
    assert readme.index("Before") < readme.index("## 安装")
    assert "$paper-refine" in readme
    assert "/paper-refine:paper-refine" in readme
    assert "即可自动触发" not in readme


def test_english_readme_covers_the_same_product() -> None:
    readme = (ROOT / "README.en.md").read_text(encoding="utf-8")
    for phrase in (
        "PaperRefine",
        "existing academic text",
        "Before",
        "After",
        "Codex",
        "Claude Code",
        "scientific facts",
    ):
        assert phrase in readme
    assert "Use $paper-refine" in readme
    assert "/paper-refine:paper-refine" in readme
    assert "Risk first" in readme


def test_installation_docs_cover_both_platforms_and_migration() -> None:
    text = (ROOT / "docs" / "installation.md").read_text(encoding="utf-8")
    for phrase in (
        "~/.codex/skills/paper-refine",
        "~/.claude/skills/paper-refine",
        ".claude/skills/paper-refine",
        "plugin marketplace add wp-a/paper-refine",
        "nature-polishing",
        "更新",
        "卸载",
        "验证",
        "$paper-refine",
        "/paper-refine:paper-refine",
    ):
        assert phrase in text
    for command in (
        "cp -R paper-refine/references/. ~/.codex/skills/paper-refine/references/",
        "cp -R paper-refine/references/. ~/.claude/skills/paper-refine/references/",
        "cp -R /path/to/paper-refine/references/. .claude/skills/paper-refine/references/",
    ):
        assert command in text


def test_release_and_maintenance_docs_exist() -> None:
    assert "## 0.1.0" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    maintenance = (ROOT / "docs" / "maintenance.md").read_text(encoding="utf-8")
    for command in (
        "scripts/sync_plugin.py --check",
        "scripts/validate_repo.py",
        "pytest",
    ):
        assert command in maintenance
    assert "保留分歧" in maintenance
    assert "不得简单平均" in maintenance
    assert (ROOT / "CONTRIBUTING.md").is_file()


def test_relative_markdown_links_resolve() -> None:
    for path in markdown_files():
        text = path.read_text(encoding="utf-8")
        for target in re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", text):
            target = target.strip().strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            relative = target.split("#", 1)[0]
            if not relative:
                continue
            assert (path.parent / relative).resolve().exists(), (
                f"broken link in {path.relative_to(ROOT)}: {target}"
            )
