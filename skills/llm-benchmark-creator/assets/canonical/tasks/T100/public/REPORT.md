# Probes to deliver to the SDK

A backup probe ensures that losing one example cannot hide a regression. Choose a **set of distinct values** that witnesses every broken direction with at least two values. If exactly one finite value in the entire language witnesses a direction, that one value suffices. A probe can cover any number of directions. Handle operation removal separately.

First minimize the number of probes, then minimize the total size of their trees before compression. A variant is a set of resulting values. Ordering and alternative derivations of a schema match do not create new variants.

Order all sets tied on both criteria as described below. The array `ranks.json` contains **zero-based** indices in this sequence as decimal strings. Multiple requests may ask for the same index. Return the suite at each requested index without enumerating preceding suites.

## Stable export order

Two SDK releases should be able to exchange just an index and recover identical values.

1. **Hit mask.** Represent each value's hits as an integer. Bit i, numbered from the least significant bit at zero, is set if the value witnesses the violation at index i in `breaking`. Directions without violations take no bit. Create one bucket per **nonzero** mask attained by at least one possible value and put all values with that mask into the bucket. Order buckets numerically by mask. A value without hits cannot belong to an optimal suite.
2. **Node signature.** List all names in `components.schemas` from the before document in Unicode code point order, then list the names from the after document in the same way. Use the original names without reference escaping. A name present in both documents occupies two positions. The signature is an integer with bit i set if the node's entire subtree satisfies the corresponding schema. Number bits from the least significant bit at zero. The marks themselves do not contribute bits.
3. **Value order.** Let a node's descriptor be `(subtree size, signature)`. Compare values lexicographically by the following key components, in order.
   - The root descriptor.
   - The zero-based index of the root constructor in `wire.json`.
   - The tuple of descriptors of **all** immediate children, left to right.
   - A difference flag. It is 1 only for an array of two structurally different elements. It is 0 in all other cases, including objects.
   - The tuple of child keys computed recursively by these rules, left to right.
4. **Suite order.** For every bucket in order, record a pair containing the number of selected values followed by their list sorted according to rule 3. Compare suites lexicographically by these pairs. At the first differing bucket, compare counts first and then the lists if the counts tie. Include zero counts when comparing. When returning actual probes, omit empty buckets and keep the same order.

## Response format

`audit(before, after, forms, requests)` returns an object with the following fields.

| Field | Contents |
|---|---|
| removed | Removed operation keys in lexicographic order |
| breaking | All broken directions in the order specified in [FORMAT.md](FORMAT.md) |
| single | Subsequence of `breaking` for which exactly one value in the entire language witnesses the violation |
| count | Minimum number of probes as an integer |
| size | Minimum total size as a decimal string without leading zeros |
| variants | Number of distinct optimal suites modulo 1,000,000,007 as an integer |
| suites | One entry per requested index, either an array of probes or null if the index is out of range |
| nodes | Shared node table for all returned suites |

Each probe has the form `{"root": i, "catches": [...]}`, where i identifies the root in `nodes`. Include **every** direction witnessed by that value in `catches` in the order of `breaking`. Use the true number of variants before taking the modulus for rank bounds.

Number nodes starting at zero. Traverse suites in request order and probes in the specified order. Visit each node's children from left to right before their parent. On the first completed visit to a subtree, append `[constructor index, first child ID, ...]`. Reuse its ID for every later structurally identical subtree. Include no unused rows.

If no directions are broken, there is exactly one optimal suite and it is empty. For requests `["1","0","0"]`, the result has `suites = [null,[],[]]` and `nodes = []`. The size is the string `"0"`.
