import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "paper-refine"
PACKAGED_SKILL = PLUGIN / "skills" / "paper-refine"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def test_plugin_manifests_match_release_identity() -> None:
    codex = read_json(PLUGIN / ".codex-plugin" / "plugin.json")
    claude = read_json(PLUGIN / ".claude-plugin" / "plugin.json")
    assert codex["name"] == claude["name"] == "paper-refine"
    assert codex["version"] == claude["version"] == version()
    assert codex["license"] == claude["license"] == "MIT"
    assert codex["skills"] == "./skills/"
    assert "mcpServers" not in codex and "hooks" not in codex
    assert "mcpServers" not in claude and "hooks" not in claude


def test_codex_marketplace_entry_is_installable() -> None:
    marketplace = read_json(ROOT / ".agents" / "plugins" / "marketplace.json")
    assert marketplace["name"] == "paper-refine"
    assert marketplace["interface"]["displayName"] == "PaperRefine"
    assert marketplace["plugins"] == [
        {
            "name": "paper-refine",
            "source": {"source": "local", "path": "./plugins/paper-refine"},
            "policy": {
                "installation": "AVAILABLE",
                "authentication": "ON_INSTALL",
            },
            "category": "Research",
        }
    ]


def test_claude_marketplace_points_to_the_same_plugin() -> None:
    marketplace = read_json(ROOT / ".claude-plugin" / "marketplace.json")
    assert marketplace["name"] == "paper-refine"
    plugin = marketplace["plugins"][0]
    assert plugin["name"] == "paper-refine"
    assert plugin["version"] == version()
    assert plugin["source"] == "./plugins/paper-refine"


def test_codex_interface_is_chinese_first_and_scoped() -> None:
    manifest = read_json(PLUGIN / ".codex-plugin" / "plugin.json")
    interface = manifest["interface"]
    assert interface["displayName"] == "PaperRefine"
    assert "论文" in interface["shortDescription"]
    assert len(interface["defaultPrompt"]) == 3
    assert all(len(prompt) <= 128 for prompt in interface["defaultPrompt"])

    agent = yaml.safe_load(
        (PACKAGED_SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
    )
    assert agent["interface"]["display_name"] == "PaperRefine"
    assert "$paper-refine" in agent["interface"]["default_prompt"]
    assert agent["policy"]["allow_implicit_invocation"] is True


def test_packaged_skill_is_an_exact_mirror() -> None:
    assert (PACKAGED_SKILL / "SKILL.md").read_bytes() == (
        ROOT / "SKILL.md"
    ).read_bytes()
    for source in sorted((ROOT / "references").glob("*.md")):
        packaged = PACKAGED_SKILL / "references" / source.name
        assert packaged.read_bytes() == source.read_bytes()
