# Compute a ledger balance

Implement `balance(rows)` in `answer.py` without external dependencies. The function receives a list of `(id, delta)` pairs. Each ID is a nonempty string and each delta is a signed integer. All input rows are valid. Return an integer. Leave the input unchanged and retain no state between calls.

Start at zero. Count only the first occurrence of each ID in list order. Ignore any repeated row completely, even when the amount changes. Different IDs can have equal amounts. An empty ledger gives 0.

For example, `[("a", 4), ("b", -1), ("a", 4)]` gives `3`. Submit only the file containing your function. It will be tested on other ledgers under the same rules.
