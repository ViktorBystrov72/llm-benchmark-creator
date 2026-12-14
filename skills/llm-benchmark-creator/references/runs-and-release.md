# Run, stop and release a benchmark

## Choose the scope

| Owner's request | Scope |
|---|---|
| Select | List candidates and supporting evidence. If the owner asks to review the shortlist, wait for their choice before writing tasks. |
| Create | Design tasks, perform authorized acceptance checks and package the suite. Without participant data the levels remain expert judgments. |
| Run | Use only the agreed participants, clients, data, settings, budgets and repeats. Send only reviewed handouts to authorized recipients. |
| Audit | Inspect saved materials. State whether reading is enough or whether you would need to execute programs or collect fresh answers. |
| Stop | Stop launches and preserve the current state. A request to package existing work or update the skill gives no permission to restart. |

Plan editing, reference checks, participant attempts, private grading and reporting separately. Track processes and storage locations from the start. A run loses its blind status if a participant or its tools can see the answer key along with the handout.

## Before the first attempt

Keep a dated plan outside the participant workspace. Record its digest **before** collecting any attempts. Adapt this checklist to your format.

```text
Comparison goal, version, digests of tasks, handouts, rubric, examples and environment
Primary metric, full-credit rule, valid alternatives and dispute procedure
Assignments by configuration, repeat, task ID, source episode, level, queue and order
Model and exact settings, client, version, context, temperature, tools and each assistant's role
Deadline, snapshot schedule, call and output limits, time and memory per input, repeat count
Policies for unknown snapshots, interruptions, lost files, host changes, client errors and regrading
Development sample, held-out tasks or sessions, comparison formula and thresholds for each boundary
Shuffle procedure, seed, areas, sources and sensitivity checks
Handout recipients, isolation, spending cap, end date, stopping rules and cancellation methods
```

Check that each participant has the tools it needs. Use a neutral example to test reading, writing, attachment delivery, workspace boundaries, action format, role templates and file persistence. When switching clients, check for hidden memory, inherited prompts and instructions to follow unrelated procedures. Treat a team of cooperating agents as a separate system. Verify roles, settings and actual context against session records.

Before an authorized large study, rehearse one complete attempt per client. Include packaging, reopening a saved submission, grading, importing, comparing with an earlier study and showing missing results in the interface. Keep the rehearsal separate from the main study. Record versions and environmental limits that could affect measurement. For local runs, check available resources, free space and network access. For paid services, check rates, quotas and active limits. Leave other users' environments unchanged.

### Estimate time and cost

Estimate delivery and grading separately. Measure throughput on representative tasks from each level under the planned concurrency. Include long answers, failures and large inputs. Update the estimate using assignments left, ungraded submissions, unique snapshots awaiting processing, sustained throughput, technical retry rate and quota delays.

Add the times for sequential stages. For overlapping stages, account for the backlog and the time to finish grading the last submissions. Give a range, date and time zone. An attempt deadline limits one attempt. The full queue may take much longer. Explain changes to the estimate.

Record client fees, input and output units, cached usage and rates in force on the measurement date. Token counts alone cannot establish cost. Show known spending and unknown charges separately. Stay within the agreed cap unless the owner approves additional spending.

## One attempt

1. Verify that the handout matches the reviewed version. Provide only that handout in a clean workspace with a neutral name. Hide other sessions, history, difficulty, answers and scores. Log client startup, actual handoff and first action as separate events.
2. Use a monotonic clock to capture snapshots at the planned times. Save all permitted files and their digests as they stood at each checkpoint, including new modules. Log the client stop time separately. If a write was in progress and you cannot verify the snapshot, mark it missing. Never backdate a later version.
3. Preserve the final submission unchanged. Work on a copy in the owner's environment. Reuse a grade for identical bytes only when grading is demonstrably deterministic and the task, inputs, rubric, isolation and limits match. Independent sessions still count as distinct observations. Bypass the cache when testing reproducibility.
4. Record **client state**, **submission**, **verdict** and **evidence** separately. For example, a client may time out after saving a complete solution. If the deadline snapshot and its digest are reliable and the solution satisfies every requirement, record a pass with a timeout. A technical interruption before handoff says nothing about solution quality.
5. Store primary evidence separately from calculations. To resolve a dispute, retain the input, original answer, first discrepancy with its exact path, types and values, the public rule, independent observations and correction history. A diagnostic run on a modified copy cannot by itself change the grade.

Keep the full record with the owner. Include actual deadlines and settings, handoff evidence, snapshots, stop reasons, complete and incomplete counters, decisions on each criterion, technical events and reasons for retries. In the [attempt journal](tools.md#attempt-journal), include only the fields needed for analysis and digests that identify the evidence.

Snapshot values `pass` and `fail` describe the solution, `unknown` marks an uncertain checkpoint and `limit` records a confirmed resource violation by the program. Give measurement failures a separate status and reason. A client timeout, untouched starter, missing submission, output limit, exhausted memory and environment failure each need specific evidence. A process exit code alone cannot establish that memory ran out. An unresolved technical outcome gives no basis for recording a loss or a cost of zero.

## Check boundaries

Define in advance what makes one group harder than another. Effort and eventual success may lead to different conclusions. Use matching conditions on both sides of every boundary. For multiple systems, show each system's results, the IDs in common and missing counts for each comparison. Two examples may suffice to test connectivity. Any difficulty claim still needs an estimate of uncertainty.

- **Full solutions.** Count full solutions by the deadline, reliable grades and assignments in each group. Show missing outcomes. With 6 passes, 2 failures and 2 technical losses out of 10 assignments, the measured rate is 6/8 and the possible range over all assignments is 6/10 to 8/10. Apply the planned weighting to repeats. Show variation across attempts.
- **Effort.** Find the earliest snapshot from which all remaining snapshots pass. Ignore earlier temporary successes. Within a configuration and repeat, compare every cross-group task pair. Give 1 for an earlier stable pass in the easier group, ½ for a tie or two final failures and 0 for an earlier stable pass in the harder group. Divide the sum by the number of pairs. Unknown snapshots give an interval. Calculate deadline success separately.
- **Uncertainty.** One episode may produce several tasks. Resample whole sources. Omit one source, area, configuration or repeat at a time, plus important combinations. Check what remains in each group after every omission. Report any adjustment for multiple tests. Distinguish the observed win rate on fixed tasks from a claim about new work.
- **Sensitivity.** Report unchanged submissions, resource failures, delivery order, load and costs with incomplete counters. Check whether the easier group still has an advantage under the most favorable interpretation of disputed failures for the harder group. Name any assumptions that change the conclusion.
- **Repeats and selection.** Average planned repeats within each system first, then apply the declared system weights. Three repeats do not automatically give a system three times the weight. Corrections, regrouping or budget changes based on results require a separate plan and fresh observations. To generalize to new tasks, test independent episodes as well.

For a full scale, prepare a table with columns for the boundary, participant and budget, assignments and grades, passes on both sides, effort and its range, effect of one source, sensitivity to limits and conclusion. Count the boundaries supported by both metrics together. Preserve unanimous success or failure. Keep the thresholds fixed after inspecting results. See [calculations and reversed comparisons](difficulty-validation.md).

## When the owner stops a study

1. Stop assigning work, disable your retries and restart timers, and stop opening new sessions. If the request covers **all** models, check every queue, client, role and child process belonging to the study.
2. Use the process register to verify IDs, start times, parents, commands and directories. Cancel through the supported interface. Check child processes, remote queues and containers for remaining activity. Never terminate processes by program name alone. Leave shared services and other people's work untouched.
3. Verify that the study's queues have no active workers or automatic restarts, that no new assignments appear and that another queue has not taken over the work. Report any remote cancellations you could not confirm. Shut down only authorized, dedicated temporary resources created for the study.
4. Record the time, completed grades, saved but ungraded submissions, interrupted sessions, assignments never delivered and technical events. Keep actual files separate from the plan. These counts may describe different units and may overlap. An interruption does not imply an empty answer.
5. If a confirmatory study stops without a predefined early stopping rule, exclude the entire study from confirmatory calculations. Report its status separately if useful. After a stop request, leave pending submissions ungraded and skip any participant trials during packaging. When asked to deliver existing materials, use earlier results and static checks only.
6. Resume only on a new request. For a routine technical restart within an authorized study, check client versions, digests, limits and remaining assignments. If a submission already exists, retry only grading when permitted. Preserve all previous attempts.

## Prepare a release

- Preserve the original source. Build in a new directory. List versions of handouts, checks, references, environment, clients and reports. Record the scored suite digest and full archive digest separately. Updating a report can leave the tasks unchanged.
- Keep the catalog, source and revision maps, preparation and grading commands, self-checks, dependencies, primary results, registered plans and limitations with the owner. Store raw logs and secrets separately. Build each participant package from an explicit list of paths and digests for one task. Keep the full suite private.
- Check for missing, extra or duplicate paths, links, special files, case and normalization collisions, embedded content and leaks. Inspect unfamiliar archives before extraction. Use an empty directory to verify contents, integrity and documented commands. Fix file order and timestamps, then compare two builds. For authenticity, check a signature or a digest received through an independent trusted channel.
- When authorized to test the full workflow, take one task from handoff through grading and import using the owner's actual interface. Test extra files, missing results and incompatible versions. Clear stale imported values from every view when switching participants. For a static build, state which checks were performed earlier and which were skipped in this build.
- Report suite size, source count, static integrity, control outcomes, graded and unfinished studies, disputed limits, evidence for each boundary, client compatibility and reproduction steps separately. Link every reported number to its supporting record. Fresh generations may produce different answers.
