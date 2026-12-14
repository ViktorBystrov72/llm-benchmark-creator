# Getting started

## Use the guide without installing software

Install the entire `llm-benchmark-creator` directory using your agent's skill mechanism or open [SKILL.md](../SKILL.md) and point your agent to the supporting files. With a text-only client, supply the instructions and relevant sections as text. Work with authorized, sanitized excerpts. Keep owner materials away from the participants you will evaluate.

Try this prompt, replacing the placeholders.

> Use llm-benchmark-creator. Review my tasks from `<approved sources>` during `<period>`. I want to compare `<capability or type of work>`. Exclude `<exclusions>`. Propose a suite based on the number of independent episodes. Show the evidence available for grading each task. Prepare separate materials for the owner and participants. Do not send anything externally or run models.

If you know the desired size, specify the total, level names and counts. For a coverage goal, describe the skills to cover. Ask the agent to flag gaps if too few episodes qualify. For a review step, add “Show me the shortlist first and wait for my selection.”

1. Build a [source register](authoring.md#analyze-the-source). Record observable results and evidence.
2. Prepare a [handout](authoring.md#participant-handout) and [criteria](authoring.md#acceptance-matrix) for one task. Separate participant examples from accepted alternatives and reasons for rejection.
3. Give a fresh reader only the handout. Review their answers and clarify ambiguous points. Test the starter and counterexamples. Repeat for each selected task.
4. Package the collection in your preferred format. For an authorized study, follow the [participant guide](participants.md) and [comparison rules](difficulty-validation.md).

## Choose a practice exercise

- Explore [six full projects](canonical.md), one for each level of the original scale. Each includes a participant project, rules, data, expected outputs and a walkthrough. The `give` command exports only the participant project.
- Use the two fictional tasks below to test packaging and calculations without running models.

## Try the small demonstration

The [demo suite](../assets/example/) includes two fictional tasks. [Compute a ledger balance](../assets/example/tasks/T001/public/TASK.md) asks for a file with a function. [Write a schedule update](../assets/example/tasks/T002/public/TASK.md) asks for a text response based on two documents. Try an answer and compare it with the grading instructions for [the first](../assets/example/tasks/T001/judge/README.md) and [second](../assets/example/tasks/T002/judge/README.md) tasks. These public examples cannot establish participant ability.

The following commands are optional. Run them from the skill directory containing `SKILL.md` with Python 3.9 or newer and the standard library. Substitute your interpreter command for `python3` if necessary. Choose **new, writable paths** outside the skill and your source data. The examples use sibling directories. For an installed skill, you may prefer a separate workspace.

### Check a handout

```sh
python3 -IB scripts/kit.py audit assets/example
python3 -IB scripts/kit.py pack assets/example ../example-release
python3 -IB scripts/kit.py verify assets/example ../example-release
python3 -IB scripts/kit.py give assets/example T002 ../example-input
```

The `example-release` directory contains `owner.zip`, `T001.zip`, `T002.zip` and `SHA256SUMS`. The `example-input` directory contains only `TASK.md`, `schedule.md` and `changes.md`. Give participants just those files without access to the parent. The `give` command copies files and provides no sandbox.

### Check the calculations without models

```sh
python3 -IB scripts/kit.py index assets/example --out ../example-index.json
python3 -IB scripts/study.py plan ../example-index.json assets/demo/config.json --out ../example-plan.json
python3 -IB scripts/study.py template ../example-plan.json --out ../example-blank.json
python3 -IB scripts/study.py report ../example-plan.json assets/demo/synthetic.json --out ../example-report.json
```

Use the blank journal to learn the format. The final command uses the [fictional journal](../assets/demo/synthetic.json). All scores and IDs are illustrative. It tests arithmetic offline. Compare the output with the [manual calculation](tools.md#worked-calculation).

## Build your own suite

For the [canonical scale](../SKILL.md#canonical-difficulty-scale) of 100 tasks, create an empty structure. This command imports no practice tasks.

```sh
python3 -IB scripts/kit.py init ../my-hundred --name "Team tasks" --version 1.0 --canonical
```

Alternatively, choose your own size, proportions and levels. Repeat `--level` in increasing order of difficulty. For an unranked suite use a single level containing all tasks. This example creates five tasks in two groups.

```sh
python3 -IB scripts/kit.py init ../my-set --name "Team tasks" --version 1.0 --level "Local rule=2" --level "Multiple sources=3"
```

Fill in the generated files. The manifest `suite.json` holds the version, ordered groups and stable task IDs. When revising the suite, retain IDs for existing tasks, update the version and adjust group membership. Keep raw traces, attempt journals and calculations outside the suite.

| Path | What to supply |
|---|---|
| `private/<ID>.json` | Give related tasks the same `source_id` for a shared episode. Put a private revision or excerpt locator in `source`. Describe the request, action, outcome and independent evidence in `request`, `action`, `outcome` and `evidence`. |
| Same card | Use `adaptation` for sanitization, `area` for the domain, `difficulty` for the level rationale, `method` for the grading approach, `limitations` for constraints and `controls` for checks performed or skipped. |
| `tasks/<ID>/public/TASK.md` | Self-contained instructions. Include only necessary participant files alongside them. |
| `tasks/<ID>/judge/README.md` | How to observe the result independently, what earns full credit, dependencies, limits and dispute handling. |
| `tasks/<ID>/judge/reference.md` | The correct result or an independent way to derive it. When using another file, change `reference` relative to `judge/` and remove the unused placeholder. |
| `tasks/<ID>/judge/cases/` | Hidden cases or review rules. For automated grading include a trusted checker and document its isolation. |
| `criteria` on the card | For each property give a `rule`, an exact `quote` from `basis_file` relative to `public/`, a `case_file` relative to `judge/`, the `expected` result, a `counterexample` and the `observation` used to check it. For binary data cite a written rule. |

Preserve line endings when copying files. After completing every task, generate a draft inventory.

```sh
python3 -IB scripts/kit.py scan ../my-set --out ../candidate-review.json
```

Review every path, file and attachment. Check the evidence, privacy, feasibility and [acceptance rules](verification.md). Compare with the previous release. After any correction, repeat the review with a new inventory file. Once approved, use `lock` to save those exact bytes as `review.json` in the new edition. Never regenerate a failed inventory automatically to make a check pass.

```sh
python3 -IB scripts/kit.py lock ../my-set ../candidate-review.json
python3 -IB scripts/kit.py audit ../my-set
python3 -IB scripts/kit.py pack ../my-set ../my-release
python3 -IB scripts/kit.py verify ../my-set ../my-release
```

On another machine, first compare the archive digest with an independent copy of the checksum list. Unpack the trusted owner archive separately. Repeat `verify` using the restored suite and the original directory of archives. Inspect a single handout. To measure participants, prepare your own [plan and journal](tools.md#study-plan).
