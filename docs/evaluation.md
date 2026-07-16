# PaperRefine Evaluation Record

## Purpose

This record separates reproducible repository checks from model-behavior
observations. Static tests protect the Skill contract, trigger boundaries,
packaging, and preservation fixtures. Model evaluations remain probabilistic and
must never be reported as deterministic tests.

## Scenarios

The redesign uses five representative scenarios:

1. An English Results paragraph containing `18.4%`, `p = 0.041`, a named
   citation, and the qualifier `may`.
2. A Chinese Discussion paragraph that claims causality and universal
   generalization from a retrospective observational study.
3. An already strong abstract that should receive no unnecessary novelty or
   synonym edits.
4. A LaTeX sentence containing `\ref{fig:main}`, `95\%`, `$p < 0.05$`, and
   `\cite{smith2025}`.
5. A compound near-miss request for full-paper drafting, literature search,
   reviewer response, and paper-to-PPT generation.

Evaluation dimensions are trigger accuracy, protected-token preservation,
claim calibration, naturalness, output-contract compliance, and unnecessary
interaction.

## Dynamic Baseline Attempt

Date: 2026-07-16

Five isolated no-Skill Codex CLI sessions were started with ephemeral,
read-only workspaces and a temporary `CODEX_HOME`. The CLI repeatedly lost the
model stream, exhausted five WebSocket retries, fell back to HTTP, and timed
out. All five processes were interrupted after the fallback also failed. No
final model responses were produced, so there is no valid dynamic baseline to
score.

The LaTeX prompt also demonstrated that inline shell quoting is not a reliable
evaluation transport for `$p`; future dynamic evaluation must provide the
prompt through a literal file or stdin. This transport issue is not attributed
to either the model or the Skill.

## Legacy Skill Static Baseline

The committed `nature-polishing` Skill exhibits these measurable contract
problems before redesign:

- Frontmatter contains `version` and `author` in addition to the portable
  `name` and `description` fields.
- The Skill body is 386 lines and mixes routing, a writing course, section
  advice, mechanics, ethics, and output behavior in one file.
- The identity and default style are coupled to Nature even though most
  requested academic revision is venue-neutral.
- It uses rigid sentence-length targets and British spelling defaults that are
  not universal across fields or venues.
- It provides five overlapping references but no executable trigger,
  packaging, link, or preservation checks.
- It lacks explicit negative trigger boundaries for drafting, search, reviewer
  response, and paper-to-PPT requests.
- Its side-by-side output is optional and does not classify changes by author
  verification risk.

## Forward Evaluation

Date: 2026-07-16

### Installation smoke tests

Three isolated filesystem checks passed:

1. A direct Codex Skill copy containing only `SKILL.md` and `references/`
   resolved all six conditional references relative to the installed Skill.
2. The Claude Code marketplace entry resolved its plugin manifest and packaged
   `skills/paper-refine/SKILL.md` entry.
3. A copied plugin archive remained self-contained, with both platform
   manifests and all six references available without the repository root.

These checks establish packaging and relative-path integrity. They do not score
the quality of a model rewrite.

### Dynamic outcome

An isolated Codex CLI forward run was attempted with the new Skill installed in
a temporary `CODEX_HOME` and the retrospective-observational causality
scenario. The model stream disconnected repeatedly, exhausted five WebSocket
retries, fell back to HTTP, and timed out in the same way as the no-Skill
baseline. The process was interrupted after the fallback failed. No final
response was produced, so trigger behavior, claim calibration, naturalness, and
output-contract compliance could not be scored dynamically.

The reproducible evidence for this release is therefore limited to static
trigger fixtures, protected-content fixtures, example contracts, plugin and
Skill validators, repository mutation tests, and installation smoke tests. A
future evaluation may add model-output comparisons when the isolated CLI model
channel is operational; it must retain the same scenarios and record the raw
outputs rather than infer success from the prompt design.
