#!/usr/bin/env python3
"""Regenerate PaperRefine forward-evaluation outputs with Claude Code."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

try:
    from forward_eval_common import (
        EvalPathError,
        filter_eval_environment,
        load_cases,
        safe_output_path,
        skill_bundle_sha256,
    )
except ModuleNotFoundError:
    from scripts.forward_eval_common import (
        EvalPathError,
        filter_eval_environment,
        load_cases,
        safe_output_path,
        skill_bundle_sha256,
    )


def _parse_result(stdout: str) -> dict:
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            return json.loads(line)
    raise ValueError("Claude CLI did not return a JSON result")


def _failure_summary(stdout: str, stderr: str) -> str:
    try:
        result = _parse_result(stdout)
    except (ValueError, json.JSONDecodeError):
        return stderr.strip() or "no diagnostic returned"
    parts = []
    if result.get("api_error_status") is not None:
        parts.append(f"HTTP {result['api_error_status']}")
    if isinstance(result.get("result"), str) and result["result"]:
        parts.append(result["result"])
    if isinstance(result.get("errors"), list):
        parts.extend(str(error) for error in result["errors"])
    return ": ".join(parts) or stderr.strip() or "no diagnostic returned"


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=f".{path.name}.", dir=path.parent, text=True
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _cli_version() -> str:
    environment = filter_eval_environment(dict(os.environ))
    process = subprocess.run(
        ["claude", "--version"],
        env=environment,
        text=True,
        capture_output=True,
        timeout=15,
        check=False,
    )
    if process.returncode != 0:
        raise RuntimeError("could not read Claude Code CLI version")
    return process.stdout.strip()


def _minimal_user_settings(home: Path) -> dict:
    path = home / ".claude/settings.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("user settings must be a JSON object")
    settings: dict = {}
    if isinstance(data.get("env"), dict):
        filtered_env = filter_eval_environment(data["env"])
        if filtered_env:
            settings["env"] = filtered_env
    if isinstance(data.get("model"), str):
        settings["model"] = data["model"]
    return settings


def _metadata_is_valid(data: object) -> bool:
    if (
        not isinstance(data, dict)
        or data.get("schema_version") != 1
        or not isinstance(data.get("runs"), list)
    ):
        return False
    runs = data["runs"]
    return all(
        isinstance(run, dict) and isinstance(run.get("id"), str) for run in runs
    )


def main(
    argv: list[str] | None = None,
    *,
    root: Path | None = None,
    user_home: Path | None = None,
) -> int:
    parser = argparse.ArgumentParser(
        description="Run paid Claude Code forward evaluations for PaperRefine."
    )
    parser.add_argument(
        "--confirm-cost",
        action="store_true",
        help="Acknowledge that the selected model calls may incur cost.",
    )
    parser.add_argument("--case", action="append", help="Run only this case ID.")
    parser.add_argument("--model", help="Optional Claude model override.")
    args = parser.parse_args(argv)
    if not args.confirm_cost:
        print(
            "Refusing paid model calls without --confirm-cost.",
            file=sys.stderr,
        )
        return 2
    if shutil.which("claude") is None:
        print("Claude Code CLI is not installed.", file=sys.stderr)
        return 2

    eval_root = root if root is not None else Path(__file__).resolve().parents[1]
    try:
        cases = load_cases(eval_root)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Invalid evaluation cases: {error}", file=sys.stderr)
        return 2
    selected = set(args.case or [])
    if selected:
        unknown = selected - {case["id"] for case in cases}
        if unknown:
            print(f"Unknown case IDs: {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        cases = [case for case in cases if case["id"] in selected]

    plugin = eval_root / "plugins/paper-refine"
    destinations: dict[str, Path] = {}
    metadata_paths: dict[str, Path] = {}
    try:
        for case in cases:
            destinations[case["id"]] = safe_output_path(eval_root, case["output"])
            metadata_relative = Path(case["output"]).parent / "metadata.json"
            metadata_paths[case["id"]] = safe_output_path(
                eval_root, metadata_relative
            )
    except EvalPathError as error:
        print(f"Unsafe evaluation path: {error}", file=sys.stderr)
        return 2

    for metadata_path in set(metadata_paths.values()):
        if not metadata_path.is_file():
            continue
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            print(f"Cannot read metadata: {error}", file=sys.stderr)
            return 2
        if not _metadata_is_valid(metadata):
            print("Cannot read metadata: unsupported schema", file=sys.stderr)
            return 2

    try:
        bundle_sha256 = skill_bundle_sha256(eval_root)
    except (OSError, ValueError) as error:
        print(f"Invalid PaperRefine Skill bundle: {error}", file=sys.stderr)
        return 2

    try:
        cli_version = _cli_version()
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1

    try:
        minimal_settings = _minimal_user_settings(user_home or Path.home())
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Cannot isolate user settings: {error}", file=sys.stderr)
        return 1
    setting_keys = sorted(minimal_settings)
    user_settings_env_keys = sorted(minimal_settings.get("env", {}))

    for case in cases:
        command = [
            "claude",
            "-p",
            "--plugin-dir",
            str(plugin),
            "--output-format",
            "json",
            "--no-session-persistence",
            "--setting-sources",
            "user",
            "--strict-mcp-config",
            "--tools",
            "Skill",
            "--max-turns",
            str(case.get("max_turns", 2)),
        ]
        if args.model:
            command.extend(("--model", args.model))
        command.append(case["prompt"])
        with tempfile.TemporaryDirectory(prefix="paper-refine-eval-") as sandbox:
            sandbox_path = Path(sandbox)
            workspace = sandbox_path / "workspace"
            isolated_home = sandbox_path / "home"
            workspace.mkdir()
            (isolated_home / ".claude").mkdir(parents=True)
            _atomic_write(
                isolated_home / ".claude/settings.json",
                json.dumps(minimal_settings, ensure_ascii=False, indent=2) + "\n",
            )
            environment = filter_eval_environment(dict(os.environ))
            environment["HOME"] = str(isolated_home)
            process_env_keys = sorted(environment)
            process = subprocess.run(
                command,
                cwd=workspace,
                env=environment,
                text=True,
                capture_output=True,
                timeout=180,
                check=False,
            )
        if process.returncode != 0:
            detail = _failure_summary(process.stdout, process.stderr)
            print(f"{case['id']}: Claude CLI failed: {detail}", file=sys.stderr)
            return 1
        try:
            result = _parse_result(process.stdout)
        except (ValueError, json.JSONDecodeError) as error:
            print(f"{case['id']}: {error}", file=sys.stderr)
            return 1
        if result.get("is_error") or not isinstance(result.get("result"), str):
            print(f"{case['id']}: model result failed: {result}", file=sys.stderr)
            return 1
        model_usage = result.get("modelUsage")
        models = list(model_usage) if isinstance(model_usage, dict) else []
        model_name = next(
            (model for model in models if isinstance(model, str) and model.strip()),
            None,
        )
        if model_name is None:
            print(f"{case['id']}: model identity is missing", file=sys.stderr)
            return 1
        destination = destinations[case["id"]]
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            destination = safe_output_path(eval_root, case["output"])
        except EvalPathError as error:
            print(f"Unsafe evaluation output after run: {error}", file=sys.stderr)
            return 2
        response = result["result"].rstrip() + "\n"
        _atomic_write(destination, response)

        metadata_relative = Path(case["output"]).parent / "metadata.json"
        try:
            metadata_path = safe_output_path(eval_root, metadata_relative)
        except EvalPathError as error:
            print(f"Unsafe metadata output: {error}", file=sys.stderr)
            return 2
        existing: dict = {"schema_version": 1, "runs": []}
        if metadata_path.is_file():
            try:
                existing = json.loads(metadata_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                print(f"Cannot update metadata: {error}", file=sys.stderr)
                return 1
            if not _metadata_is_valid(existing):
                print("Cannot update metadata: unsupported schema", file=sys.stderr)
                return 1
        previous_runs = [
            item for item in existing.get("runs", []) if item.get("id") != case["id"]
        ]
        run_record = {
            "id": case["id"],
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "claude_cli_version": cli_version,
            "model": model_name,
            "skill": "paper-refine:paper-refine",
            "skill_bundle_sha256": bundle_sha256,
            "session_id": result.get("session_id"),
            "duration_ms": result.get("duration_ms"),
            "total_cost_usd": result.get("total_cost_usd"),
            "prompt_sha256": _sha256(case["prompt"]),
            "output_sha256": _sha256(response),
            "isolation": {
                "temporary_home": True,
                "temporary_workspace": True,
                "setting_sources": ["sanitized-user"],
                "user_settings_keys": setting_keys,
                "user_settings_env_keys": user_settings_env_keys,
                "process_env_keys": process_env_keys,
                "strict_mcp_config": True,
                "tools": ["Skill"],
            },
        }
        metadata = {
            "schema_version": 1,
            "claude_cli_version": cli_version,
            "runs": [*previous_runs, run_record],
        }
        _atomic_write(
            metadata_path,
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        )
        print(
            f"{case['id']}: wrote {destination.relative_to(eval_root)} "
            f"(model={model_name})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
