# LaTeX Preservation

Load this reference before changing LaTeX or text containing commands, math,
citations, labels, references, comments, or environments.

## Protected syntax

Treat these tokens as immutable unless the user explicitly requests a format
change:

- commands and their names, including custom macros
- citation keys inside `\cite{}`, `\citet{}`, `\citep{}`, and variants
- labels and cross-reference keys inside `\label{}`, `\ref{}`, `\autoref{}`,
  `\cref{}`, and variants
- inline and display math, equation labels, and alignment markers
- environment names and begin/end pairing
- escaped characters such as `\%`, `\_`, `\&`, `\#`, and `\$`
- comments and comment boundaries
- bibliography commands, file paths, URLs, and identifiers

Do not “improve” spelling inside keys or commands.

## Work in protected spans

Before rewriting:

1. identify protected spans;
2. revise only surrounding natural language;
3. restore the spans in their original order;
4. compare the protected-token list before and after;
5. recheck brace, delimiter, and environment balance.

If a sentence must be split, keep every command attached to the claim or object
it originally supported. Do not move a citation to support a different claim.

## Math and punctuation

- Preserve math expressions byte for byte by default.
- Keep punctuation outside or inside math according to the existing syntax
  unless correcting it was requested.
- Do not translate variable names or mathematical operators.
- Do not change decimal points, minus signs, inequality direction, subscripts,
  superscripts, or significant figures.

## Commands inside prose

Preserve non-breaking spaces and command adjacency such as
`Fig.~\ref{fig:main}`. When rewriting surrounding prose, make sure a command's
grammatical referent remains clear.

Do not add escaping blindly. Text already valid in LaTeX may contain deliberate
macros for punctuation or symbols. A second escape can break compilation.

## Environments

For tables, figures, algorithms, lists, and equations:

- preserve environment boundaries and nesting;
- revise captions, legends, or list prose only within the requested scope;
- do not reorder rows, columns, panels, equations, or items as a side effect of
  language polishing;
- retain optional arguments and placement specifiers.

## File output

For a `.tex` file, create `name_refined.tex` by default. Never overwrite a path
that already exists. If `name_refined.tex` already exists, use the next free
numbered path such as `name_refined_2.tex`, or return a patch and report the
choice. Preserve input encoding and line endings where practical. Do not insert
bilingual notes, tracked-change macros, or `% Original:` comments into a
submission file unless the user asks for that representation.

## LaTeX checklist

- [ ] Commands and custom macros unchanged.
- [ ] Citation and reference keys unchanged.
- [ ] Math and numeric notation unchanged.
- [ ] Escaped characters preserved exactly.
- [ ] Braces, delimiters, and environments remain balanced.
- [ ] Citations still attach to the same claims.
