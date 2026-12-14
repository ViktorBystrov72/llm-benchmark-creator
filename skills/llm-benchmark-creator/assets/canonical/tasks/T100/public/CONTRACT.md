# Diagnosing a failure when client settings are hidden

## 1. Diagnostic goal

If a data directory contains `contract.json` it also contains `clients.json`. After the two regular checks, `run.py` calls `diagnose(before, after, forms, breaking, cfg, script)` from `src/contract.py`. The first four arguments are the same as for `assess`, followed by the contents of `clients.json` and `contract.json`. Store the returned object in `contract` and preserve all existing fields.

Diagnosis starts with one **original** SDK build. Only the visible part defined in [CLIENTS.md](CLIENTS.md) is known. Any full bit string with that visible part and a true `valid` condition could be the actual build. The same full bit string remains in effect throughout the diagnostic path.

Identify the build's effect code from `clients.segments`. Use its original settings, `entry` and every distinct value the client can use to reproduce each violation, including values outside `suites`. The empty string is also a code. Builds with the same code need no further distinction.

## 2. Available actions

The file `contract.json` has three fields. The string `start` specifies the initial stage, `actions` lists commands and `samples` lists report queries. Indices in every list start at zero.

| Command field | Meaning |
|---|---|
| `from` | Stage where this call is allowed |
| `cost` | Positive integer cost of one complete call |
| `when` | Index of a condition in `circuit` that must hold in the original build |
| `legs` | One or two message operations in order |
| `relation` | Relationship between messages as defined in section 3 |
| `labels` | Observable string labels from section 3, with repetitions allowed |
| `next` | Object mapping each distinct label in `labels` to the next stage |

Each entry of `legs` contains a `direction` ID as defined in [FORMAT.md](FORMAT.md). This can include common operations outside `breaking`. The arrays `send` and `read` list the allowed SDK root modes for writing and reading respectively. An empty array permits none. The `entry` rule does not apply to diagnostic calls.

The `set` field of a leg contains pairs `[feature index, condition index]`. Each feature index occurs at most once in this list. Evaluate all those conditions on the **original** settings. In a separate copy of the build, assign their results to the specified features simultaneously. Leave all other features unchanged. Recompute every condition for this temporary build, including `valid`. Changes carry over to neither another leg nor the next call. If the original `when` condition is false or any temporary build is invalid, the command is unavailable for this original bit string.

## 3. Possible responses

For each leg consider every finite value from `wire.json` that passes the source schema and can be encoded by at least one `send` mode under the temporary settings for that leg. Use the `rules` described in [CLIENTS.md](CLIENTS.md). For a request, the source uses the before document and the receiver uses the after document. For a response, the source uses the after document and the receiver uses the before document.

Assign exactly one status to each such value.

- **0** means the receiver's schema rejects the value.
- **1** means the receiver's schema accepts it but none of the `read` modes can encode this exact value in the same temporary build.
- **2** means the receiver's schema accepts it and at least one `read` mode can encode it.

The relation `one` denotes a single leg. Its status indexes a list of three labels.

For two legs, `same` permits only pairs of structurally equal values and `different` permits only structurally unequal values. Compare the entire trees as defined in [FORMAT.md](FORMAT.md). Repeated rules and alternative derivations of the same value do not create additional values. Boolean `false` differs from integer `0`. For statuses `a` and `b` in leg order, use index `3*a + b` in the nine-element label list.

The possible responses of a command for an original bit string are the set of labels produced at least once. Equal labels are indistinguishable. A command without any permitted value or pair is unavailable for that bit string. The operator sees only the label. The value, status and availability for a particular build remain hidden.

## 4. Strategy cost

For each visible bit string, independently construct a finite decision tree. Start at stage `start`. Each node tracks the current stage and the remaining possible original builds.

1. If all remaining builds give the same code, create a leaf with that code.
2. Otherwise select one command for the current stage that is available to **every** remaining build. Create exactly one branch per label possible for at least one of them.
3. On observing a label, keep all previously possible builds that can produce it and move to `next[label]`. On each call the environment can return any possible label for the actual build. Earlier message choices do not constrain it.

You may repeat commands and revisit stages. The tree must reach the correct code for every permissible sequence of observations. If no such finite tree exists, diagnosis is impossible for this visible bit string.

First minimize the **maximum sum of costs along any root-to-leaf path**. Among those trees, minimize the total number of calls in the entire tree **before compression**. Count every occurrence of an internal node once. Leaves contribute no calls. A more expensive strategy on a short branch is allowed if it preserves the overall cost bound. A single leaf scores zero on both measures.

## 5. Ordering optimal trees

For a fixed visible bit string, compare trees by the numeric index of the root command. Identical commands at different list positions are distinct. For equal indices, compare the lists of child trees lexicographically using the same rules recursively. Order children by ascending label in Unicode code point order, with a prefix before its extensions. The same command after the same history has the same branches. When the code is known the unique tree is a single leaf.

Trees equal under these rules form one variant. Variants are zero-indexed. Use the true variant count for rank lookups regardless of the modulus in the report.

## 6. The contract field

Return an object with exactly two fields, `groups` and `nodes`. If no original builds are permitted, both arrays are empty.

Group every visible bit string that has at least one permitted completion by its score pair `(cost, calls)`. Order groups by increasing cost, then by increasing call count, comparing both as **numbers**. Combine all impossible cases into a single final group. Omit empty groups.

| Group field | Contents |
|---|---|
| `cost` | Minimum worst-case cost as an integer |
| `calls` | Minimum number of calls at that cost as a decimal string |
| `visible` | Number of distinct visible bit strings in the group as a decimal string |
| `builds` | Total number of permitted full original builds for those bit strings as a decimal string |
| `variants` | Sum of the counts of optimal trees across visible bit strings in the group, as an integer modulo 1,000,000,007 |
| `sample` | Results of all queries in the order given in `contract.json` |

For the impossible group, both `cost` and `calls` are null and `variants` is 0. Decimal strings in the response have no sign or unnecessary leading zeros.

Each `samples` entry is a pair `[i, j]` of nonnegative indices written as decimal strings. Choose the visible bit string at index i in lexicographic order **within this group**. If it does not exist, return null for the entire `sample` entry. Otherwise return an object with these fields.

- `public` gives the selected visible bit string, which may be empty.
- `variants` gives the count of optimal trees for that particular bit string, modulo the same number, or 0 if impossible.
- `tree` gives the root ID of the tree at index j for that bit string, or null if no such tree exists.

Share `contract.nodes` across all groups and requests. Keep it separate from the main probe table `nodes`. Traverse groups and their `sample` entries in order, skipping absent trees. For each call visit children in the label order defined in section 5 before visiting the parent. On first completing a subtree, append a row with the next ID starting at zero.

- A leaf is `[-1, "code"]`.
- A call is `[command index, [["label", child ID], ...]]` with pairs in traversal order.

Structurally identical subtrees share one ID and one row. Compare leaves by code and calls by command index, labels and corresponding children. Include no extra rows.

## 7. Example and limits

Run `python3 run.py example-contract`. See [the complete output](example-contract-expected.json). Feature 1 is visible. Hidden feature 0 determines the code. Both commands identify that code in a single call. Command 0 always costs two units and is always available. Command 1 costs one unit and is available only when the visible bit is 1.

The first group therefore contains string `"1"` with root 2. The second contains `"0"` with root 3. Both share leaves 0 and 1. Each group has one visible client and one optimal tree. Query `["0","1"]` returns an object with `tree: null`. Query `["1","0"]` returns null for the entire entry.

The limits in [FORMAT.md](FORMAT.md) and [CLIENTS.md](CLIENTS.md) still apply. A case contains up to 64 commands, 25 stages and 8 queries with indices of 1 to 80 digits. Each command costs at most 100. When diagnosis is possible, the minimum worst-case cost is at most 180. The response contains at most 8,000 distinct rows in `contract.nodes`. The uncompressed call count may exceed 32 bits.

For each original build, combine its original effect code with its sets of possible responses for all commands, using the empty set for an unavailable command. An input has at most 128 distinct combinations. For a visible bit string, consider all combinations among its permitted completions. At the start of diagnosis there are at most 128 different sets of combinations. Tracking only the stage and the remaining set of combinations gives at most 3,000 different states across all visible bit strings and all allowed command choices up to identification of the code.
