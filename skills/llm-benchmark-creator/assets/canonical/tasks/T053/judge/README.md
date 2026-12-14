# T053 · Merge queue age

Find the first stale second for each effective run using the history that run saw.

## Evidence to inspect

Read the [task](../public/TASK.md), the [reasoning](reference.md) and the [changed case](cases/01.md). The [teaching card](../../../private/T053.json) links each criterion to a quotation in the handout. Use [the practice commands](../../../../../references/canonical.md) with `T053`. Check all fields, including JSON types, array order and missing values. Object key order is immaterial.

- **Half-open intervals** Compare the outputs for 73 and 81. Only 81 reports 1797800401 and both a and b.
- **Run selection** Inspect order after project filtering. The run IDs are 73, 81, 105 and 62 in that order.
- **Broken ancestry** Follow the link from z and check recovery at 62. Run 105 is incomplete and has no expiry or commits.

## Limits

These checks cover the stated examples only. A correct answer for these inputs can still fail on other inputs. For a fresh assessment, use independent material, additional cases and the agreed resource limits.
