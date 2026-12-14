# Two collectors and their captures

`plan.json` contains strictly increasing `ticks` in milliseconds, an integer `maxMs` and an array `targets`. Each target represents a SparkApplication or Spark Connect instance and has a unique `uid`, a boolean `enabled`, integer `first` and `last` (inclusive zero-based tick indices) and a `generations` map.

An enabled target requires two endpoints at every tick in its range. Use the role `driver` for `/metrics/prometheus` and `executors` for `/metrics/executors/prometheus`. Allow one optional trailing slash. For each role, `generations[role]` is an array of `[first index, client session generation]` pairs ordered by index. Use the last pair whose index is at most the current index. An empty array means no session and an expected generation of null. Other arrays begin no later than `first`. The entries are numbers without any authentication material.

## Attempts

Each line of `attempts.jsonl` is a JSON object. Rows may appear in any order. A row contains `uid`, `path`, `tick` (an actual value from `ticks` or an unrelated time), `replica`, an integer `attempt`, `generation`, a numeric `status`, `samples` and `file`.

Keep only enabled targets, exact ticks in their active ranges and recognized paths. For each combination of UID, role, tick index and replica, select the largest attempt number **before** checking status or content. Identical copies of the same attempt are allowed. Different responses for the same combination have different attempt numbers.

A valid attempt has the expected generation, HTTP 200 and a valid exposition with a positive number of measurement lines equal to `samples`. The `file` field gives a relative path to a UTF-8 file, compressed with gzip if its name ends in `.gz`. Missing or unreadable files invalidate only their own attempts.

Assign one state per required tick and path.

- `missing` means there are no matching records.
- `invalid` means there are records but no replica has a valid final attempt.
- `conflict` means valid replicas disagree on their sets of histograms or values.
- `ok` covers all remaining cases. A single valid replica is enough.

Compare parsed histograms. Line order, auxiliary lines, numeric notation and file size do not affect equality.

## Text format

Use the following subset of Prometheus text exposition. Strip surrounding spaces and tabs. Ignore blank lines and lines beginning with `#`. Every other line contains a name, optionally followed immediately by labels in braces, a whitespace separator and a number. A timestamp may follow another separator. Separators consist of one or more spaces or tabs. A timestamp is a nonnegative decimal integer and must equal `tick`.

Supported names are `spark_task_ms_bucket`, `spark_task_ms_count`, `spark_task_ms_sum` and the auxiliary `spark_up`. The auxiliary metric has no labels, may appear at most once per file and has value 0 or 1. It contributes to `samples` and is excluded from histogram comparisons.

Measurement values must be finite nonnegative **integers** in decimal notation. A decimal point and exponent are allowed. The exact grammar is `[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?`. Inputs have at most 24 significant digits and an absolute exponent of at most 24. Preserve exact precision.

Labels have the form `name="text"`. Names match `[A-Za-z_][A-Za-z_0-9]*`. Separate entries with commas. One trailing comma is allowed. Spaces and tabs may surround commas and equals signs. Quoted text may contain commas, spaces and braces. The only escapes are `\\`, `\"` and `\n` for a backslash, a double quote and a newline. A duplicate label name is an error.

Every histogram line needs nonempty `uid` and `worker` labels. The UID must match the target. An optional `replica` must match the requesting replica. The `le` label is required on bucket lines and forbidden elsewhere. It holds a decimal integer boundary from 0 through `maxMs - 1` or exactly `+Inf`. Other labels are allowed. Remove `replica` and `le` and use the **entire remaining map** as the series identity within a UID and role.

Each file must contain at least one complete histogram. Each series needs exactly one `count` line and one `sum` line in total, plus one `bucket` line for each boundary present. The boundaries may vary. The required `+Inf` cumulative count must equal `count`. Cumulative counts must be nondecreasing as boundaries increase. Measurements are integer milliseconds from 0 through `maxMs` inclusive. Each `le` boundary is inclusive. Treat `+Inf` as ending at `maxMs`. Differences between cumulative counts give the exact sizes of disjoint buckets. Integer measurements in those buckets must be able to attain the specified `sum`. A single violation invalidates the entire file.

## Intervals and p95

Consider only adjacent ticks of a target and role where both states are `ok`. Process every series key in the union of the two samples.

- If the series is missing on one side or the boundaries differ, count one `broken` interval. Never bridge a gap, a disappearing series or a boundary change.
- If any cumulative counter, including `sum`, decreases, count one reset of the entire histogram. Use the complete second sample as the contribution and increment `resets` once.
- Otherwise, subtract the first sample's cumulative counts, `count` and `sum` from the second sample. If the difference violates the same histogram rules, increment `broken` once. Do not classify a contradiction as a reset.
- Every valid difference or whole sample after a reset contributes one to `windows`, even with count zero. If either tick is not `ok`, leave all interval counters unchanged for that transition.

Sum the counts and sums of accepted intervals into `observations` and `totalMs`. With zero observations, return null for `p95`. Otherwise its one-based rank in the sorted union of all accepted measurements is `ceil(95 × observations / 100)`. Return the **smallest and largest attainable values** at that rank as a pair. Respect each interval's bucket sizes and exact sum separately. Do not interpolate or aggregate previously computed percentiles.

## Report for a known schedule

Return an object with fields `coverage`, `streams` and `overall`. Include one `[uid, role, index, state]` entry in `coverage` per required tick. Include one `[uid, role, summary]` entry in `streams` per enabled path, even without any accepted intervals. Sort both arrays lexicographically by their leading fields, using numeric order for the tick index. The `overall` summary combines all enabled paths. Each summary contains `windows`, `resets`, `broken`, `observations`, `totalMs` and `p95`.

A case contains up to 3,000 final attempts, 12 MiB of uncompressed data and 120,000 buckets in total. The range of `maxMs` is 1 through 10⁹. Bucket counts can exceed 2⁵³. Enumerating individual measurements is infeasible.

## Recovering the schedule

Use the preceding report when `plan.json` has no `replay` field. Otherwise `replay` is a nonempty array of phases in fixed order. Use one schedule shared by all roles and targets. Each phase occupies a positive integer number of consecutive ticks. The phases cover **all ticks** without gaps or overlap, including times with no active targets.

Each phase has inclusive limits `from` and `to` on its first tick index and inclusive limits `min` and `max` on its duration in ticks. All indices start at zero. The `starts` vector lists each phase's start index. The first entry is always 0 and the last phase ends on the final tick. Identical start vectors denote one schedule.

In replay mode the first entry of each `generations[role]` pair is a zero-based **phase number**. A nonempty array starts at phase 0 and the phase numbers strictly increase. Use the last pair at or before the current phase. The generation can be an integer or null and may repeat. An empty array still means null everywhere. All other validation rules remain in force. In particular, choose each replica's last attempt before checking its generation. If time, path and UID match but no final attempt has the right generation, the state is `invalid`. If there are no attempts it stays `missing`.

Consecutive ticks remain adjacent across phase boundaries. Apply the ordinary interval rules when the last tick of one phase and the first tick of the next are both `ok` for a path. A phase change alone does not cause a reset.

### Schedule quality

Maximize the following three integers **lexicographically**, in this order.

1. The number of ticks with at least one required collection point and all required points in state `ok`.
2. The total number of `ok` entries in `coverage`.
3. The total number of `windows`, including valid intervals with zero count.

There are no further quality criteria. Observation counts and latency values do not enter the selection.

### Report for a recovered schedule

If no schedule satisfies the phase limits, return exactly `{"status":"impossible"}`. Lack of usable samples alone does not rule out a schedule. Otherwise return these eight fields.

- `status` is `ok`.
- `quality` is the best three-integer vector.
- `count` is the number of optimal schedules modulo 1,000,000,007. Distinct start vectors count separately even when their reports are identical.
- `starts` is the lexicographically smallest optimal start vector.
- `report` is the full ordinary report `{coverage, streams, overall}` for that single schedule.
- `support` is an array indexed by phase. Include every start index that occurs for that phase in at least one optimal schedule. Compress the indices into sorted maximal contiguous ranges with inclusive endpoints. For example, 1, 2 and 4 become `[[1,2],[4,4]]`. Consider all optimal schedules regardless of the residue in `count`.
- `observations` is the pair of minimum and maximum `overall.observations` over all optimal schedules.
- `p95` is the smallest attainable lower bound and largest attainable upper bound of `overall.p95` over all optimal schedules with at least one observation. Return null if there are none. Use each schedule's own observation count and rank. Each endpoint must be attainable under a complete schedule and compatible histograms. The two endpoints may come from different schedules.

In the published example the second phase can begin at index 1, 2 or 3 with quality `[4,8,6]`. Thus `starts` is `[0,1]` and `support` is `[[[0,0]],[[1,3]]]`. All three schedules have seven observations and an exact p95 of 3.

Replay cases contain up to 1,450 ticks and 40 phases. Their product is at most 52,000. There are at most 5,000 required target, role and tick combinations. The number of schedules can exceed 10⁵⁰. The exposition and histogram limits still apply.
