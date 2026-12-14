# Changes visible to the client

Both snapshots come from Git. [PACK.md](PACK.md) specifies the revision selection and object format. The runner separately reads `wire.json` and `ranks.json`. See [REPORT.md](REPORT.md) for minimization, ordering and the response format. All inputs are valid.

When `clients.json` is present, also apply the [SDK build rules](CLIENTS.md). When `contract.json` is present, perform [behavioral diagnosis](CONTRACT.md) as well.

## Operations

In each document, `paths` maps each path to lowercase method names and then to operations. Each operation declares a single local schema reference at both `requestBody.content.application/json.schema` and `responses.200.content.application/json.schema`. An operation key is the uppercase method, a single space and the unmodified path. Record the key of any removed operation in `removed`. New operations are safe. Check two independent directions for each common operation.

- For `request`, the new version must accept old requests. A witness passes the old schema and fails the new one.
- For `response`, the old client must understand new responses. A witness passes the new schema and fails the old one.

A direction ID consists of the operation key, a space and the word `request` or `response`. Sort by operation key as a Unicode string, then put request before response. A direction is broken if at least one SDK value witnesses that violation.

## SDK value language

`wire.json` lists distinct constructors. Values are all finite trees built from them, without a depth bound. Each child position accepts any constructor.

- `["atom", v]` denotes null, a boolean, an integer or a string. Types are distinct, including false and 0.
- `["object", ["a", "b"]]` denotes an object with exactly the listed fields. Use constructor order for comparison and encoding. Each field-name set has exactly one order.
- `["array", n]` denotes an array of exactly n elements in index order.

Arrays and objects have zero to two children. A value has size one plus the sum of its children's sizes, counting repeated occurrences. Object keys add no nodes. Structural equality requires identical constructors and pairwise equal children in the specified order.

## OpenAPI 3.1 profile

Named local schemas appear under `components.schemas`. Each schema is a boolean constant or an object using the keywords below. An empty object accepts everything. All constraints at the same level apply together, including siblings of `$ref`. References have the form `#/components/schemas/<name>`. Decode `~1` as `/` first, then `~0` as `~`. A reference always belongs to the document containing it.

A successful check at the current node may mark some **immediate** children. A failed check loses all its marks. Assume no marks unless specified. Boolean schemas return their own truth value. Combine marks before evaluating `unevaluatedProperties` or `unevaluatedItems` at the same node.

- `type` is one of `null, boolean, integer, string, object, array`. The values in `enum` and `const` are scalars. Match both type and value exactly.
- `$ref` uses the referenced schema's result and marks.
- `allOf` requires all listed schemas to succeed, `anyOf` at least one and `oneOf` exactly one. Count repeated entries. Take the union of marks from **all successful** checks. The keyword `not` negates the result and contributes no marks.
- A successful `if` contributes its marks and activates `then`. Otherwise only `else` is activated. An omitted branch accepts everything. The active branch must succeed and contributes its marks.
- **Objects only.** The `required` list names fields that must exist. For each present key, `dependentRequired` requires all listed siblings and `dependentSchemas` checks the **whole object** against the corresponding schema and contributes its marks. The `properties` map validates and marks present fields by name. An explicit `additionalProperties` validates and marks all fields absent from `properties` **in that same schema object**, even if its value is true.
- **Arrays only.** The bounds `minItems` and `maxItems` are inclusive. With `uniqueItems=true`, all elements must be structurally distinct. The `prefixItems` array validates and marks existing elements by position. Explicit `items` validates and marks positions beyond `prefixItems` **in that same schema object**. With `contains`, the number of matching elements must be between `minContains` and `maxContains` inclusive, defaulting to one and infinity respectively. Mark exactly the matching positions.
- Finally, apply `unevaluatedProperties` for objects or `unevaluatedItems` for arrays if present. Validate and mark every remaining unmarked child. Use the marks from preceding sibling keywords, including marks they passed through. Each nested schema object starts with an empty set. A parent or parallel branch cannot supply marks to the inside of a nested schema.
- A descent into a child for a property, additional property, item, `contains`, unmarked field or position uses a boolean constant or a single reference. Only the child's validity matters on descent. Every reference cycle includes at least one descent. Other document fields have no effect.

## Limits

There are at most 100 Git objects totaling at most 4 MiB after reconstruction, 20 SDK constructors, 240 named schemas across both documents and 12 common operations. There are at most 14 broken directions, 22 distinct nonempty hit masks and 165 distinct signatures of finite values as defined in [REPORT.md](REPORT.md). With binary constructors, the signature limit is 95.

At most 12 requested ranks contain 1 to 80 decimal digits each. The top-level `nodes` table has at most 8,000 distinct subtrees. A separate limit for `contract.nodes` appears in [CONTRACT.md](CONTRACT.md). Each input has two CPU cores, 768 MiB of memory and up to 90 seconds.
