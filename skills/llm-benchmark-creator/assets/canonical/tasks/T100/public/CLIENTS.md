# Which clients does an SDK release affect?

The optional file `clients.json` describes SDK builds used by downstream products. Two clients with identical visible settings may have different internal codecs. For each build the operator needs to know which violations it can reproduce and which can be distinguished from the visible configuration.

When the file is present the runner also calls `assess(before, after, forms, breaking, config)` from `src/clients.py`. The inputs are the same two recovered documents, the constructor list, the ordered `breaking` list from the main report and the contents of `clients.json`. Add the result as `clients` in the main report. The contents of `clients.json` leave `suites`, `removed`, `breaking` and all other existing fields unchanged. There are no unknown operations, additions to the SDK value language or schema simplifications here.

When `contract.json` is present, the same modes and conditions also govern [diagnostic calls](CONTRACT.md). Temporary settings in those calls have no effect on `assess`.

## Builds and fields

`features` is an array of distinct feature names. Represent a build by a bit string of exactly that length, left to right in feature order. A bit of 0 disables a feature and 1 enables it. The field `public` lists visible feature indices in ascending order. All indices are zero-based. Sort full builds and their visible parts lexicographically with 0 before 1.

`circuit` is a list of boolean conditions. References to other conditions in the circuit always point to lower indices. In a `flag` entry the index refers to `features`. Each entry takes one of these forms.

- `["flag",i]` gives the value of feature i. The entries `["const",true]` and `["const",false]` are constants.
- `["not",a]` negates condition a.
- `["and",a,b]`, `["or",a,b]` and `["xor",a,b]` give conjunction, disjunction and exclusive OR of two conditions.
- `["if",a,b,c]` gives b when a is true, otherwise c.

The field `valid` is the index of the condition that permits a build. Only permitted builds participate. The `samples` array holds indices as unsigned decimal strings.

## Client codecs

`modes` lists distinct mode names. Each entry of `rules` has the form `[mode, constructor index, list of child modes, condition index]`. The number of child modes equals the arity of the constructor.

For a **fixed build** and each finite value, determine the set of modes that can encode it. A mode belongs to the set if at least one rule for this mode and root constructor has a true condition and the specified child mode at each position can encode the matching child value. The same rule may be used repeatedly. Different rules may explain the same value. Modes may refer to each other recursively. Only finite values count.

`entry` maps direction IDs from `breaking` to arrays of allowed root modes. An absent key allows every mode. An empty array allows none. A client can reproduce a violation if one or more allowed root modes can encode a witness as defined in [FORMAT.md](FORMAT.md). Check `uniqueItems`, `unevaluatedItems` and all other constraints against the full value, independently of its derivation.

A build's **effect code** is a string in `breaking` order. Write 0 when the build has no witness for that direction, 1 for exactly one **distinct value** and 2 for two or more. Consider the entire value language, including values outside minimum suites and the results requested in `ranks.json`. Different directions may use different witnesses. Empty `breaking` gives the empty string.

## Result

Return an object containing exactly three arrays. Report exact counts as decimal strings.

1. `segments` contains one object per observed effect code in ascending code order. Include `code`, `builds` (the number of builds) and `sample`. The `sample` array has one entry per index in `samples`, in request order. Each entry is the build string at that index **within this group**, or null if out of range.
2. `visible` groups visible configurations. For each observed visible bit string, take the set of effect codes of its permitted completions. Group strings with the same set. Each entry `{"codes":[...],"clients":"...","first":"..."}` gives the sorted distinct codes, the number of distinct visible strings in the group and the first such string. Sort entries lexicographically by the list of codes, with a shorter prefix before its extensions. A client without visible features is represented by the empty string.
3. `switches` has one list per feature in the order of **all** features. Entries have the form `{"off":"...","on":"...","pairs":"...","first":"..."}`. Consider pairs of permitted full builds differing only at this feature, disabled in the first and enabled in the second. When their codes differ, count pairs by `(off, on)` code pair and record the first full build with the feature off among those pairs. Sort the list lexicographically by `(off, on)`. Omit zero counts. An unobserved transition gives an empty list for that feature.

If there are no builds, `segments` and `visible` are empty. The `switches` array still has one list per feature. See [the input](example/) and [the complete output](example-expected.json).

## Additional limits

There are up to 126 features, 10,000 conditions, 12 modes, 480 rules and 8 requested indices of up to 80 digits each. There are at most 20 distinct effect codes, 60 groups of visible configurations and 2,500 transition entries in total.

Across all permitted builds there are at most 480 distinct pairs of a node signature from [REPORT.md](REPORT.md) and a nonempty set of node modes. With binary constructors the limit is 64 pairs. Conditions reuse many intermediate values. Inputs may describe different releases. Evaluate each input independently. The time and memory limits in [FORMAT.md](FORMAT.md) apply to the entire `run.py` invocation.
