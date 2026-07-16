# Contributing to PaperRefine

PaperRefine accepts focused improvements to academic-revision behavior, examples, tests, documentation, and cross-platform packaging.

## Before opening a change

- Keep the product scoped to revising existing academic text.
- Do not add full-paper drafting, literature search, reviewer response, data analysis, figures, or slide authoring to this Skill.
- Do not introduce phrasebanks, universal word blacklists, acceptance claims, or AI-detector promises.
- Open an issue first when a change would alter claim calibration or scientific-integrity boundaries.

## Development

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -v
```

Use test-driven development for scripts and repository behavior. Add a trigger fixture for scope changes, a preservation fixture for integrity changes, and a concise Before/After example for visible editing changes.

After modifying `SKILL.md` or `references/`:

```bash
.venv/bin/python scripts/sync_plugin.py
.venv/bin/python scripts/sync_plugin.py --check
.venv/bin/python scripts/validate_repo.py
```

## Pull requests

Describe:

1. the user-visible problem;
2. the smallest behavior change;
3. tests that failed before and pass after;
4. any scientific-integrity or compatibility risk;
5. the exact verification commands run.

Do not include real unpublished manuscripts, private review material, patient-level data, or copyrighted full-text papers in fixtures.
