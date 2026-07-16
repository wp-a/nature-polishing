# Claim and Evidence Boundaries

Load this reference when a passage makes causal, mechanistic, novelty,
performance, clinical, universal, or cross-domain claims, or when the user asks
to check overstatement.

## Core test

For every important statement, identify:

1. **Claim**: what the sentence asks the reader to believe.
2. **Evidence**: what the supplied text directly reports or cites.
3. **Boundary**: the population, setting, comparison, uncertainty, or design
   condition beyond which the claim should not travel.

The rewrite may clarify this relationship. It may not create missing evidence.

## Claim classes

| Class | Typical meaning | Minimum safe support in supplied text |
| --- | --- | --- |
| Descriptive | X was observed | Direct observation or measurement |
| Comparative | X differed from Y | Named comparator, metric, and direction |
| Associative | X covaried with Y | Association analysis and stated adjustment |
| Predictive | X predicts Y | Defined evaluation data, target, and metric |
| Causal | X changes Y | Design or identification that supports causality |
| Mechanistic | X changes Y through M | Evidence for the intermediate mechanism |
| Generalization | Finding holds outside the study setting | Direct external, cross-domain, or prospective validation |
| Novelty | Work is first or uniquely new | Verified scope and prior-art comparison supplied by the author |

## Safe calibration

Preserve strong wording when direct support is explicit. Otherwise use the
narrowest accurate form:

- causal to associative: `caused` -> `was associated with`
- proof to support: `proves` -> `supports` or `is consistent with`
- mechanism to interpretation: `through` -> `may reflect`
- universal to scoped: name the studied cohort, dataset, material, or setting
- achieved application to possibility: `enables` -> `may support` when no
  deployment evidence is supplied
- priority to author check: retain `first` only when the author can verify the
  comparison scope

Do not weaken every statement automatically. `Showed` can be accurate for a
direct experimental result even when `proved` is not.

## High-risk zones

Check these locations first:

- title and final abstract sentence
- introduction contribution statements
- result subsection titles
- transitions from statistical result to explanation
- discussion mechanisms, clinical implications, and generalization
- conclusion statements that expand beyond the studied setting

## Distinguish observation from interpretation

A sound result paragraph often separates:

1. what was measured;
2. what changed, compared with what, and by how much;
3. what the finding may mean.

If the supplied paragraph merges all three, split it without adding an
explanation. Keep speculative interpretation explicitly qualified.

## Missing evidence

When the text asserts a claim but does not show its support:

- do not insert a citation from memory;
- do not invent a baseline, sample size, confidence interval, or mechanism;
- narrow the claim when the safe form is clear;
- otherwise preserve the claim and create an `Author checks` item naming the
  missing evidence or comparison.

## Calibration checklist

- [ ] Claim class identified.
- [ ] Evidence anchor visible in the supplied material.
- [ ] Population, setting, metric, and comparison preserved.
- [ ] Causal and mechanistic verbs justified.
- [ ] Novelty and priority not asserted without author verification.
- [ ] Implication stays inside the evidence boundary.
