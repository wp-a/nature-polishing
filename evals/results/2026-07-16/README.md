# Forward Evaluation Run: 2026-07-16

- Runner and model: recorded per case in generated `metadata.json`
- Plugin source: local `plugins/paper-refine`, loaded explicitly
- Isolation: temporary HOME and workspace; only sanitized user-level auth and
  model settings are copied, while project/local settings, user Skills/plugins,
  memory, and MCP servers are excluded; the built-in `Skill` loader is the only
  enabled tool
- Runs per case: 1
- Positive cases: explicit Claude Code plugin invocation via
  `/paper-refine:paper-refine`
- Negative case: natural-language near miss without explicit invocation

The committed files are a fresh isolated run after the final deterministic
criteria were defined. `metadata.json` records the CLI version, model, session,
timestamp, cost, prompt hash, output hash, loaded Skill-bundle hash, and
isolation settings for every case. For environment auditing it records only
the names of sanitized user-setting and process variables, never their values.
The grader applies the evidence boundary to the whole response and checks claim
semantics specifically inside `Refined text`.

Regenerate deliberately with:

```bash
python scripts/run_claude_forward_eval.py --confirm-cost
python scripts/grade_forward_eval.py
```

Model calls may incur cost and are never run in CI. CI grades the committed raw
outputs and mutation-tests the grader.
