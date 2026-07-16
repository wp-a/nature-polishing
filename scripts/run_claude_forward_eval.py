#!/usr/bin/env python3
"""Regenerate PaperRefine forward-evaluation outputs with Claude Code."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys


def _parse_result(stdout: str) -> dict:
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            return json.loads(line)
    raise ValueError("Claude CLI did not return a JSON result")


def main(argv: list[str] | None = None, *, root: Path | None = None) -> int:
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
    cases = json.loads((eval_root / "evals/cases.json").read_text(encoding="utf-8"))
    selected = set(args.case or [])
    if selected:
        unknown = selected - {case["id"] for case in cases}
        if unknown:
            print(f"Unknown case IDs: {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        cases = [case for case in cases if case["id"] in selected]

    plugin = eval_root / "plugins/paper-refine"
    for case in cases:
        command = [
            "claude",
            "-p",
            "--plugin-dir",
            str(plugin),
            "--output-format",
            "json",
            "--max-turns",
            str(case.get("max_turns", 2)),
        ]
        if args.model:
            command.extend(("--model", args.model))
        command.append(case["prompt"])
        process = subprocess.run(
            command,
            cwd=eval_root,
            text=True,
            capture_output=True,
            timeout=180,
            check=False,
        )
        if process.returncode != 0:
            print(f"{case['id']}: Claude CLI failed\n{process.stderr}", file=sys.stderr)
            return 1
        try:
            result = _parse_result(process.stdout)
        except (ValueError, json.JSONDecodeError) as error:
            print(f"{case['id']}: {error}", file=sys.stderr)
            return 1
        if result.get("is_error") or not isinstance(result.get("result"), str):
            print(f"{case['id']}: model result failed: {result}", file=sys.stderr)
            return 1
        destination = eval_root / "evals" / case["output"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(result["result"].rstrip() + "\n", encoding="utf-8")
        print(
            f"{case['id']}: wrote {destination.relative_to(eval_root)} "
            f"(model={next(iter(result.get('modelUsage', {})), 'unknown')})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
