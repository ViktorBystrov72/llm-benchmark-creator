# T035 · Worked reasoning

In the [snapshot](../public/example/snapshot.json), pods a and b contribute 5 and 8. The last observation for c is null, so the earlier 21 contributes nothing. No gauge observations match. The [result](../public/example-expected.json) is 13 for submit and null for up.

For each panel, filter by instance, nonempty pod, allowed names and the inclusive time window. Group on the full set of labels regardless of input order. Compare the timestamp, preference for the counter suffix and input position in that order. A winning null removes that series.

## What makes it useful

Filtering, identity, precedence and deletion interact. A plausible implementation can perform the right operations in the wrong order.

[Changed case and counterexamples](cases/01.md)
