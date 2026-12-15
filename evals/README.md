# Evaluating the skill itself

`cases/` — six briefs spanning every genre. They are valid `brief.json` files: copy one into a fresh project to run a case.

`rubric.json` — severity definitions, the dimensions each reviewer judges, and the calibration rule.

`baselines/llm-presentation.json` records a historical presentation that passed the older checks despite missing most of the explanation promised in its brief.

```sh
python evals/run.py
```

The runner builds a synthetic project with the same brief. One of thirteen declared terms appears in the slide title, and twelve appear only in the notes. A synthetic successful browser report lets the regression test verify that the content gates still block the project and report all twelve missing terms. The runner writes `results/harness.json`. The browser tests in [scripts/](../scripts/) exercise real HTML and rendering separately.
