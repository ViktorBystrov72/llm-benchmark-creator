# T074 · Scrape coverage and p95 bounds

Recover every best shared phase schedule and exact attainable percentile bounds from incomplete captures.

## Evidence to inspect

Read the [task](../public/TASK.md), the [reasoning](reference.md) and the [changed case](cases/01.md). The [teaching card](../../../private/T074.json) links each criterion to a quotation in the handout. Use [the practice commands](../../../../../references/canonical.md) with `T074`. Check all fields, including JSON types, array order and missing values. Object key order is immaterial.

- **Retry handling** Compare the selected starts after retry 2. The earliest optimal schedule is [0, 2].
- **Optimal histories** Check count and support together. There are two schedules. The second phase has support [[2, 3]].
- **Window continuity** Compare the per-path and aggregate summaries. There are six windows, seven observations and no resets. Both p95 bounds are 3.

## Limits

These checks cover the stated examples only. A correct answer for these inputs can still fail on other inputs. For a fresh assessment, use independent material, additional cases and the agreed resource limits.
