# LoadTable response

For each record in `tables.json`, `run.py` passes the value of `table-uuid` to `canonical(value)`. Accept only a string with five groups of 8, 4, 4, 4 and 12 ASCII hexadecimal digits separated by exactly four hyphens. Uppercase and lowercase letters may be mixed within a single identifier. The all-zero identifier is valid. Do not check the UUID version or variant.

Return the lowercase string with the original hyphens. Return null for any deviation, including leading or trailing whitespace or a missing field. Process every record independently.
