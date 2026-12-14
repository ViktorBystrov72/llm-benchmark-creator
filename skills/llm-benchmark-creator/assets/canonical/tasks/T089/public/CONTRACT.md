# Observing volume growth

The auditor first determines which sensor readings conflict with the history. The operator then replays the selected order in the database. Calls can be serialized. Sensor records arrive after their corresponding transaction and before the next transaction in that order. Call start and end times constrain **only** the order.

## Snapshot

`python3 run.py <directory>` uses a private copy of `storage.db`, the calibration rules in `clients.json` described in [METERS.md](METERS.md) and `history.jsonl`. Each JSON line represents one wave of calls. Barriers separate waves. Preserve their order.

| SQLite table | Columns in order |
|---|---|
| node | id TEXT PRIMARY KEY, cluster TEXT, pod TEXT, replicas INTEGER, meta TEXT, volumes TEXT |
| signal | id INTEGER PRIMARY KEY, cluster TEXT, pod TEXT, status TEXT, volume TEXT, to_gib TEXT, at INTEGER |

Several node groups can share a `cluster` and `pod` pair. The `volumes` column holds a JSON map from volume names to objects. Each object has a required `storage` field and may have additional fields. Initial sizes are positive integers followed by Mi, Gi or Ti. Preserve fractional parts during conversion. One Gi equals 1,024 Mi and one Ti equals 1,024 Gi. Initial sizes are whole numbers of Mi.

Only `volumes` may change. The `signal` table may be absent. An optional table `revision(event INTEGER, version INTEGER, patch TEXT)` can contain corrections. Corrections leave the original database unchanged. Reconstruct the logical snapshot for each `pump` call separately.

An event starts at version 0. Consider only its corrections from version 1 through the call's `revision` inclusive, defaulting to 0 when absent. Apply consecutive versions from 1 until the first gap or conflict. Exclude that version and all later versions. Identical JSON objects at the same version count as one correction regardless of key order. Distinct objects at the same version conflict.

Each `patch` is a JSON object that replaces only the specified fields, except `id`. It can change `hidden`, which initially equals false. After reconstruction, skip any event with `hidden=true`. Ignore corrections to nonexistent events. Reconstruct before filtering on status, cluster, time or data and before applying `limit`. The fields `at`, `limit`, `until` and `revision` are nonnegative integers. Fields `pod` and `volume` may be empty and `to_gib` may be null.

## One transaction

Each call is an object with a unique string `id`, integer `start` and `end` with `start ≤ end`, `reads` and `op`. The possible operations follow.

### pump

Select up to `limit` events in `signal` for the requested `cluster` with `at ≤ until`. Before applying the limit, keep only statuses `requested`, `completed` and `stuck` and require nonempty `pod` and `volume` and a valid `to_gib`.

A valid value is a strictly positive decimal string matching `[0-9]+(?:\.[0-9]+)?` without whitespace. Values are at most 10⁹ Gi with up to 40 digits after the decimal point. Ignore invalid rows. Sort by descending `at` and then ascending `id`. Check for the existence of groups and volumes **after** applying the limit.

For every group with the given cluster and pod that already has the specified volume, round the target up to a whole Gi and increase storage only if that target exceeds the current size. An absent `signal` table makes this call a no-op.

### manual

The operator supplies an existing `node` and a `changes` object mapping volume names to new sizes in the initial storage format. Apply increases to existing volumes only. Ignore the stale `old` snapshot. Do not round sizes to Gi for this operation.

### observe

Leave the database unchanged.

### Writes

Combine requests within a call by taking the maximum for each component. Write changed groups in ascending `node.id` order with exactly one UPDATE per changed group, modifying only the `volumes` column. Express changed sizes in whole Mi followed by the suffix Mi. Preserve all other fields and the original representation of every untouched size.

The client in `run.py` owns the write transaction. The function `apply(db, call)` must preserve the database schema and leave transaction boundaries to the client. Replaying the entire history a second time must produce no writes.

## Ordering and readings

See [METERS.md](METERS.md) for ordering constraints and the certificate fields.
