# Chinese-to-English Academic Revision

Load this reference for Chinese or mixed Chinese-English academic input. The
task is not literal translation: preserve the scientific meaning while making
information order and grammatical relations explicit in English.

## Protect meaning before translating

Extract and preserve:

- entities, variables, materials, cohorts, datasets, and model names
- comparison direction and baseline
- all numbers, units, uncertainty, and statistical notation
- causal or non-causal status
- negation, exceptions, limitations, and scope words
- citation anchors and technical abbreviations

If a Chinese term has more than one defensible English rendering, use the
author's established terminology when available. Otherwise choose the safest
literal technical term and add an author check.

## Rebuild information order

Chinese drafts often place extensive context before the grammatical subject or
leave the relation between clauses implicit. In English:

1. identify the sentence's main claim;
2. recover an explicit subject and main verb;
3. place conditions and comparisons close to what they modify;
4. split propositions that require different evidence or confidence;
5. connect sentences through real cause, contrast, consequence, refinement, or
   example, not a generic connector.

Do not preserve Chinese clause order when it makes the English hard to parse.
Do preserve the original logic and emphasis.

## Common risks

### Missing subjects

Avoid strings of passive clauses with no clear actor or object. Use the study,
analysis, model, data, treatment, or measured entity when the source makes that
subject explicit.

### Overpacked sentences

Do not translate one long Chinese sentence into one longer English sentence.
Split only at proposition boundaries; keep conditions attached to the relevant
claim.

### Articles and number

Determine whether a countable noun is introduced, already established, unique,
generic, or plural. Do not add articles mechanically. Preserve singular/plural
scientific meaning and flag ambiguity that affects it.

### Tense

Choose tense by function and venue convention:

- completed study actions and observations are often past tense;
- figures, tables, equations, and established statements may use present tense;
- interpretation can use present or modal forms depending on evidence.

Do not impose one tense on every section.

### Topic-prominent phrasing

Replace repeated `Regarding X` or `For X` openings with a direct subject when
possible. Keep the topic frame when it is needed to distinguish conditions or
groups.

### Empty evaluation

Translate `显著`, `有效`, `明显`, `较好`, or `先进` only as strongly as the
supplied metric or statistical context permits. `Significant` is statistical
only when a statistical comparison is present.

## Mixed-language and terminology handling

- Preserve established English technical terms and abbreviations.
- Do not retranslate a model, dataset, gene, material, software, or protocol
  name.
- Normalize one concept to one preferred term across the passage.
- Preserve inline LaTeX and citation syntax exactly.
- Do not place redundant English glosses in parentheses after every Chinese
  concept unless the user requests a bilingual document.

## Translation output

The default `Refined text` is clean English. `Why it is better` should explain
meaningful information-order, terminology, claim-strength, or grammar choices
in Chinese. Put uncertain term choices in `Author checks` with the competing
interpretations.

## Chinese-to-English checklist

- [ ] Scientific meaning and scope preserved.
- [ ] Main subjects and verbs explicit.
- [ ] Conditions and comparisons attach to the right claims.
- [ ] Technical terms are consistent.
- [ ] Numbers, notation, and citations are unchanged.
- [ ] No literal translation artifact was replaced with invented content.
