#!/usr/bin/env python3
"""Validate PaperRefine identity, packaging, documentation, and fixtures."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any

import yaml


PLUGIN_SKILL = Path("plugins/paper-refine/skills/paper-refine")
CONTROLLED_FILES = (
    Path("VERSION"),
    Path("SKILL.md"),
    Path(".agents/plugins/marketplace.json"),
    Path(".claude-plugin/marketplace.json"),
    Path("plugins/paper-refine/.codex-plugin/plugin.json"),
    Path("plugins/paper-refine/.claude-plugin/plugin.json"),
    PLUGIN_SKILL / "SKILL.md",
    PLUGIN_SKILL / "agents/openai.yaml",
    Path("tests/trigger_cases.json"),
)
CONTROLLED_TREES = (Path("references"), PLUGIN_SKILL / "references")
ACTIVE_IDENTITY_FILES = (
    Path("SKILL.md"),
    Path("plugins/paper-refine/.codex-plugin/plugin.json"),
    Path("plugins/paper-refine/.claude-plugin/plugin.json"),
    PLUGIN_SKILL / "SKILL.md",
    PLUGIN_SKILL / "agents/openai.yaml",
)
TRIGGER_KEYS = {"id", "query", "should_trigger", "category"}
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")
LEGACY_PATTERN = re.compile(r"nature-polishing", re.IGNORECASE)


def finding(code: str, path: Path | str, message: str) -> dict[str, str]:
    return {"code": code, "path": Path(path).as_posix(), "message": message}


def _unsafe_component(root: Path, relative: Path) -> Path | None:
    if root.is_symlink():
        return Path(".")
    boundary = root.resolve(strict=False)
    current = root
    traversed = Path()
    for part in relative.parts:
        current /= part
        traversed /= part
        if current.is_symlink():
            return traversed
    resolved = current.resolve(strict=False)
    if resolved != boundary and not resolved.is_relative_to(boundary):
        return relative
    return None


def _controlled_tree_paths(root: Path, relative: Path) -> list[Path]:
    directory = root / relative
    if not directory.is_dir() or directory.is_symlink():
        return [relative]
    paths = [relative]
    try:
        for child in directory.rglob("*"):
            paths.append(child.relative_to(root))
    except OSError:
        pass
    return paths


def validate_paths(root: Path) -> list[dict[str, str]]:
    unsafe: set[Path] = set()
    for relative in CONTROLLED_FILES:
        component = _unsafe_component(root, relative)
        if component is not None:
            unsafe.add(component)
    for tree in CONTROLLED_TREES:
        for relative in _controlled_tree_paths(root, tree):
            component = _unsafe_component(root, relative)
            if component is not None:
                unsafe.add(component)
    return [
        finding(
            "path.unsafe",
            path,
            "controlled path uses a symlink or resolves outside the repository",
        )
        for path in sorted(unsafe)
    ]


def _read_text(root: Path, relative: Path) -> tuple[str | None, list[dict[str, str]]]:
    if _unsafe_component(root, relative) is not None:
        return None, []
    try:
        return (root / relative).read_text(encoding="utf-8"), []
    except UnicodeError:
        return None, [finding("file.unreadable", relative, "file is not UTF-8")]
    except OSError as error:
        return None, [
            finding("file.unreadable", relative, error.strerror or type(error).__name__)
        ]


def _read_json(root: Path, relative: Path) -> tuple[Any | None, list[dict[str, str]]]:
    text, errors = _read_text(root, relative)
    if text is None:
        return None, errors
    try:
        return json.loads(text), []
    except json.JSONDecodeError as error:
        return None, [finding("json.malformed", relative, str(error))]


def _parse_skill(
    root: Path, relative: Path
) -> tuple[dict[str, Any] | None, str, list[dict[str, str]]]:
    text, errors = _read_text(root, relative)
    if text is None:
        return None, "", errors
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match:
        return None, text, [
            finding("skill.frontmatter", relative, "missing or malformed frontmatter")
        ]
    try:
        metadata = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        return None, text[match.end() :], [
            finding("skill.frontmatter", relative, f"invalid YAML: {error}")
        ]
    if not isinstance(metadata, dict):
        return None, text[match.end() :], [
            finding("skill.frontmatter", relative, "frontmatter must be a mapping")
        ]
    return metadata, text[match.end() :], []


def validate_skills(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for relative in (Path("SKILL.md"), PLUGIN_SKILL / "SKILL.md"):
        metadata, _, errors = _parse_skill(root, relative)
        findings.extend(errors)
        if metadata is None:
            continue
        if set(metadata) != {"name", "description"}:
            findings.append(
                finding(
                    "skill.frontmatter-fields",
                    relative,
                    "frontmatter must contain only name and description",
                )
            )
        if metadata.get("name") != "paper-refine":
            findings.append(
                finding("skill.name", relative, "Skill name must be paper-refine")
            )
        description = metadata.get("description")
        if not isinstance(description, str) or not (1 <= len(description) <= 1024):
            findings.append(
                finding(
                    "skill.description",
                    relative,
                    "description must be a 1-1024 character string",
                )
            )
        elif "use when" not in description.lower() or "not for" not in description.lower():
            findings.append(
                finding(
                    "skill.description",
                    relative,
                    "description must include Use when and Not for scope",
                )
            )
    return findings


def validate_legacy_identity(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for relative in ACTIVE_IDENTITY_FILES:
        text, errors = _read_text(root, relative)
        findings.extend(errors)
        if text is not None and LEGACY_PATTERN.search(text):
            findings.append(
                finding(
                    "legacy.identity",
                    relative,
                    "legacy nature-polishing identity appears on an active surface",
                )
            )
    return findings


def validate_version(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    text, errors = _read_text(root, Path("VERSION"))
    findings.extend(errors)
    if text is None:
        return findings
    version = text.strip()
    if not VERSION_PATTERN.fullmatch(version):
        findings.append(
            finding("version.invalid", "VERSION", "version must use X.Y.Z semver")
        )
        return findings

    json_versions = (
        (Path("plugins/paper-refine/.codex-plugin/plugin.json"), ("version",)),
        (Path("plugins/paper-refine/.claude-plugin/plugin.json"), ("version",)),
        (Path(".claude-plugin/marketplace.json"), ("plugins", 0, "version")),
    )
    for relative, keys in json_versions:
        data, json_errors = _read_json(root, relative)
        findings.extend(json_errors)
        if data is None:
            continue
        try:
            value: Any = data
            for key in keys:
                value = value[key]
        except (KeyError, IndexError, TypeError):
            findings.append(
                finding("version.drift", relative, "version field is missing")
            )
            continue
        if value != version:
            findings.append(
                finding(
                    "version.drift",
                    relative,
                    f"manifest version {value!r} does not match {version}",
                )
            )

    readme, read_errors = _read_text(root, Path("README.md"))
    findings.extend(read_errors)
    if readme is not None and f"version-{version}-" not in readme:
        findings.append(
            finding("version.drift", "README.md", "version badge does not match VERSION")
        )
    return findings


def validate_references(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for relative in (Path("SKILL.md"), PLUGIN_SKILL / "SKILL.md"):
        _, body, errors = _parse_skill(root, relative)
        findings.extend(errors)
        for target in re.findall(r"\]\((references/[^)]+)\)", body):
            destination = relative.parent / target
            if not (root / destination).is_file():
                findings.append(
                    finding(
                        "reference.missing",
                        relative,
                        f"missing referenced file: {destination.as_posix()}",
                    )
                )
    return findings


def _markdown_files(root: Path) -> list[Path]:
    files = [Path("README.md"), Path("README.en.md"), Path("CONTRIBUTING.md")]
    for directory in (Path("docs"), Path("examples")):
        base = root / directory
        if base.is_dir() and not base.is_symlink():
            files.extend(path.relative_to(root) for path in sorted(base.glob("*.md")))
    return files


def validate_links(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for relative in _markdown_files(root):
        text, errors = _read_text(root, relative)
        findings.extend(errors)
        if text is None:
            continue
        for target in re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", text):
            target = target.strip().strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0]
            if path_part and not (root / relative.parent / path_part).resolve().exists():
                findings.append(
                    finding(
                        "docs.broken-link",
                        relative,
                        f"relative link does not resolve: {target}",
                    )
                )
    return findings


def _load_sync_module(root: Path):
    path = root / "scripts/sync_plugin.py"
    spec = importlib.util.spec_from_file_location("paper_refine_sync_validation", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_plugin_mirror(root: Path) -> list[dict[str, str]]:
    try:
        module = _load_sync_module(root)
        changes = module.sync(root, check=True)
    except (OSError, ImportError) as error:
        return [finding("plugin.drift", "scripts/sync_plugin.py", str(error))]
    except Exception as error:
        if type(error).__name__ == "SyncSafetyError":
            return [finding("path.unsafe", PLUGIN_SKILL, str(error))]
        raise
    return [finding("plugin.drift", PLUGIN_SKILL, change) for change in changes]


def validate_triggers(root: Path) -> list[dict[str, str]]:
    relative = Path("tests/trigger_cases.json")
    data, errors = _read_json(root, relative)
    findings = list(errors)
    if data is None:
        return findings
    if not isinstance(data, list):
        return findings + [
            finding("trigger.schema", relative, "trigger fixture must be a list")
        ]

    schema_ok = True
    ids: list[str] = []
    for case in data:
        if not isinstance(case, dict) or set(case) != TRIGGER_KEYS:
            schema_ok = False
            continue
        ids.append(case["id"] if isinstance(case["id"], str) else "")
        if not all(
            (
                isinstance(case["id"], str) and bool(case["id"]),
                isinstance(case["query"], str) and bool(case["query"]),
                isinstance(case["should_trigger"], bool),
                isinstance(case["category"], str) and bool(case["category"]),
            )
        ):
            schema_ok = False
    if len(ids) != len(set(ids)):
        schema_ok = False
    if not schema_ok:
        findings.append(
            finding("trigger.schema", relative, "trigger cases have invalid schema or IDs")
        )
        return findings

    positives = sum(case["should_trigger"] for case in data)
    negatives = len(data) - positives
    categories = len({case["category"] for case in data})
    if len(data) < 24 or positives < 12 or negatives < 12 or categories < 8:
        findings.append(
            finding(
                "trigger.balance",
                relative,
                "need 24 cases, 12 per side, and at least 8 categories",
            )
        )
    return findings


def validate(root: Path) -> list[dict[str, str]]:
    checks = (
        validate_paths,
        validate_skills,
        validate_legacy_identity,
        validate_version,
        validate_references,
        validate_links,
        validate_plugin_mirror,
        validate_triggers,
    )
    findings: list[dict[str, str]] = []
    for check in checks:
        findings.extend(check(root))
    unique = {
        (item["code"], item["path"], item["message"]): item for item in findings
    }
    return [unique[key] for key in sorted(unique)]


def main(argv: list[str] | None = None, *, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the PaperRefine repository.")
    parser.add_argument("--json", action="store_true", help="Print a JSON report.")
    args = parser.parse_args(argv)
    validation_root = root if root is not None else Path(__file__).resolve().parents[1]
    findings = validate(validation_root)
    if args.json:
        print(json.dumps({"ok": not findings, "findings": findings}, ensure_ascii=False))
    elif findings:
        for item in findings:
            print(f"[{item['code']}] {item['path']}: {item['message']}")
    else:
        print("PaperRefine repository validation passed.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
