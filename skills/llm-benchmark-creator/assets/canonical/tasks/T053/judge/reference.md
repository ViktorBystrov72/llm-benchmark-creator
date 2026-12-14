# T053 · Worked reasoning

For the [single run](../public/example/), the detached source b reaches a, r and t. Removing target t leaves three commits. Author time puts r exactly 86,400 working seconds beyond the threshold. The committer dates would give a false all-clear.

For the [queue](../public/example-queue/), use source m and the target of each chosen run. Filter foreign projects before breaking ties by ID. The first old second is 1797800401 for a and b together. At run 101 the target is m and the difference is empty.

One approach is to precompute working seconds up to an instant in the fixed offset. Subtract the prefix at the author time and clamp negative ages to zero. The stale predicate is monotone, so binary search inside each half-open run interval avoids iterating over years.

## What makes it useful

Graph reachability and working time come from different records. A correct answer also depends on the ownership of a boundary instant.

[Changed case and counterexamples](cases/01.md)
