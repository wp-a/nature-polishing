"""Shared schema and path safety for PaperRefine forward evaluations."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re


REQUIRED_CASE_KEYS = {
    "id",
    "prompt",
    "output",
    "max_turns",
    "expect_skill_contract",
    "required",
    "protected",
    "forbidden",
}
RESERVED_RESULT_NAMES = {"metadata.json", "readme.md"}
ALLOWED_ENV_NAMES = {
    "PATH",
    "TMPDIR",
    "TMP",
    "TEMP",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "TERM",
    "USER",
    "LOGNAME",
    "SHELL",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "ALL_PROXY",
    "NO_PROXY",
    "http_proxy",
    "https_proxy",
    "all_proxy",
    "no_proxy",
    "SSL_CERT_FILE",
    "SSL_CERT_DIR",
    "REQUESTS_CA_BUNDLE",
    "CURL_CA_BUNDLE",
    "NODE_EXTRA_CA_CERTS",
    "CLAUDE_CODE_ATTRIBUTION_HEADER",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
    "DISABLE_TELEMETRY",
    "DISABLE_AUTOUPDATER",
}
ALLOWED_ENV_PREFIXES = ("ANTHROPIC_", "AWS_", "GOOGLE_", "AZURE_")


class EvalPathError(ValueError):
    """Raised when an evaluation output can escape its managed boundary."""


def is_allowed_eval_env(name: str) -> bool:
    return name in ALLOWED_ENV_NAMES or name.startswith(ALLOWED_ENV_PREFIXES)


def filter_eval_environment(source: dict[str, str]) -> dict[str, str]:
    return {
        name: value
        for name, value in source.items()
        if isinstance(name, str)
        and isinstance(value, str)
        and is_allowed_eval_env(name)
    }


def skill_bundle_sha256(root: Path) -> str:
    skill_root = root / "plugins/paper-refine/skills/paper-refine"
    relative_files = [Path("SKILL.md")]
    references = skill_root / "references"
    relative_files.extend(
        path.relative_to(skill_root) for path in sorted(references.glob("*.md"))
    )
    if len(relative_files) < 2:
        raise ValueError("PaperRefine Skill bundle has no references")

    digest = hashlib.sha256()
    for relative in relative_files:
        path = skill_root / relative
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"unsafe or missing Skill bundle file: {relative}")
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def load_cases(root: Path) -> list[dict]:
    path = root / "evals/cases.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("evals/cases.json must contain a non-empty list")
    ids: set[str] = set()
    outputs: set[str] = set()
    for case in data:
        if not isinstance(case, dict) or not REQUIRED_CASE_KEYS.issubset(case):
            raise ValueError("each eval case is missing required fields")
        if not isinstance(case["id"], str) or not case["id"] or case["id"] in ids:
            raise ValueError("eval case IDs must be non-empty and unique")
        if not isinstance(case["output"], str) or not case["output"]:
            raise ValueError(f"{case['id']}: output must be a non-empty string")
        normalized_output = Path(case["output"]).as_posix()
        if Path(normalized_output).name.lower() in RESERVED_RESULT_NAMES:
            raise ValueError(f"{case['id']}: output filename is reserved")
        if normalized_output in outputs:
            raise ValueError("eval case outputs must be unique")
        outputs.add(normalized_output)
        for field in ("required_refined_patterns", "forbidden_refined_patterns"):
            patterns = case.get(field, [])
            if not isinstance(patterns, list) or not all(
                isinstance(pattern, str) and pattern for pattern in patterns
            ):
                raise ValueError(f"{case['id']}: {field} must be a list of strings")
            try:
                for pattern in patterns:
                    re.compile(pattern)
            except re.error as error:
                raise ValueError(f"{case['id']}: invalid {field}: {error}") from error
        ids.add(case["id"])
    return data


def safe_output_path(
    root: Path, output: str | Path, *, must_exist: bool = False
) -> Path:
    relative = Path(output)
    if (
        relative.is_absolute()
        or len(relative.parts) < 2
        or relative.parts[0] != "results"
        or ".." in relative.parts
    ):
        raise EvalPathError(f"output must stay under evals/results: {output}")

    if root.is_symlink():
        raise EvalPathError("repository root must not be a symlink")
    boundary = root / "evals" / "results"
    target = root / "evals" / relative
    current = root
    for part in ("evals", *relative.parts):
        current /= part
        if current.is_symlink():
            raise EvalPathError(f"symlink is not allowed in output path: {current}")

    resolved_boundary = boundary.resolve(strict=False)
    resolved_target = target.resolve(strict=False)
    if resolved_target != resolved_boundary and not resolved_target.is_relative_to(
        resolved_boundary
    ):
        raise EvalPathError(f"output escapes evals/results: {output}")
    if target.exists() and not target.is_file():
        raise EvalPathError(f"output is not a regular file: {output}")
    if must_exist and not target.is_file():
        raise EvalPathError(f"output is missing or not a regular file: {output}")
    return target
