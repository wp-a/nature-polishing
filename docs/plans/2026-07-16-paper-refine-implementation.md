# PaperRefine Repository Redesign Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Rebuild and release `wp-a/nature-polishing` as the Chinese-first, claim-safe, Codex- and Claude Code-compatible `wp-a/paper-refine` Agent Skill for revising existing academic manuscripts.

**Architecture:** Keep the root `SKILL.md` and `references/` directory as the canonical source for direct Agent Skill installation. Mirror those files into a single distributable plugin under `plugins/paper-refine`, validate the mirror and both platform manifests in CI, and use fixture-based contract tests to protect trigger scope, scientific integrity, LaTeX preservation, and the visible output format.

**Tech Stack:** Agent Skills Markdown/YAML, Python 3.10+, pytest, PyYAML, JSON plugin manifests, GitHub Actions, Codex plugin metadata, Claude Code plugin metadata, GitHub CLI.

---

## Preconditions

- Work in `/Users/wangpeng/.config/superpowers/worktrees/nature-polishing/paper-refine-repository-redesign` on branch `feature/paper-refine-repository-redesign`.
- Read `docs/plans/2026-07-16-paper-refine-design.md` before editing.
- Use @skill-creator and @writing-skills for Skill behavior and forward-evaluation design.
- Use @test-driven-development before implementation changes.
- Use @plugin-creator before writing plugin manifests.
- Use @requesting-code-review and @verification-before-completion before integration.
- Use @finishing-a-development-branch after all verification passes.
- Preserve the existing repository until the final remote-rename task; do not publish intermediate broken packaging.

### Task 1: Establish release identity and the test harness

**Files:**

- Create: `.gitignore`
- Create: `LICENSE`
- Create: `VERSION`
- Create: `requirements-dev.txt`
- Create: `pytest.ini`
- Create: `tests/__init__.py`
- Create: `tests/helpers.py`
- Create: `tests/test_repository.py`

**Step 1: Write the failing repository tests**

Create `tests/test_repository.py`:

```python
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_release_identity() -> None:
    assert (ROOT / "VERSION").read_text(encoding="utf-8").strip() == "0.1.0"
    assert "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8")


def test_repository_scaffold() -> None:
    assert (ROOT / "requirements-dev.txt").is_file()
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".venv/", "__pycache__/", ".pytest_cache/", "dist/"):
        assert pattern in ignore
```

Create `tests/helpers.py`:

```python
from pathlib import Path
import re

import yaml


def load_skill(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"Missing YAML frontmatter: {path}"
    return yaml.safe_load(match.group(1)), text[match.end():]
```

**Step 2: Run the test and verify failure**

Run:

```bash
python3 -m pytest tests/test_repository.py -v
```

Expected: FAIL because the release and Python test files do not exist.

**Step 3: Add the minimal scaffold**

Use:

```text
VERSION: 0.1.0
requirements-dev.txt: pytest>=8,<9 and PyYAML>=6,<7
pytest.ini: testpaths = tests; addopts = -ra
LICENSE: standard MIT text, copyright 2026 wp-a
```

**Step 4: Install and verify**

Run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests/test_repository.py -v
```

Expected: 2 tests pass.

**Step 5: Commit**

```bash
git add .gitignore LICENSE VERSION requirements-dev.txt pytest.ini tests
git commit -m "test: establish PaperRefine repository harness"
```

### Task 2: Capture baseline behavior and define the Skill contract

**Files:**

- Create: `docs/evaluation.md`
- Create: `tests/trigger_cases.json`
- Create: `tests/test_trigger_cases.py`
- Create: `tests/test_skill.py`

**Step 1: Capture no-Skill and legacy-Skill baselines**

Following @writing-skills, run representative prompts without loading the legacy Skill, then with the legacy `nature-polishing` Skill. Record the outputs or compact evidence-backed observations in `docs/evaluation.md` for these cases:

1. Short English Results paragraph with numbers, qualifiers, and a citation.
2. Chinese Discussion paragraph that implies causality from association.
3. High-quality abstract that should receive minimal edits.
4. LaTeX paragraph with `\cite{}`, `\ref{}`, `$...$`, percentages, and custom commands.
5. Near-miss requests for full-paper drafting, literature search, reviewer response, and paper-to-PPT.

Record failures under fixed headings: trigger, preservation, claim calibration, naturalness, output contract, and unnecessary interaction.

**Step 2: Write trigger fixtures**

Create `tests/trigger_cases.json` with at least 24 cases and this schema:

```json
[
  {
    "id": "zh-polish-paragraph",
    "query": "润色这段英文论文，保留所有数字和引用",
    "should_trigger": true,
    "category": "polish"
  },
  {
    "id": "near-miss-write-paper",
    "query": "从零帮我写一篇完整论文",
    "should_trigger": false,
    "category": "full-drafting"
  }
]
```

Require at least 12 positive and 12 negative cases across English polish, Chinese-to-English, logic revision, claim calibration, full drafting, literature search, reviewer response, slides, citation-only, and general translation.

**Step 3: Write failing contract tests**

Create `tests/test_skill.py`:

```python
from pathlib import Path
import re

from tests.helpers import load_skill

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"


def test_frontmatter_is_cross_platform() -> None:
    metadata, body = load_skill(SKILL)
    assert set(metadata) == {"name", "description"}
    assert metadata["name"] == "paper-refine"
    assert 1 <= len(metadata["description"]) <= 1024
    assert len(body.splitlines()) <= 260


def test_description_has_positive_and_negative_scope() -> None:
    metadata, _ = load_skill(SKILL)
    description = " ".join(metadata["description"].split()).lower()
    for phrase in ("polish", "revise", "translate", "existing"):
        assert phrase in description
    for phrase in ("not for", "from-scratch", "literature search"):
        assert phrase in description


def test_skill_exposes_the_integrity_and_output_contracts() -> None:
    text = SKILL.read_text(encoding="utf-8")
    for phrase in (
        "Protect",
        "Diagnose",
        "Calibrate",
        "Rewrite",
        "Naturalize",
        "Verify",
        "Refined text",
        "Why it is better",
        "Author checks",
        "Do not fabricate",
    ):
        assert phrase in text


def test_references_are_one_level_and_exist() -> None:
    _, body = load_skill(SKILL)
    links = re.findall(r"\]\((references/[^)]+)\)", body)
    assert len(links) == 6
    assert all(link.count("/") == 1 for link in links)
    assert all((ROOT / link).is_file() for link in links)
```

Create `tests/test_trigger_cases.py` to validate schema, unique IDs, balanced positive/negative cases, and at least eight categories. These are static contract fixtures; actual forward evaluations are recorded separately in `docs/evaluation.md`.

**Step 4: Verify failure**

Run:

```bash
.venv/bin/python -m pytest tests/test_skill.py tests/test_trigger_cases.py -v
```

Expected: FAIL because the legacy name, frontmatter, workflow, and trigger fixtures do not meet the new contract.

**Step 5: Commit tests and baseline evidence**

```bash
git add docs/evaluation.md tests
git commit -m "test: define PaperRefine behavior contract"
```

### Task 3: Rewrite the canonical Skill and focused references

**Files:**

- Modify: `SKILL.md`
- Delete: `references/phrasebank-playbook.md`
- Delete: `references/published-article-patterns.md`
- Delete: `references/section-moves.md`
- Delete: `references/style-guardrails.md`
- Delete: `references/writing-strategy.md`
- Create: `references/claim-evidence-boundaries.md`
- Create: `references/section-revision-guides.md`
- Create: `references/chinese-to-english.md`
- Create: `references/natural-academic-prose.md`
- Create: `references/latex-preservation.md`
- Create: `references/change-ledger.md`

**Step 1: Confirm the contract tests fail for the intended reasons**

Run:

```bash
.venv/bin/python -m pytest tests/test_skill.py -v
```

Expected: failures mention `nature-polishing`, extra frontmatter fields, missing workflow stages, and missing new references.

**Step 2: Rewrite `SKILL.md`**

Use this exact frontmatter shape:

```yaml
---
name: paper-refine
description: >-
  Use when a user wants to polish, revise, restructure, or translate existing academic manuscript text into clearer publication-ready English, including abstracts, introductions, results, discussions, methods, conclusions, titles, figure legends, Chinese research drafts, claim calibration, overclaim correction, and tracked before/after explanations. Not for writing a full paper from scratch, literature search, citation discovery, peer-review reports, reviewer responses, paper-to-PPT, or general non-academic translation.
---
```

Use these top-level sections:

```markdown
# PaperRefine
## Non-negotiable integrity rules
## Route the request
## Quick mode
## Deep mode
## Section and language guidance
## Output contract
## File handling
## Failure handling
## Final verification
```

Keep mandatory decisions in `SKILL.md`; move detailed rules to the six one-level references. Do not include fixed universal sentence-length limits, a word blacklist, British spelling as a default, or a phrasebank.

**Step 3: Write the six references**

Each reference begins with when to load it and ends with a compact checklist:

- `claim-evidence-boundaries.md`: classify descriptive, comparative, associative, predictive, causal, mechanistic, novelty, and generalization claims; define permitted strengthening and mandatory downgrades.
- `section-revision-guides.md`: section responsibilities and paragraph-level diagnostic questions without journal branding.
- `chinese-to-english.md`: information ordering, subject recovery, terminology, articles, tense, ambiguity, and author-check handling.
- `natural-academic-prose.md`: diagnose repetitive rhythm, generic transitions, promotional wording, empty meta-discourse, and synonym churn by context rather than a blacklist.
- `latex-preservation.md`: preserve commands, environments, math, citation keys, labels, comments, and escape state.
- `change-ledger.md`: define the `Original | Refined | Reason | Risk` table and `safe` / `author-check` criteria.

**Step 4: Run focused tests**

Run:

```bash
.venv/bin/python -m pytest tests/test_skill.py -v
```

Expected: all Skill contract tests pass.

**Step 5: Commit**

```bash
git add SKILL.md references tests/test_skill.py
git commit -m "feat: rebuild the PaperRefine revision workflow"
```

### Task 4: Add auditable examples and preservation fixtures

**Files:**

- Create: `examples/README.md`
- Create: `examples/abstract-before-after.md`
- Create: `examples/chinese-to-english.md`
- Create: `examples/claim-calibration.md`
- Create: `examples/latex-preservation.md`
- Create: `tests/fixtures/preservation_cases.json`
- Create: `tests/test_examples.py`
- Create: `tests/test_contract_fixtures.py`

**Step 1: Write failing example tests**

Create tests that require every example to contain:

```python
for heading in ("## Input", "## Refined text", "## Why it is better"):
    assert heading in example
```

Require claim-calibration examples to include `## Author checks`, and require the LaTeX example's input and refined blocks to preserve the exact tokens:

```python
TOKENS = (r"\cite{smith2025}", r"\ref{fig:main}", r"$p < 0.05$", r"95\%")
```

Create preservation fixtures with fields `id`, `input`, `must_preserve`, `forbidden_additions`, and `expected_risk`.

**Step 2: Verify failure**

Run:

```bash
.venv/bin/python -m pytest tests/test_examples.py tests/test_contract_fixtures.py -v
```

Expected: FAIL because examples and fixtures do not exist.

**Step 3: Write evidence-safe examples**

Use short, realistic examples where improvements are visible without inventing domain facts. Every before/after explanation must identify whether the change affected logic, claim strength, information order, grammar, or rhythm. Keep all source numbers, citations, entities, and uncertainty terms unchanged unless the example explicitly demonstrates safe claim downgrading.

**Step 4: Verify tests**

Run:

```bash
.venv/bin/python -m pytest tests/test_examples.py tests/test_contract_fixtures.py -v
```

Expected: all example and fixture tests pass.

**Step 5: Commit**

```bash
git add examples tests
git commit -m "docs: add auditable PaperRefine examples"
```

### Task 5: Package one canonical Skill for Codex and Claude Code

**Files:**

- Create: `.agents/plugins/marketplace.json`
- Create: `.claude-plugin/marketplace.json`
- Create: `plugins/paper-refine/.codex-plugin/plugin.json`
- Create: `plugins/paper-refine/.claude-plugin/plugin.json`
- Create: `plugins/paper-refine/skills/paper-refine/agents/openai.yaml`
- Create: `scripts/sync_plugin.py`
- Create: `tests/test_manifests.py`
- Create: `tests/test_sync_plugin.py`

**Step 1: Read @plugin-creator before choosing manifest fields**

Use the smallest plugin: one Skill, no MCP servers, hooks, agents, apps, commands, or settings.

**Step 2: Write failing manifest tests**

Require:

```python
assert codex_manifest["name"] == "paper-refine"
assert claude_manifest["name"] == "paper-refine"
assert codex_manifest["version"] == claude_manifest["version"] == version()
assert codex_manifest["license"] == claude_manifest["license"] == "MIT"
assert codex_manifest["skills"] == "./skills/"
assert marketplace_plugin["source"] == "./plugins/paper-refine"
```

Require the packaged Skill and every packaged reference to match the canonical files byte for byte. Require the Codex display name `PaperRefine`, Chinese-first short description, and prompts for English polish, Chinese-to-English revision, and claim calibration.

**Step 3: Verify failure**

Run:

```bash
.venv/bin/python -m pytest tests/test_manifests.py tests/test_sync_plugin.py -v
```

Expected: FAIL because plugin manifests and mirror do not exist.

**Step 4: Implement manifests and synchronization**

Adapt the proven synchronization approach from the local Paper2PPT repository:

- canonical sources are root `SKILL.md` and every file under root `references/`;
- destination is `plugins/paper-refine/skills/paper-refine/`;
- `scripts/sync_plugin.py --check` returns 1 and prints drift without writing;
- normal mode updates changed files and removes stale managed reference files;
- reject symlink components and paths escaping repository/plugin boundaries.

Run:

```bash
.venv/bin/python scripts/sync_plugin.py
```

**Step 5: Verify tests**

Run:

```bash
.venv/bin/python -m pytest tests/test_manifests.py tests/test_sync_plugin.py -v
```

Expected: all packaging tests pass.

**Step 6: Commit**

```bash
git add .agents .claude-plugin plugins scripts tests
git commit -m "feat: package PaperRefine for Codex and Claude Code"
```

### Task 6: Build the Chinese-first README and maintenance documentation

**Files:**

- Rewrite: `README.md`
- Create: `README.en.md`
- Create: `docs/installation.md`
- Create: `docs/maintenance.md`
- Create: `CONTRIBUTING.md`
- Create: `CHANGELOG.md`
- Create: `tests/test_docs.py`

**Step 1: Write failing documentation tests**

Require README to contain:

```python
for phrase in (
    "PaperRefine",
    "修改已有论文",
    "Before",
    "After",
    "Codex",
    "Claude Code",
    "不会改动你的科学事实",
    "wp-a/paper-refine",
):
    assert phrase in readme
```

Require every relative Markdown link in `README.md`, `README.en.md`, and `docs/*.md` to resolve. Require installation docs to cover global and project-local paths, plugin installation, migration from `nature-polishing`, update, uninstall, and verification.

**Step 2: Verify failure**

Run:

```bash
.venv/bin/python -m pytest tests/test_docs.py -v
```

Expected: FAIL because the current README is English-only and uses the legacy identity.

**Step 3: Write the documentation**

README first viewport order:

1. `PaperRefine` and one-sentence Chinese value proposition.
2. Codex, Claude Code, CI, version, and license badges.
3. A compact Before/After example with one claim-safety note.
4. Two-command quick installation for each platform.
5. Three copy-ready Chinese prompts.

Then document capabilities, quick/deep modes, example index, safety boundaries, repository structure, contributing, provenance, and license. Put maintainer details in `docs/maintenance.md`, not the README first half.

**Step 4: Verify docs**

Run:

```bash
.venv/bin/python -m pytest tests/test_docs.py -v
```

Expected: all documentation tests pass.

**Step 5: Commit**

```bash
git add README.md README.en.md docs CONTRIBUTING.md CHANGELOG.md tests/test_docs.py
git commit -m "docs: launch the Chinese-first PaperRefine experience"
```

### Task 7: Add repository validation and CI

**Files:**

- Create: `scripts/validate_repo.py`
- Create: `tests/test_validator.py`
- Create: `.github/workflows/ci.yml`

**Step 1: Write failing validator tests**

Test that the validator detects:

- malformed YAML frontmatter;
- fields other than `name` and `description`;
- legacy `nature-polishing` on active surfaces;
- plugin version drift;
- missing references and broken Markdown links;
- mirror drift;
- unsafe symlink-controlled paths;
- malformed or unbalanced trigger fixtures.

The CLI must support human output and `--json`, returning 0 only when no findings exist.

**Step 2: Verify failure**

Run:

```bash
.venv/bin/python -m pytest tests/test_validator.py -v
```

Expected: FAIL because the validator does not exist.

**Step 3: Implement the validator**

Expose small pure validation functions plus:

```python
def main(argv: list[str] | None = None, *, root: Path | None = None) -> int:
    ...
```

Reuse the sync script in check mode instead of duplicating mirror comparison logic. Scope the legacy-name scan to active product surfaces; allow migration history inside `CHANGELOG.md` and `docs/plans/`.

**Step 4: Add CI**

The workflow runs on pushes and pull requests with Python 3.10 and 3.12:

```yaml
- run: python -m pip install -r requirements-dev.txt
- run: python scripts/sync_plugin.py --check
- run: python scripts/validate_repo.py
- run: python -m pytest -v
```

**Step 5: Verify**

Run:

```bash
.venv/bin/python -m pytest tests/test_validator.py -v
.venv/bin/python scripts/sync_plugin.py --check
.venv/bin/python scripts/validate_repo.py
.venv/bin/python -m pytest -v
```

Expected: validator reports `PaperRefine repository validation passed`; all tests pass.

**Step 6: Commit**

```bash
git add scripts/validate_repo.py tests/test_validator.py .github/workflows/ci.yml
git commit -m "ci: enforce PaperRefine repository contracts"
```

### Task 8: Run forward evaluations and installation smoke tests

**Files:**

- Modify: `docs/evaluation.md`
- Create: `tests/test_installation_smoke.py`

**Step 1: Write failing installation smoke tests**

Use temporary directories to simulate:

- Codex skill install by copying root `SKILL.md` and `references/`;
- Claude plugin install by resolving the marketplace source and plugin Skill path;
- plugin package remaining self-contained when copied without the repository root.

Assert that all six referenced files resolve relative to the loaded packaged `SKILL.md`.

**Step 2: Verify failure**

Run:

```bash
.venv/bin/python -m pytest tests/test_installation_smoke.py -v
```

Expected: FAIL until the install fixtures and path resolution are implemented correctly.

**Step 3: Implement smoke fixtures and run forward evaluations**

Run the same five behavioral scenarios recorded in Task 2 with the new Skill. Add before/after observations to `docs/evaluation.md`, including whether the new Skill:

- triggered only on in-scope prompts;
- preserved protected tokens;
- downgraded unsupported causal/general claims;
- left already-good text substantially unchanged;
- returned the locked output contract;
- avoided unnecessary pre-questions.

Record remaining limitations honestly; do not claim deterministic LLM output.

**Step 4: Run the complete local gate**

Run:

```bash
.venv/bin/python scripts/sync_plugin.py --check
.venv/bin/python scripts/validate_repo.py
.venv/bin/python -m pytest -v
git diff --check
git status --short
```

Expected: all checks pass and only intended evaluation/test changes remain.

**Step 5: Commit**

```bash
git add docs/evaluation.md tests/test_installation_smoke.py
git commit -m "test: verify PaperRefine behavior and installation"
```

### Task 9: Review, integrate locally, and verify `main`

**Files:**

- Modify only files required by review findings.

**Step 1: Invoke @requesting-code-review**

Review the complete branch against the approved design, prioritizing trigger errors, scientific-integrity regressions, platform packaging drift, unsafe file behavior, and missing tests.

**Step 2: Address findings with focused tests**

For every accepted defect, add or update a failing test first, implement the smallest fix, and rerun the focused and full suites. Commit fixes separately.

**Step 3: Invoke @verification-before-completion**

Run fresh commands:

```bash
.venv/bin/python scripts/sync_plugin.py --check
.venv/bin/python scripts/validate_repo.py
.venv/bin/python -m pytest -v
git diff --check
git status --short
```

Expected: zero validator findings, all tests pass, clean branch.

**Step 4: Invoke @finishing-a-development-branch and merge locally**

From `/Users/wangpeng/博客/nature-polishing`:

```bash
git merge --no-ff feature/paper-refine-repository-redesign
```

Recreate a clean environment on `main` and rerun the complete gate before any remote mutation.

### Task 10: Rename the GitHub repository and publish PaperRefine 0.1.0

**Files:**

- Modify only remote metadata and release state after local verification.

**Step 1: Verify authentication and remote state**

Run:

```bash
gh auth status
git remote -v
gh repo view wp-a/nature-polishing --json nameWithOwner,defaultBranchRef,url
```

Expected: authenticated account can administer `wp-a/nature-polishing`; default branch is `main`.

**Step 2: Push verified `main`**

```bash
git push origin main
```

Wait for the pushed `main` workflow to finish successfully before renaming or
tagging. Resolve the exact pushed commit instead of assuming the newest run is
the correct one:

```bash
COMMIT_SHA="$(git rev-parse HEAD)"
gh run list --repo wp-a/nature-polishing \
  --workflow CI --event push --branch main --commit "$COMMIT_SHA" \
  --limit 1 --json databaseId,headSha,status,conclusion
```

Verify that the returned `headSha` is exactly `"$COMMIT_SHA"`, then pass that
run's `databaseId` to `gh run watch RUN_ID --exit-status` to enforce the gate.

**Step 3: Rename and update discovery metadata**

```bash
gh api --method PATCH repos/wp-a/nature-polishing -f name=paper-refine
gh repo edit wp-a/paper-refine \
  --description "中文优先的学术论文润色与逻辑重构 Skill，保留科学事实并支持 Codex 与 Claude Code。" \
  --add-topic academic-writing \
  --add-topic paper-polishing \
  --add-topic manuscript-editing \
  --add-topic codex-skill \
  --add-topic claude-code \
  --add-topic chinese
git remote set-url origin https://github.com/wp-a/paper-refine.git
```

Verify the new URL, repository description, topics, and default branch before continuing.

**Step 4: Create and verify the release tag**

```bash
git tag -a v0.1.0 -m "PaperRefine 0.1.0"
git push origin v0.1.0
```

The CI workflow includes `v*` tag pushes. Obtain the tag run for the exact tagged
commit with:

```bash
gh run list --repo wp-a/paper-refine \
  --workflow CI --event push --branch v0.1.0 --commit "$COMMIT_SHA" \
  --limit 1 --json databaseId,headSha,status,conclusion
```

Verify that `headSha` is exactly `"$COMMIT_SHA"`, then wait with
`gh run watch RUN_ID --exit-status`. Do not create the GitHub Release unless the
tag run succeeds.

**Step 5: Create and verify the remote release**

```bash
gh release create v0.1.0 \
  --repo wp-a/paper-refine \
  --title "PaperRefine 0.1.0" \
  --notes-file CHANGELOG.md
```

Before using the full changelog as notes, ensure the file contains a single concise 0.1.0 release section or generate a temporary release-notes excerpt outside the repository.

Then verify:

Run:

```bash
gh repo view wp-a/paper-refine --json nameWithOwner,description,repositoryTopics,url
gh release view v0.1.0 --repo wp-a/paper-refine
gh run list --repo wp-a/paper-refine --limit 5
```

If either the main or tag CI gate fails, invoke the GitHub Actions debugging workflow before changing code. Never publish the release first and inspect CI afterward.

**Step 6: Final report**

Report:

- new repository and release URLs;
- final commit and tag;
- exact local test/validator counts;
- CI status;
- whether the local legacy `~/.codex/skills/nature-polishing` install was left untouched, with migration commands from `docs/installation.md`.
