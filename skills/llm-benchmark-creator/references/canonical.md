# Six complete practice projects

These examples keep the task numbers and participant files from six levels of the [original layout](../SKILL.md#canonical-difficulty-scale). Their inputs are synthetic. Each project includes an English task description, a worked explanation and an additional test case.

| Positions | Level | Tasks | Complete handout | Worked example |
|---|---|---:|---|---|
| 1–20 | Easy | 20 | [T003 · Normalize a table UUID](../assets/canonical/tasks/T003/public/TASK.md) | [Input grammar and invalid records](../assets/canonical/tasks/T003/judge/README.md) |
| 21–40 | Medium | 20 | [T035 · Merge metric aliases](../assets/canonical/tasks/T035/public/TASK.md) | [Tie-breaking and stale samples](../assets/canonical/tasks/T035/judge/README.md) |
| 41–60 | Above average | 20 | [T053 · Measure merge queue age](../assets/canonical/tasks/T053/public/TASK.md) | [Graph ancestry and exact expiry times](../assets/canonical/tasks/T053/judge/README.md) |
| 61–80 | Hard | 20 | [T074 · Bound p95 across scrape histories](../assets/canonical/tasks/T074/public/TASK.md) | [Shared schedules and attainable bounds](../assets/canonical/tasks/T074/judge/README.md) |
| 81–95 | Very hard | 15 | [T089 · Reconcile volume growth](../assets/canonical/tasks/T089/public/TASK.md) | [Concurrent writes and sensor calibration](../assets/canonical/tasks/T089/judge/README.md) |
| 96–100 | Nearly impossible | 5 | [T100 · Diagnose an API regression](../assets/canonical/tasks/T100/public/TASK.md) | [Packed revisions, witnesses and adaptive trees](../assets/canonical/tasks/T100/judge/README.md) |

The [six-project collection](../assets/canonical/suite.json) contains one example per level. The **100-task** option in [the setup guide](start.md#build-your-own-suite) creates an empty authoring layout for your own material. You can choose any other group sizes. One published example per level cannot establish the ordering of the levels.

## What to give a participant

Each `public/` directory contains the full task, editable file list, starting code, input data, format rules, a runner and example checks. T053 and T100 have two original inputs each. T074 includes compressed captures, T089 a synthetic database and T100 two Git object packs with fictional authors. Keep binary files unchanged.

The accompanying `private/` cards and `judge/` directories demonstrate the owner's side of a benchmark. Everything here is intentionally public. The original private source records, evaluation cases, implementations and participant results are excluded. For a blind comparison, choose new episodes and keep owner material outside the participant's environment.

## Run an example

Use Python 3.9 or later. Start in the skill directory containing `SKILL.md`. Choose new folders outside the skill. Substitute any of the six IDs everywhere in these commands.

```sh
python3 -IB scripts/kit.py audit assets/canonical
python3 -IB scripts/kit.py give assets/canonical T035 ../practice-project
python3 -IB scripts/practice.py prepare T035 ../changed-input
```

1. Read `../practice-project/TASK.md` and the format files it names. Work only in the copy. Keep the original task files and judge material separate.
2. For your **own trusted work**, run the following commands inside the project directory. The starter is expected to fail the first check. Complete it and rerun the check. The second command uses the additional input and saves the answer.

```sh
python3 -B check_example.py
python3 -B run.py ../changed-input > ../result.json
```

3. Back in the skill directory, check the saved JSON. For untrusted submissions, first use an isolated runner with a fresh copy of all immutable files, resource limits and no access to the owner or network. Transfer only a regular result file for comparison.

```sh
python3 -IB scripts/practice.py check T035 ../result.json
```

[practice.py](../scripts/practice.py) prepares data and compares a saved result. It never runs participant code. The changed input starts from the example named in `judge/cases/manifest.json` and replaces the files under `judge/cases/replace/`. The expected result stays separate. Comparison is exact for types, strings and list order and ignores object key order. Extra keys, duplicate keys and non-finite numbers fail.

For T035 you should get `{"work":11,"idle":0,"absent":null}`. Read [why zero and null differ](../assets/canonical/tasks/T035/judge/cases/01.md). The changed case is deliberately different from the handout. Passing these checks demonstrates the published cases only.

## Design your own version

- Reconstruct a permitted work episode and recover an independent observation of success.
- Give the participant all the rules needed for that outcome. Change one meaningful dependency in a second case and work out the answer independently.
- Use the example card as a format reference. Keep actual source pointers and answer keys private. Review binary attachments, metadata and compressed contents along with text.
- Verify the starting state, plausible incorrect work and independently correct work. The resource profile in each task describes the original evaluation environment. These local practice commands do not enforce it.
- For non-programming tasks, use the [document example](../assets/example/tasks/T002/public/TASK.md) and adapt the criteria to the requested output.
