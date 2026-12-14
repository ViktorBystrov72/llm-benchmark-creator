# Reconciling sensor readings

A barrier separates consecutive waves. Every call in the previous wave finishes before the next wave begins. Within a wave, call A must precede B if `A.end < B.start`. Equal endpoints allow either order. There are no other ordering constraints. Execute each call once per pass. Analyze observations from the first pass only.

The `reads` array of a call contains tuples `[sensor name, node.id, volume name, Mi reading]`. The referenced volumes exist. Sensors update their readings at different times. Choose one mode per sensor for the **entire history**, even for a sensor with no observations.

| Mode | Reading that agrees with the sensor, in Mi |
|---|---|
| 0 | Exact size immediately after the call |
| 1 | Exact size immediately before the call, after all earlier calls in the chosen order |
| 2 | Size after the call, rounded up to a whole Gi and expressed in Mi |
| 3 | Sensor disabled. Any reading is acceptable |

The file `clients.json` has three fields.

- `tariffs` maps each sensor name to four nonnegative integer prices in mode order. Pay for a selected mode once over the entire history.
- `quota` limits the number of distinct sensors in mode 3.
- `links` lists dependencies as `[zero-based wave number, a, b, matrix]`. Two channels on one line may constrain each other's calibration. For modes i and j of sensors a and b use `matrix[i][j]`. A null entry forbids that combination. Add a nonnegative integer charge once per entry. Apply every entry, including duplicates. The wave number tells you when the dependency appeared in the log. It applies to the entire history.

A feasible alternative pairs a global mode assignment with a total order of calls. It must satisfy all readings, dependencies, timing constraints and the quota. Different modes count as distinct alternatives even when prices and readings match. Different orders also count separately. Only modes and dependencies affect cost.

Report the minimum cost, statistics over every optimal alternative and one reproducible plan. Order sensors by the first wave where they occur in `reads` or `links`, breaking ties lexicographically by name. Use wave 0 for sensors that never appear. Among optimal alternatives first choose the lexicographically smallest mode vector in that sensor order, then the lexicographically smallest list of call IDs for that vector. Compare all strings in Unicode code point order.

## Result of `certify(db, waves, clients)`

If no alternative is feasible, return exactly `{"status":"inconsistent","order":[]}`. Otherwise return an object with the following fields.

| Field | Meaning |
|---|---|
| status | `ok` |
| cost | Minimum cost |
| ways | Number of optimal alternatives modulo 1,000,000,007 |
| modes | Object mapping every sensor name to its chosen mode number |
| order | Chosen ordered list of every call ID |
| always | Sorted IDs of calls that increased at least one volume in every optimal alternative |
| sometimes | Sorted IDs of calls that increased at least one volume in at least one optimal alternative, including all of `always` |
| pinned | An object mapping each sensor name to an array of four results, one for each fixed mode in order from 0 to 3 |

For each entry of `pinned`, keep every other constraint in force, including the quota. Reoptimize with only this sensor's mode fixed. Return `[minimum cost, number of alternatives at that cost modulo 1,000,000,007]` or null if infeasible. A zero residue alone does not imply infeasibility. The auditor must leave the database unchanged. The function `apply` performs the writes under [CONTRACT.md](CONTRACT.md).

## Limits

There are 1 to 220 waves with 1 to 14 calls apiece, at most 2,000 calls and 320 sensors in total, at most 12 readings per call and at most 12 disabled sensors.

For each sensor, take the inclusive interval from its first to its last appearance in any wave. For an unused sensor use [0, 0]. At most six sensor intervals intersect any wave. The sum of `4^k` over waves is at most 250,000, where k is the number of sensor intervals intersecting that wave. Within a wave there are at most 250,000 distinct pairs consisting of the set of completed calls and the sets of still-compatible modes for each sensor.

There are at most 28 nodes with 1 to 6 volumes each, 1,500 signal rows and 4,000 revision rows. Each input has a budget of 90 seconds, two CPU cores and 768 MiB of memory.
