# T089 · Worked reasoning

In the [history](../public/example/history.jsonl), s sees two consecutive corrections. The first redirects the signal to pod b and changes the target to 70 Gi. The second makes it eligible, so q receives 71680 Mi. The manual call w increases the existing log volume of n to 7168 Mi. The last pump requests revision zero. It sees 1.01 Gi on pod a, rounds up to 2 Gi and updates m and n in that order.

The exact pod reading requires s before w. The other overlapping call r may appear in any of three positions. The cheapest original mode assignment costs zero. The chosen order starts with r, s, w. There are four writes on the first pass and none on the second.

For wider histories, precompute the component-wise increase requested by each call. The state after a subset of calls within a wave depends on their maxima. Track compatible modes across waves and charge a sensor once. Count optimal orders separately from mode assignments. Recompute conditional optima for pinned modes, preserving links and quota.

## What makes it useful

The proof has to agree with actual writes. Counts, costs under fixed choices and idempotence can fail independently of the final size.

[Changed case and counterexamples](cases/01.md)
