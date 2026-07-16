# Change Ledger Contract

Load this reference when the user requests before/after comparison, tracked
changes, detailed explanations, a revision audit, or a record for collaborators.

## Required table

Use one row per meaningful revision unit:

| Original | Refined | Reason | Risk |
| --- | --- | --- | --- |
| Exact source excerpt | Revised excerpt | Concise Chinese explanation by default | `safe` or `author-check` |

Keep excerpts short enough to compare. Group adjacent sentence edits only when
they implement one structural change.

## Risk labels

Use `safe` only when the change is editorial and preserves all scientific
meaning. Examples:

- grammar, articles, agreement, punctuation, or clear syntax repair
- removal of redundancy without removing a condition
- paragraph reordering that preserves the same claim-evidence relationships
- terminology normalization to an author-established term

Use `author-check` when correctness depends on knowledge not established in the
supplied text. Examples:

- choosing between technically different term translations
- adding, removing, or relocating a citation
- interpreting an ambiguous comparison or pronoun
- asserting priority, mechanism, causality, broad generalization, or clinical
  value without direct support
- downgrading a causal, mechanistic, novelty, or generalization claim, even when
  the supplied design makes the stronger wording unsupported
- changing a number, unit, sign, sample definition, or statistical statement
- deleting text that may encode an unstated limitation

Do not use a numeric confidence score. The label expresses the type of decision,
not model certainty.

## Reasons

Name the actual reason:

- `逻辑顺序` for moving premise before conclusion
- `主张强度` for matching language to evidence
- `信息归属` for attaching a condition or citation to the right claim
- `术语一致` for normalizing an established term
- `清晰度` for resolving syntax or pronoun ambiguity
- `简洁性` for removing genuine redundancy
- `自然度` for repairing a repeated template that impairs readability
- `格式保护` for changes required to keep LaTeX or file syntax valid

Avoid empty explanations such as `表达更高级`, `提升学术性`, or `优化措辞`.

## Summary after the ledger

After the table, include:

- number of `safe` rows;
- number of `author-check` rows;
- the exact author decisions still required.

Omit a separate generic `Why it is better` section when the ledger already
provides the explanation.

## Ledger checklist

- [ ] Original excerpts are exact.
- [ ] Every row describes one meaningful change.
- [ ] Reasons identify the real editorial operation.
- [ ] Risk labels follow evidence, not confidence.
- [ ] Author checks are specific and actionable.
