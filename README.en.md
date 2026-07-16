<div align="center">

# PaperRefine

**Revise existing academic text for clearer logic, safer claims, and more natural English.**

PaperRefine does not silently change scientific facts, and it explains every material edit.

[![Codex](https://img.shields.io/badge/Codex-Skill-111111)](docs/installation.md#codex-插件安装)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Plugin-D97757)](docs/installation.md#claude-code-插件安装)
[![CI](https://img.shields.io/github/actions/workflow/status/wp-a/paper-refine/ci.yml?branch=main&label=tests)](https://github.com/wp-a/paper-refine/actions)
[![Version](https://img.shields.io/badge/version-0.1.0-0A7EA4)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-2F855A)](LICENSE)

[中文](README.md) | [English](README.en.md)

</div>

## See the difference

| Before | After |
| --- | --- |
| `This excellent model could revolutionize battery management.` | `These results support further evaluation of the model for battery-management applications.` |
| A retrospective observational study “proves that X directly causes Y in every population.” | `X was significantly associated with Y.` Causality and generalization are narrowed to what the design supports. |

PaperRefine protects numbers, citations, terms, comparison directions, and qualifiers before it revises argument flow, claim-evidence alignment, and prose. See the [auditable examples](examples/README.md).

## What makes it different

- **Logic before wording:** repair paragraph roles and argument order before sentence polish.
- **Risk first:** inspect titles, abstract conclusions, contribution statements, and causal, mechanistic, generalization, novelty, or performance claims before routine grammar.
- **Claim-safe revision:** distinguish observation, association, prediction, causality, mechanism, novelty, and generalization.
- **Chinese-to-English workflow:** rebuild information order instead of translating clause by clause.
- **Auditable changes:** produce a Before/After ledger with `safe` and `author-check` decisions.
- **LaTeX preservation:** protect commands, math, citation keys, labels, values, and escapes.

## Install

### Codex

```bash
codex plugin marketplace add wp-a/paper-refine
codex plugin add paper-refine@paper-refine
```

### Claude Code

```bash
claude plugin marketplace add wp-a/paper-refine
claude plugin install paper-refine@paper-refine
```

See the [installation guide](docs/installation.md) for global and project-local Skill installs, updates, removal, and migration from `nature-polishing`.

## Try it

### Codex

```text
Use $paper-refine to polish this Results paragraph. Preserve every number, citation, qualifier, and LaTeX command. Explain material changes briefly.
```

### Claude Code plugin

```text
/paper-refine:paper-refine Translate and revise this Chinese Discussion paragraph into rigorous academic English without adding evidence or mechanisms.
```

Codex uses `$paper-refine`; the installed Claude Code plugin uses
`/paper-refine:paper-refine`. Natural-language discovery may vary by model and
runtime, so it is not the installation check.

## Modes and output

Quick mode handles a sentence through roughly three paragraphs directly. Deep mode uses:

`Protect → Diagnose → Calibrate → Rewrite → Naturalize → Verify`

The default response contains `Refined text`, up to five concrete reasons under `Why it is better`, and `Author checks` only when scientific or terminological decisions require the author.

## Scope

PaperRefine revises existing abstracts, introductions, methods, results, discussions, conclusions, titles, figure legends, Chinese research drafts, and LaTeX manuscript prose.

It is not for full-paper drafting from scratch, literature search, citation discovery, peer-review reports, reviewer responses, data analysis, figures, paper-to-PPT, acceptance predictions, authorship detection, or attempts to lower an AI-detector score.

## Examples and quality

- [Abstract revision](examples/abstract-before-after.md)
- [Chinese-to-English revision](examples/chinese-to-english.md)
- [Claim calibration](examples/claim-calibration.md)
- [LaTeX preservation](examples/latex-preservation.md)

The repository validates trigger boundaries, preservation fixtures, four committed forward-evaluation cases, frontmatter, both plugin manifests, mirror synchronization, documentation links, and version consistency. See the [evaluation record](docs/evaluation.md) and [maintenance guide](docs/maintenance.md).

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE), © 2026 wp-a.
