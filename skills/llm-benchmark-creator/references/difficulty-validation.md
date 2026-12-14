# Validate the difficulty scale

Difficulty depends on the task, available tools, participants and budget. Treat the author's initial rating as a hypothesis. Before collecting results, decide whether the comparison concerns success by the deadline, speed, cost or a combination. For a single group, compare participants on the same tasks and skip the boundary analysis.

The [canonical scale](../SKILL.md#canonical-difficulty-scale) has five adjacent pairs. In one complete pass, changing one verdict moves the success rate by 20 percentage points in the final group of five tasks and by 5 points in a group of 20. Report the counts, denominators and sensitivity to removing a single source episode. Repeating a task measures variation in answers. The number of independent sources stays the same.

## Choose participants

Start with systems the owner would actually consider using. To test the scale, look for configurations with different patterns of success. If everyone solves the easier tasks, look for an available configuration whose results vary more at those levels. Include a strong participant who solves some of the harder tasks. Choose participants before inspecting holdout answers.

The [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index) can help identify candidates. Check the date of the ranking, the configuration and the version. A global score cannot predict a cutoff for solving your task. You can include an unranked participant by giving it the same tasks. Record both requested and observed settings and flag any you could not verify.

## Testing every boundary on fresh attempts

1. Define the scope of the claim. Fresh answers to frozen tasks can support a claim about that fixed suite. To generalize to new work, reserve independent episodes. Split whole episodes before tuning the rubric, grouping or budgets.
2. Record the primary metric, expected direction, smallest useful gap, acceptable uncertainty, exclusions and number of hypotheses in advance. Keep the threshold fixed once results are available.
3. Compare **every adjacent pair** with the same participant under identical conditions on both sides. If different boundaries need different participants or budgets, document these choices per pair. Retain overlapping control tasks. Incompatible studies cannot establish a single numerical scale.
4. Shuffle the order in advance. Check whether difficulty coincides with load, client, queue or work area. Space similar tasks apart if needed. Use a fresh, independent session for every attempt.
5. Before analysis, verify the handout actually delivered, limits and original receipts. Show all assignments and missing results first. For a common estimate, freeze the intersection of graded task IDs across all selected participants and repeats. Keep that intersection fixed when excluding a participant or repeat in sensitivity checks.
6. Report success by the deadline and timing separately. Give the difference, uncertainty and number of observations for every boundary. Recheck after changing levels, tasks, rules, budgets or participants.

## What to measure

### Full solutions

For each level, report `N` assignments, `G` reliable grades and `P` full solutions. The success rate among graded attempts is `P/G`. If the other outcomes are unknown, the range over all assignments is `[P/N, (P + N − G)/N]`. A ratio with a zero denominator is undefined. Keep technical losses separate from incorrect solutions.

Measure the easier group's success rate minus the next group's rate in percentage points. For the lower bound, subtract the harder group's upper bound from the easier group's lower bound. For the upper bound, subtract the harder group's lower bound from the easier group's upper bound. Group sizes can differ. Pool numerators and denominators only for an estimate that weights each attempt equally. Specify system weights separately when comparing systems.

### Time to a stable pass

Use the same predetermined checkpoints, including the deadline. For each submission, find the first snapshot from which all remaining snapshots pass. A temporary pass followed by failure does not qualify. Even on an irregular grid, counting consecutive passes backwards from the end ranks submissions on that same grid.

Within each repeat, compare every task in the easier group with every task in the next group. Score 1 if the easier task reaches a stable pass first, ½ for a tie or two final failures, and 0 if the harder task wins. Average across pairs to get the win rate with half credit for ties. A rate above 50% favors the easier group in this sample. A single final snapshot gives no independent information about speed.

An unknown intermediate snapshot creates a range. For the lower bound, count missing snapshots as failures in the easier group and passes in the harder group. Reverse those assumptions for the upper bound. If the final snapshot is missing, leave the assignment ungraded. Also report the earliest checkpoint by which at least half the submissions have a stable pass and the number of observations. If the group never reaches that threshold, leave the time undefined.

### Unequal repeat counts

Compute metrics within each repeat first. Average those results within each system. Give systems equal weight by default. Specify other weights before the study if the goal calls for them. Report best-of-several performance separately from single-attempt performance. Show which tasks changed outcome and how much the estimate changes when you remove one repeat.

### Leave-one-source-out sensitivity

Remove one source episode at a time, including all its tasks on both sides, and recompute the metrics. Report insufficient data if either group becomes empty. Separately, omit one work area, configuration or repeat at a time. Compare tasks within each area that contains both levels. If the hypothesis depends on several factors, plan joint exclusions in advance.

To estimate uncertainty for new episodes, resample whole sources with replacement. Keep all their tasks and associated answers together. Use the same draw for both groups and all participants. Repeats, answers from the same source and task pairs are dependent. Counting pairs overstates the number of independent observations. Report the number of distinct sources on each side and the fraction of resamples that leave a group empty.

Specify a multiple-comparison adjustment for the boundaries and metrics under study. Lower percentile estimates based on a few clusters can be unreliable even after thousands of resamples. Distinguish the range due to missing snapshots, sensitivity to omitting a source and sampling uncertainty. See [Reading the report](tools.md#reading-the-report).

### Incomplete counters at shutdown

Record solution quality and client termination separately. Grade a reliable deadline snapshot under the usual rules. Flag cost counters as incomplete if they stopped updating before shutdown. A reliable cost ranking requires common units, rates and comparable complete readings. If the cost order of a pair is unknown, report both extreme outcomes. Never substitute a cost of zero for missing data.

Apply the published resource limits to the submitted program. For disputed resource failures, run a separate sensitivity analysis under favorable and unfavorable interpretations. Preserve the original grades. If the grader may have failed, follow the [diagnostic procedure](verification.md).

## Extend coverage and revise levels

Separate tasks omitted from the original plan from planned attempts lost to technical problems. For omitted tasks, take the difference between the full catalog and the original plan **without reading scores**. Check that the two sets of assignments have an empty intersection and cover the catalog together. Match versions, context, tools and deadlines. For technical losses, follow the retry policy. Report the original, additional and combined samples separately, each with its own numerators and denominators.

Investigate when everyone succeeds, everyone fails, one source reverses a comparison or the starter already does most of the work. Fix ambiguities, restore real dependencies between stages, add a meaningful case from the source, move a boundary or merge levels. Tightening the timer after seeing answers cannot validate the original scale.

Evaluate a revised grouping on held-out sessions using a criterion fixed in advance. If only the grouping changes and old answers were reserved in advance, preserve the original IDs and digests. A substantive change to a task requires new attempts. Describe the alternatives considered and the decision, including a decision to keep the original order.

## Conclusion for each boundary

Record one row per adjacent pair.

| Levels | Participants and budget | Assigned, graded and in common | Source counts | Success rates and gap | Timing and win rate | Sensitivity | Conclusion |
|---|---|---|---|---|---|---|---|
| Easier / harder | Systems and limits | Counts on both sides | Distinct episodes | Counts, rates and percentage points | Checkpoints and ties | Exclusions and ranges | Evidence and limits |

Distinguish what you observed, what independent data confirm and what remains uncertain. If metrics disagree, specify which one shows separation. State explicitly when there was no independent check. Avoid claims that any class of model will never solve a task.
