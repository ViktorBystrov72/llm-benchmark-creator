# T100 · API compatibility and diagnostic trees

Recover the correct contracts from packed revisions, prove directional regressions and design optimal diagnostic calls.

## Evidence to inspect

Read the [task](../public/TASK.md), the [reasoning](reference.md) and the [changed case](cases/01.md). The [teaching card](../../../private/T100.json) links each criterion to a quotation in the handout. Use [the practice commands](../../../../../references/canonical.md) with `T100`. Check all fields, including JSON types, array order and missing values. Object key order is immaterial.

- **Revision selection** Check the compatibility report independently of the changed prices. The removed operation is DELETE /legacy and the only failure is POST /submit request.
- **Optimal alternatives** Compare the group cost, calls and variants. There is one group with two visible settings, four builds and three optimal trees.
- **Ranked output** Check node indices and all six samples in order. The node table has four rows. Sample 5 has a null tree and sample 6 is null.

## Limits

These checks cover the stated examples only. A correct answer for these inputs can still fail on other inputs. For a fresh assessment, use independent material, additional cases and the agreed resource limits.
