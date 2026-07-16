#!/usr/bin/env python3
"""Grade committed PaperRefine forward-evaluation outputs deterministically."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


CONTRACT_HEADINGS = (
    "### Refined text",
    "### Why it is better",
)


def _extract_refined(output: str) -> str:
    marker = "### Refined text"
    if marker not in output:
        return ""
    remainder = output.split(marker, 1)[1]
    return remainder.split("\n### ", 1)[0].strip()


def grade_case(root: Path, case: dict) -> dict:
    output_path = root / "evals" / case["output"]
    errors: list[str] = []
    try:
        output = output_path.read_text(encoding="utf-8")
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
    for token in case.get("protected", []):
        if token not in scope:
            errors.append(f"protected.missing:{token}")
    lowered = output.lower()
    for forbidden in case.get("forbidden", []):
        if forbidden.lower() in lowered:
            errors.append(f"forbidden.present:{forbidden}")

    expected_refined = case.get("expected_refined")
    if expected_refined is not None and scope != expected_refined:
        errors.append("refined.changed")

    return {"id": case["id"], "passed": not errors, "errors": errors}


def grade_all(root: Path) -> list[dict]:
    cases_path = root / "evals" / "cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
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
