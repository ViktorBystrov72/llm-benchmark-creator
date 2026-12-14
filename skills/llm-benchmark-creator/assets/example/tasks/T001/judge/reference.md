# Independent calculation

For each position inspect all preceding pairs. Keep the current delta only if its ID is absent from that prefix. Sum the retained deltas. This slow procedure for small ledgers provides an independent check of a faster set-based implementation. The empty list sums to zero. Keep the input unchanged.
