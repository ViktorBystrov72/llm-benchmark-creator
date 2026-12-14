# T074 · Worked reasoning

In the [plan](../public/example/plan.json), four ticks split into two nonempty phases. Indices 1, 2 and 3 are possible switch points. Each history confirms both paths at every tick, so it has quality [4, 8, 6]. Crossing a phase boundary still contributes a window.

The driver adds four measurements of 1 ms and the executors add three of 3 ms. The sum is 13. The 95th percentile has rank 7, so both bounds equal 3. The [complete output](../public/example-expected.json) selects the earliest schedule and retains all three in the support.

For larger cases, keep the best prefix scores at each phase boundary, including transitions between phases. Use suffix scores to identify every optimal boundary. For a proposed delay threshold, bound the number of observations on either side using each window’s bucket counts and sum. Combine feasible counts along optimal schedules before searching for the extreme ranks. A count reduced modulo the reporting base cannot determine reachability.

## What makes it useful

Many histories can fit the observations. The chosen history must be reproducible, and uncertainty must reflect every optimum.

[Changed case and counterexamples](cases/01.md)
