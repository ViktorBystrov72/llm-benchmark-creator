# LLM Benchmark Creator

Turn your own work into a benchmark for AI agents or language models. Start with approved tasks, documents or session exports. Build a separate handout and scoring guide for each task, compare saved results under a declared protocol, and check whether adjacent difficulty levels actually differ.

The instructions work with text, files and stateful tasks. Use any local or hosted system that can receive the task and return the required result. The optional standard-library tools work offline. They never call a model, run submitted code or send data to a service.

## Use the skill

1. Extract the [latest skill ZIP](https://github.com/ViktorBystrov72/llm-benchmark-creator/releases/latest/download/llm-benchmark-creator.zip) or copy [skills/llm-benchmark-creator](skills/llm-benchmark-creator/) as a whole into the skills directory supported by your agent. Keep the folder name. You can also give your agent [SKILL.md](skills/llm-benchmark-creator/SKILL.md) and access to the accompanying reference files.
2. Start a new authoring session. The entire collection is in English. You can ask the agent to create tasks in your preferred language. For example, use this prompt.

   > Use llm-benchmark-creator. Build a benchmark from the approved examples in the folder I specify. Identify the skill being tested, recover evidence for each expected outcome, and show me the proposed tasks before drafting. Keep the answer key private. Do not launch models or transmit any material.

3. Keep your own material outside both this repository and the installed skill. Use a separate, isolated session for each participant. Give it only the files for one task. Keep grading and logs on the owner's side.

Read the [quick start](skills/llm-benchmark-creator/references/start.md), [participant interface](skills/llm-benchmark-creator/references/participants.md), [tool reference](skills/llm-benchmark-creator/references/tools.md) and [difficulty guide](skills/llm-benchmark-creator/references/difficulty-validation.md). You can use your own data format or follow the included one.

## The original 100-task split

The canonical layout is **20/20/20/20/15/5**. You can change the total, number of levels, labels and proportions. Order the levels from easier to harder. Tasks inside a level need no further ranking.

| Positions | Level | Tasks | Complete handout | Worked example |
|---|---|---:|---|---|
| 1–20 | Easy | 20 | [T003 · Normalize a table UUID](skills/llm-benchmark-creator/assets/canonical/tasks/T003/public/TASK.md) | [Input grammar and invalid records](skills/llm-benchmark-creator/assets/canonical/tasks/T003/judge/README.md) |
| 21–40 | Medium | 20 | [T035 · Merge metric aliases](skills/llm-benchmark-creator/assets/canonical/tasks/T035/public/TASK.md) | [Tie-breaking and stale samples](skills/llm-benchmark-creator/assets/canonical/tasks/T035/judge/README.md) |
| 41–60 | Above average | 20 | [T053 · Measure merge queue age](skills/llm-benchmark-creator/assets/canonical/tasks/T053/public/TASK.md) | [Graph ancestry and exact expiry times](skills/llm-benchmark-creator/assets/canonical/tasks/T053/judge/README.md) |
| 61–80 | Hard | 20 | [T074 · Bound p95 across scrape histories](skills/llm-benchmark-creator/assets/canonical/tasks/T074/public/TASK.md) | [Shared schedules and attainable bounds](skills/llm-benchmark-creator/assets/canonical/tasks/T074/judge/README.md) |
| 81–95 | Very hard | 15 | [T089 · Reconcile volume growth](skills/llm-benchmark-creator/assets/canonical/tasks/T089/public/TASK.md) | [Concurrent writes and sensor calibration](skills/llm-benchmark-creator/assets/canonical/tasks/T089/judge/README.md) |
| 96–100 | Nearly impossible | 5 | [T100 · Diagnose an API regression](skills/llm-benchmark-creator/assets/canonical/tasks/T100/public/TASK.md) | [Packed revisions, witnesses and adaptive trees](skills/llm-benchmark-creator/assets/canonical/tasks/T100/judge/README.md) |

Each row links to one complete participant project from the original collection, with synthetic inputs, starter files, format specifications, runnable checks and expected outputs. Each walkthrough includes an additional input and an answer derived from the rules. The level names describe the author's initial judgment. Establish difficulty on your own tasks with fresh evidence for every adjacent pair.

**All six examples are public teaching material.** Keep them out of blind comparisons. Only the six handouts and new teaching materials are included here. The original private tests, solutions, session history and model runs stay with their owner.

## Try one project offline

Use Python 3.9 or newer with the standard library. Start at the repository root and choose fresh output paths. These commands check the six examples and copy one participant project.

```sh
python3 -IB skills/llm-benchmark-creator/scripts/kit.py audit skills/llm-benchmark-creator/assets/canonical
python3 -IB skills/llm-benchmark-creator/scripts/kit.py give skills/llm-benchmark-creator/assets/canonical T035 ../practice-project
```

Open `../practice-project/TASK.md`, work on your own copy and run `python3 -B check_example.py` inside that directory. The starter is deliberately incomplete. See [how to run the additional case](skills/llm-benchmark-creator/references/canonical.md) and [the worked answer](skills/llm-benchmark-creator/assets/canonical/tasks/T035/judge/reference.md).

## Check packaging and reporting

```sh
python3 -IB skills/llm-benchmark-creator/scripts/kit.py audit skills/llm-benchmark-creator/assets/example
python3 -IB skills/llm-benchmark-creator/scripts/kit.py pack skills/llm-benchmark-creator/assets/example ../example-release
python3 -IB skills/llm-benchmark-creator/scripts/kit.py verify skills/llm-benchmark-creator/assets/example ../example-release
python3 -IB skills/llm-benchmark-creator/scripts/kit.py give skills/llm-benchmark-creator/assets/example T002 ../example-input
```

The release contains a private owner archive, two separate handouts and checksums. The last command writes just the second task's three public files. A folder alone does not isolate an agent. Do not give a participant access to the parent folder or the skill.

To test the reporting path, use the fictional observations below.

```sh
python3 -IB skills/llm-benchmark-creator/scripts/kit.py index skills/llm-benchmark-creator/assets/example --out ../example-index.json
python3 -IB skills/llm-benchmark-creator/scripts/study.py plan ../example-index.json skills/llm-benchmark-creator/assets/demo/config.json --out ../example-plan.json
python3 -IB skills/llm-benchmark-creator/scripts/study.py report ../example-plan.json skills/llm-benchmark-creator/assets/demo/synthetic.json --out ../example-report.json
```

The two small tasks under `assets/example` and the observations under `assets/demo` are synthetic. The report should have six graded records and one adjacent pair. The example demonstrates the arithmetic of unequal repeat counts and missing observations. It provides no evidence about real models.

## Use your own tasks

Choose a layout. The first command creates 100 blank cards in six groups with English labels. The second creates 12 in three custom groups. Neither imports the public examples.

```sh
python3 -IB skills/llm-benchmark-creator/scripts/kit.py init ../canonical-set --name "Team tasks" --version 1.0 --canonical
python3 -IB skills/llm-benchmark-creator/scripts/kit.py init ../custom-set --name "Review tasks" --version 1.0 --level "Routine=5" --level "Multi-step=4" --level "Expert=3"
```

Fill in the generated task files and private cards. Use `scan` to create a candidate inventory, inspect its contents and freeze the reviewed copy with `lock`. Run `audit`, `pack` and `verify` before sharing an individual handout.

For an authorized study, create your own configuration and plan, then run `study.py template` to produce an empty journal. Your client or operator handles execution, isolation and grading. Enter the observed outcomes and run `study.py report`. Validate the evidence behind every entry. File checks cannot establish task fairness, the truth of a score or permission to distribute content.

## Run the tests

```sh
python3 -IB -m unittest discover -s tests -v
```

The tests use local examples and temporary directories. No provider credentials are required.

## License and attribution

Adapted from [evals-from-sessions](https://github.com/ibragim-bad/evals-from-sessions) by Ibragim Badertdinov under the [MIT License](LICENSE). The [method notes](skills/llm-benchmark-creator/references/design-from-benchmarks.md) credit public research. Check permissions for your own materials before distributing any benchmark.
