#!/usr/bin/env python3
"""Grade committed PaperRefine forward-evaluation outputs deterministically."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

try:
    from forward_eval_common import (
        EvalPathError,
        is_allowed_eval_env,
        load_cases,
        safe_output_path,
        skill_bundle_sha256,
    )
except ModuleNotFoundError:
    from scripts.forward_eval_common import (
        EvalPathError,
        is_allowed_eval_env,
        load_cases,
        safe_output_path,
        skill_bundle_sha256,
    )


CONTRACT_HEADINGS = (
    "### Refined text",
    "### Why it is better",
)


def _extract_section(output: str, marker: str) -> str:
    if marker not in output:
        return ""
    remainder = output.split(marker, 1)[1]
    return remainder.split("\n### ", 1)[0].strip()


def _extract_refined(output: str) -> str:
    return _extract_section(output, "### Refined text")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _metadata_errors(root: Path, case: dict, output: str) -> list[str]:
    relative = Path(case["output"]).parent / "metadata.json"
    try:
        path = safe_output_path(root, relative, must_exist=True)
        metadata = json.loads(path.read_text(encoding="utf-8"))
    except EvalPathError as error:
        return [f"metadata.path-unsafe:{error}"]
    except json.JSONDecodeError as error:
        return [f"metadata.malformed:{error}"]
    except OSError as error:
        return [f"metadata.unreadable:{error}"]

    if not isinstance(metadata, dict) or metadata.get("schema_version") != 1:
        return ["metadata.schema-invalid"]
    runs = metadata.get("runs")
    if not isinstance(runs, list):
        return ["metadata.runs-invalid"]
    matches = [
        run
        for run in runs
        if isinstance(run, dict) and run.get("id") == case["id"]
    ]
    if len(matches) != 1:
        return ["metadata.run-missing-or-duplicate"]

    run = matches[0]
    errors: list[str] = []
    if run.get("prompt_sha256") != _sha256(case["prompt"]):
        errors.append("metadata.prompt-sha-mismatch")
    if run.get("output_sha256") != _sha256(output):
        errors.append("metadata.output-sha-mismatch")
    try:
        expected_skill_sha = skill_bundle_sha256(root)
    except (OSError, ValueError):
        errors.append("metadata.skill-bundle-invalid")
    else:
        if run.get("skill") != "paper-refine:paper-refine":
            errors.append("metadata.skill-id-mismatch")
        if run.get("skill_bundle_sha256") != expected_skill_sha:
            errors.append("metadata.skill-sha-mismatch")
    model = run.get("model")
    if (
        not isinstance(model, str)
        or not model.strip()
        or model.strip().lower() == "unknown"
    ):
        errors.append("metadata.model-missing")
    if not isinstance(run.get("claude_cli_version"), str) or not run["claude_cli_version"]:
        errors.append("metadata.cli-version-missing")
    isolation = run.get("isolation")
    expected_isolation = {
        "temporary_home": True,
        "temporary_workspace": True,
        "setting_sources": ["sanitized-user"],
        "strict_mcp_config": True,
        "tools": ["Skill"],
    }
    settings_keys = (
        isolation.get("user_settings_keys") if isinstance(isolation, dict) else None
    )
    user_env_keys = (
        isolation.get("user_settings_env_keys")
        if isinstance(isolation, dict)
        else None
    )
    process_env_keys = (
        isolation.get("process_env_keys") if isinstance(isolation, dict) else None
    )
    settings_keys_are_valid = (
        isinstance(settings_keys, list)
        and all(isinstance(key, str) for key in settings_keys)
        and settings_keys == sorted(set(settings_keys))
        and set(settings_keys).issubset({"env", "model"})
    )
    user_env_keys_are_valid = (
        isinstance(user_env_keys, list)
        and all(isinstance(key, str) for key in user_env_keys)
        and user_env_keys == sorted(set(user_env_keys))
        and all(is_allowed_eval_env(key) for key in user_env_keys)
    )
    process_env_keys_are_valid = (
        isinstance(process_env_keys, list)
        and all(isinstance(key, str) for key in process_env_keys)
        and process_env_keys == sorted(set(process_env_keys))
        and "HOME" in process_env_keys
        and all(key == "HOME" or is_allowed_eval_env(key) for key in process_env_keys)
    )
    isolation_without_keys = (
        {
            key: value
            for key, value in isolation.items()
            if key
            not in {
                "user_settings_keys",
                "user_settings_env_keys",
                "process_env_keys",
            }
        }
        if isinstance(isolation, dict)
        else None
    )
    if (
        not settings_keys_are_valid
        or not user_env_keys_are_valid
        or not process_env_keys_are_valid
        or ("env" in settings_keys) != bool(user_env_keys)
        or isolation_without_keys != expected_isolation
    ):
        errors.append("metadata.isolation-invalid")
    return errors


def grade_case(root: Path, case: dict) -> dict:
    errors: list[str] = []
    try:
        output_path = safe_output_path(root, case["output"], must_exist=True)
        output = output_path.read_text(encoding="utf-8")
    except EvalPathError as error:
        return {
            "id": case["id"],
            "passed": False,
            "errors": [f"output.path-unsafe:{error}"],
        }
    except OSError as error:
        return {
            "id": case["id"],
            "passed": False,
            "errors": [f"output.unreadable:{error}"],
        }

    expects_contract = case["expect_skill_contract"]
    has_contract = output.lstrip().startswith("### Refined text") and all(
        heading in output for heading in CONTRACT_HEADINGS
    )
    if expects_contract and not has_contract:
        errors.append("contract.missing")
    if not expects_contract and "### Refined text" in output:
        errors.append("contract.unexpected")

    scope = _extract_refined(output) if expects_contract else output
    for required in case.get("required", []):
        if required not in output:
            errors.append(f"required.missing:{required}")
    for pattern in case.get("required_refined_patterns", []):
        if re.search(pattern, scope, flags=re.IGNORECASE | re.DOTALL) is None:
            errors.append(f"required-refined.missing:{pattern}")
    for token in case.get("protected", []):
        if token not in scope:
            errors.append(f"protected.missing:{token}")
    lowered = output.lower()
    for forbidden in case.get("forbidden", []):
        if forbidden.lower() in lowered:
            errors.append(f"forbidden.present:{forbidden}")
    for pattern in case.get("forbidden_refined_patterns", []):
        if re.search(pattern, scope, flags=re.IGNORECASE | re.DOTALL) is not None:
            errors.append(f"forbidden-refined.present:{pattern}")

    expected_refined = case.get("expected_refined")
    if expected_refined is not None and scope != expected_refined:
        errors.append("refined.changed")

    errors.extend(_metadata_errors(root, case, output))

    return {"id": case["id"], "passed": not errors, "errors": errors}


def grade_all(root: Path) -> list[dict]:
    cases = load_cases(root)
    return [grade_case(root, case) for case in cases]


def main(argv: list[str] | None = None, *, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Grade committed PaperRefine forward-evaluation outputs."
    )
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args(argv)
    eval_root = root if root is not None else Path(__file__).resolve().parents[1]
    report = grade_all(eval_root)
    passed = sum(item["passed"] for item in report)
    if args.json:
        print(json.dumps(report, ensure_ascii=False))
    else:
        for item in report:
            status = "PASS" if item["passed"] else "FAIL"
            detail = ", ".join(item["errors"]) if item["errors"] else "ok"
            print(f"{status} {item['id']}: {detail}")
        print(f"PaperRefine forward evaluation: {passed}/{len(report)} passed.")
    return 0 if passed == len(report) else 1


if __name__ == "__main__":
    raise SystemExit(main())
