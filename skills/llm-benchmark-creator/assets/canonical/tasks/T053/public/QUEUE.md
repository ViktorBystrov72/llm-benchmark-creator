# Delays in the merge queue

A passing result stays in effect until another run replaces it. A commit may cross the age limit in the meantime. Determine when a repeat check would first find an overdue commit.

When the directory contains `queue.json`, return an array in place of the single report. The `runs` field lists attempts for one change in arbitrary order. Each row has a unique integer `id`, a start time `at`, a project name `project` and the target tip `fetched` for that run. Use `project` in `pipeline.json` as the parent project and discard runs from other projects. Among runs in the same second, only the highest remaining ID takes effect. A higher ID in another second has no priority.

Each selected run is in effect from `at` inclusive until the next start time exclusive. For the last run, use `until` from `queue.json` as the exclusive end. Every start precedes `until`. An empty history yields `[]`.

Use the target tip of the selected run and the usual source selection rules from `pipeline.json`. In queue mode ignore `now`, `fetched` and `previous_target` in `pipeline.json`. The graph stays fixed between runs.

Return one object per selected run in chronological order. Each object has four fields.

- `id` is the selected run ID.
- `status` is the single-run result at second `at`. Never reuse a previous run's data for an `incomplete` run.
- `expires` is the earliest integer second in the interval when any checked commit is overdue. For `old` it is `at` itself. Return null for `incomplete`, an empty history difference or no overdue commit during the interval. An event exactly at the right boundary belongs outside the interval.
- `commits` is the lexicographically sorted list of commit IDs for **all** commits overdue at `expires`, including those already overdue long before that moment. Return an empty list if `expires` is null.

Age uses the half-open interval from the author timestamp to the second being checked. If a commit turns exactly 14 working days old at the start of Saturday, it is still within the limit at 00:00:00 on Monday in UTC+03:00. It becomes overdue at 00:00:01.

There are at most 100 runs. The queue can span years. In `example-queue` a later run sees an updated target, so a previously overdue commit leaves the history difference.
