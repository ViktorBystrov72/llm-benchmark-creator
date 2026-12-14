# Offline tools

The tools use the Python 3.9+ standard library. They need no account, keys, network, particular client or model library. The owner keeps the sources and private grading results. The tools operate on files. They never manage sessions or execute participant submissions.

[Quick start](start.md) · [Use your own agent](participants.md) · [How to measure difficulty](difficulty-validation.md)

## Prepare a suite

[kit.py](../scripts/kit.py) uses a small file-based format. Use relative paths with `/` in task cards. Save text and JSON as UTF-8. The review inventory (`review.json`), plans and checksums depend on exact bytes, including line endings. Preserve the original encoding.

| Command | Purpose |
|---|---|
| `init` | Create a [blank suite](start.md#build-your-own-suite). Choose `--canonical` for the original 20/20/20/20/15/5 split or supply one or more `--level "Name=count"` options for a custom layout. |
| `scan` | Check cards for completeness, exact quotes, supporting checks, duplicates, paths and some signs of leakage. Produce a draft inventory. |
| `lock` | Recheck the reviewed inventory against the current tree and save a new inventory. Refuse to overwrite an existing one. |
| `audit` | Compare the file list and contents with the reviewed inventory. |
| `pack` | Create a new directory with an owner archive, individual handout archives and checksums. |
| `verify` | Rebuild the expected archives in memory and compare every byte, including metadata and the inventory. |
| `give` | Copy only the selected task's public files to a new directory, verify them and show the corresponding archive digest. |
| `index` | Create a private study index. Each card needs an opaque `source_id`. |

Path checks reject hidden and reserved paths, links, special files and names that collide across platforms. The scanner compares the entire contents of public files with private files and recognizes some common keys and home directory paths. It cannot decode attachments, interpret meaning, establish authorship, judge rubric coverage or determine permission to share. Review the material manually. The scanner rejects unfilled markers in both current and version 2.1 drafts. Existing tasks can use any language. An inventory checks integrity against a trusted copy. It provides no digital signature.

The tools hold files in memory and omit executable permissions and empty directories. For large data, special formats or other permission requirements, document your own packaging and verification procedure. Run the tools on a stable copy in an owner-controlled directory with no concurrent writers. Use a separate isolated environment to execute untrusted code.

## Additional practice cases

[practice.py](../scripts/practice.py) works with the [six complete examples](canonical.md). Use `prepare` to create a separate directory with modified inputs. Use `check` to compare saved JSON with the teaching example's expected result. For your own tasks, use checks that suit the format and accept all valid answers.

## Study plan

You can use [study.py](../scripts/study.py) independently of the suite builder. Run the commands below from the skill directory. Use fresh output paths for each study. Start by creating an index.

```sh
python3 -IB scripts/kit.py index ../my-set --out ../index.json
```

If you have your own format, supply a JSON object with two fields. Set `suite_sha256` to the digest of the frozen suite version and `tasks` to an array of objects with the following fields. All digests use lowercase hexadecimal SHA-256 without a prefix.

| Task field | Value |
|---|---|
| `id` | A unique string identifying the task. You can use your own naming scheme. |
| `source` | A string identifying the independent source episode. Give related tasks the same value. |
| `level` | A positive integer. Number levels consecutively starting at 1. |
| `area` | An optional work area. Include it for every task if you want comparisons by area. |
| `public_sha256` | The digest of the exact handout bytes produced by your predefined packaging procedure. |

Create `../config.json` using the [fictional example](../assets/demo/config.json) as a guide. Adapt every setting to your protocol.

- Set `purpose` to `demo` for practice, `pilot` for exploration or `confirm` for a prespecified test. Confirmation requires independent data and criteria fixed in advance. A label alone cannot establish either.
- Use `protocol` to describe the frozen rules or identify a document by its ID and digest. Record access, actual limits, grading procedure, criteria, retry policy and stopping rules. Keep this document with the owner.
- Give `systems` a nonempty list of participants. Each needs a unique string `id`, a `profile` describing the exact configuration and a positive integer `repeats`. Use the same study conditions within a plan.
- Set `marks` to a strictly increasing list of positive integer seconds from handoff. The last checkpoint is the deadline. Use one checkpoint if only the final result matters. Create separate plans for different budgets.
- Set `seed` to a nonempty string chosen in advance. The tool determines task order by hashing the seed, system ID, repeat number and task ID together.
- Optionally supply `only` as a list of task IDs to select a subset. Omit it to use the whole index.
- Optionally set `resamples` to the number of source-level resamples. Zero disables resampling. The minimum positive count is 40 times the number of boundaries, with a floor of 40. Reliable tail estimates need substantially more draws. Runtime depends on the number of tasks, systems and repeats.

```sh
python3 -IB scripts/study.py plan ../index.json ../config.json --out ../plan.json
python3 -IB scripts/study.py template ../plan.json --out ../journal.json
```

Save the original plan's digest separately before distributing any tasks. Check the assignment, version and actual handout. The plan lists every system and source. Keep it with the owner. Give the participant [one separate handout](participants.md).

If the first plan covers a subset, create a second plan for its exact complement. Keep the original index, configuration and first plan unchanged, including the file bytes. The command reads no grades. If the first plan covered everything, the command stops and explains why.

```sh
python3 -IB scripts/study.py plan ../index.json ../config.json --exclude ../plan.json --out ../additional.json
```

## Attempt journal

Fill the generated journal with verified results. Preserve `plan_sha256` and exactly one row for each `system`, `repeat` and `task` combination. Set the journal's `status` to `open` while work continues, `closed` on completion or `stopped` after cancellation. Keep interrupted studies marked as stopped when producing a report.

| Row field | How to fill it in |
|---|---|
| `end` | Use `pending` for an assignment awaiting delivery, `done` for a graded submission, `timeout` for a client deadline, `technical` for infrastructure failure and `cancelled` for cancellation. |
| `receipt_sha256` | Digest of unique primary evidence for the session or event. Leave it `null` for `pending`. The owner keeps and verifies the original evidence. |
| `public_sha256` | Verified digest of the actual handout. If delivery is unconfirmed, leave it `null` and omit the grade. |
| `submission_sha256` | Digest of the saved deadline submission. Use `null` for a missing submission. A verified empty submission can be graded under the published rubric. |
| `points` | For a graded submission, supply one outcome per checkpoint in `marks`. Use `pass` for full credit, `fail` for an incorrect result, `limit` for a verified resource violation by the solution and `unknown` for an uncertain intermediate snapshot. Without a final grade, use an empty list. |
| `reason` | A string explaining the outcome. Required for technical losses, cancellations and ungraded timeouts. |

A `timeout` can still have a grade if the deadline submission was captured. You can record a saved submission awaiting review without assigning a score. A grade requires both handout and submission digests and a unique receipt. The tool checks the structure and relationships between records. Verify the underlying receipts yourself. Count a regraded submission only once.

```sh
python3 -IB scripts/study.py report ../plan.json ../journal.json --out ../report.json
```

## Reading the report

- `assigned` and `graded` count assignments and grades. `unassigned` lists tasks outside the plan and `outside_common` lists assigned IDs missing from the intersection. `complete` refers to the plan, while `all_tasks_covered` refers to the full index. `descriptive_only` flags a pilot, demo, stopped study or incomplete data. A value of `false` does not establish statistical significance.
- For each system, `total` and `groups` include all assigned attempts. `common_total` and `common_groups` cover only tasks graded in every repeat for every participant. `changed_on_common` lists IDs whose final pass status changed across repeats.
- `success_pct` gives the success rate among graded attempts. `possible_pct` bounds the rate over all assignments, accounting for missing results. `stable_counts` gives the range of stable passes among graded attempts at each checkpoint. `half_seconds` gives the earliest possible and earliest confirmed times to reach half. Undefined values appear as `null`.
- `edges` covers each boundary on the common sample. In `estimate`, `gap_pp` measures the easier group's success rate minus the harder group's in percentage points. `earlier_pct` measures how often the easier group wins, counting half a win per tie. The interval reflects missing intermediate snapshots. With just one checkpoint there is no speed estimate. `limits_uncertain` also allows for the possibility that resource failures were successes.
- Compare `by_pass`, `by_system`, `without_pass`, `without_system`, `without_source`, `areas` and `area_balanced`. If an omission leaves a group empty, no estimate is available. When every area contains tasks from both groups, the tool also reports an equally weighted average of within-area comparisons.
- `resampling` reports requested and empty draws and lower percentile estimates from usable draws. The script uses a one-sided adjustment of `0.05 / (2 × number of boundaries)` for two metrics. It conservatively retains the adjustment for a single metric. No lower estimate is available if either group has fewer than two independent sources or there are too few usable draws. Interpretation depends on how the original episodes were sampled.

The plan specifies common study conditions. The owner verifies that the study followed them. The tools leave conclusions about each boundary to the analyst. See [Conclusion for each boundary](difficulty-validation.md#conclusion-for-each-boundary).

## Worked calculation

In the [synthetic journal](../assets/demo/synthetic.json), A has two repeats. A solves only the first task in the first repeat and both tasks in the second. The average success-rate gap is 50 percentage points. B has one repeat and solves only the first task, for a gap of 100 points. Equal system weights give an overall gap of 75 points. B receives credit for a solution saved by the time the client stopped.

One early snapshot in A's second repeat is unknown. Both a tie and a win for the first task are possible, so the combined win rate ranges from 87.5% to 100%. Each level has just one fictional source. Omitting either source leaves a group empty. This calculation illustrates the method and cannot establish a difficulty difference.
