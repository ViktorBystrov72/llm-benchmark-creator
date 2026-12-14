# T003 · Worked reasoning

The five groups have lengths 8, 4, 4, 4 and 12. Match against the entire string. An ASCII class such as `[0-9A-Fa-f]` excludes other Unicode digits. Use four literal hyphens. Validate the type before matching. A nil identifier is valid and version bits are irrelevant.

The [original example](../public/example/tables.json) changes only letter case. Its [one output](../public/example-expected.json) cannot distinguish regular expression matching from lowercasing everything.

## What makes it useful

The work is local to one value. The main risk is accepting notation outside the documented grammar.

[Changed case and counterexamples](cases/01.md)
