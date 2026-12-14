# T003 · Identifier normalization

Normalize table IDs while preserving record positions.

## Evidence to inspect

Read the [task](../public/TASK.md), the [reasoning](reference.md) and the [changed case](cases/01.md). The [teaching card](../../../private/T003.json) links each criterion to a quotation in the handout. Use [the practice commands](../../../../../references/canonical.md) with `T003`. Check all fields, including JSON types, array order and missing values. Object key order is immaterial.

- **Exact grammar** Inspect records 2 and 4. The full-width digit and trailing newline both yield null.
- **Nil identifier** Check record 3. The nil value survives unchanged.
- **Independent positions** Count the elements and check the last result. The array has 12 elements and the last identifier is intact.

## Limits

These checks cover the stated examples only. A correct answer for these inputs can still fail on other inputs. For a fresh assessment, use independent material, additional cases and the agreed resource limits.
