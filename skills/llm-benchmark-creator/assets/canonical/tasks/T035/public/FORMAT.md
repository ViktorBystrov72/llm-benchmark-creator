# Metric snapshot

`panels(data)` receives the contents of `snapshot.json`. The `rules` map associates each panel ID with a pair `[base metric name, type]`. A `counter` accepts the base name and the same name with `_total` appended. A `gauge` accepts only the base name. Match names exactly, including case.

Each element of `rows` has the form `[name, labels, time, value]`. Keep only rows whose `instance` label matches the requested instance and whose `pod` label is nonempty. Both time boundaries are inclusive, so `t - max_age ≤ time ≤ t`. The full set of labels identifies a series regardless of field order. Both names of a counter refer to the same series.

For each series, choose the latest observation first. At equal timestamps, prefer the suffixed counter name. If both timestamp and name match, the last row in the input wins.

A value is an integer or null. A null indicates that the series no longer exists. Include null values when selecting the winning observation. If the winner is null, drop the entire series without restoring an older value.

Return a dictionary with every panel ID. Sum the remaining series for that panel, or return null if none remain. Preserve a sum of zero.
