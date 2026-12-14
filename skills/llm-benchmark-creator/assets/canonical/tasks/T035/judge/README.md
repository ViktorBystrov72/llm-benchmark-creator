# T035 · Counter aliases

Combine historical and current metric names without double counting a series.

## Evidence to inspect

Read the [task](../public/TASK.md), the [reasoning](reference.md) and the [changed case](cases/01.md). The [teaching card](../../../private/T035.json) links each criterion to a quotation in the handout. Use [the practice commands](../../../../../references/canonical.md) with `T035`. Check all fields, including JSON types, array order and missing values. Object key order is immaterial.

- **Precedence** Follow the three rows for pod a without a zone. The winning null removes the first series.
- **Series identity** Check the contribution from the lower time boundary. The work total is 4 + 7 = 11.
- **Zero versus absence** Compare the values and their JSON types. The idle value is 0 and absent is null.

## Limits

These checks cover the stated examples only. A correct answer for these inputs can still fail on other inputs. For a fresh assessment, use independent material, additional cases and the agreed resource limits.
