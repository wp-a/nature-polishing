# Forward Evaluation Run: 2026-07-16

- Runner: Claude Code CLI `2.1.205`
- Model reported by CLI: `claude-fable-5`
- Plugin source: local `plugins/paper-refine`
- Runs per case: 1
- Positive cases: explicit `$paper-refine` invocation
- Negative case: natural-language near miss without explicit invocation

The first claim-calibration attempts exposed invented cohort structure,
confounding, reverse causation, and future-study recommendations. The Skill was
tightened and the committed output is the first run that passed the final
deterministic criteria. The minimal-change, LaTeX, and near-miss outputs are the
first scored runs after those criteria were defined.

Regenerate deliberately with:

```bash
python scripts/run_claude_forward_eval.py --confirm-cost
python scripts/grade_forward_eval.py
```

Model calls may incur cost and are never run in CI. CI grades the committed raw
outputs and mutation-tests the grader.
