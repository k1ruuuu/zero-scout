# Evidence decision evaluation

The evaluation command scores supplied predictions; it does not call any AI API or
interact with targets. Use Python and PyYAML already required by the CLI.

From repository root:

```bash
PYTHONPATH=scripts python3 -m zero_scout eval-score \
  resources/local-fixtures/evaluation-cases.json \
  resources/local-fixtures/evaluation-answers.json \
  resources/local-fixtures/evaluation-predictions.json
```

The example contains 12 synthetic cases, separately supplied answers, and three
intentionally incomplete example predictions. Its 2/12 score is a scorer fixture,
not measured AI performance. Missing cases count as errors. Supply a second set of
predictions through `--compare <file>` to get paired deltas. Inputs use schema_version 1
and cases, answers or predictions respectively. All labels use the existing review
dispositions. No arbitrary code, prompts, model output processing beyond labels, or
remote sources are executed. Use trusted local files; inputs are bounded by the
existing YAML loader. JSON fixtures are parsed as strict YAML-compatible JSON.

See [evaluation reference](../references/case-studies/EVALUATION.md) for the independent
review protocol. The answers ship with this repository: this is not an independent
holdout or evidence of improved bug discovery.

## Adaptation scope

Claude-BugHunter separates its evaluation harness from the engine and records limitations
of benchmark results. Zero-Scout now has an independent offline scoring counterpart
for evidence judgments only. Native host execution, model inference, live Burp connectivity,
automated discovery and exploitation, and disclosed-report harvesting are not added.
No external source code or skill content was imported. Public report corpus acquisition
and verification remain outstanding. Licensing of Zero-Scout itself is a maintainer decision.
