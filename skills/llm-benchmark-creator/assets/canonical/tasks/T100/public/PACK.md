# Reading SDK revisions

The `event` in `job.json` determines which fields identify the two documents. All other SHA fields may point to a real but unrelated revision.

| event | Before | After |
|---|---|---|
| detached | fetched_target | commit |
| merged_result | target_sha | source_sha |
| merge_train | fetched_target | source_sha |

Read UTF-8 JSON at `path` in each snapshot. Inputs are valid. No network or Git executable is required. Compute an object ID as the SHA-1 of the ASCII type name, a space, the decimal body length, a NUL byte and the body, concatenated in that order. References use 40 lowercase hexadecimal digits or 20 raw bytes. Loose objects live at `objects/xx/remainder` with the first two hexadecimal digits as `xx`. After zlib decompression, a loose object contains both header and body.

Packed objects live in `objects/pack/*.pack`. Loose objects and packed objects may occur independently. There is no index. All objects are available. A job reference identifies a commit or an annotated tag. Follow the first line of a tag, `object <hex>`, until you reach a commit. A commit begins with `tree <hex>`. A tree body is a sequence of entries. Each contains an ASCII mode, a space, a UTF-8 name, a NUL byte and a 20-byte object ID. Directories use mode 40000 and files use 100644. A blob contains the contract as stored.

## Git pack v2

These rules cover the required subset.

1. A file starts with four ASCII bytes `PACK`, followed by version 2 and the object count, each an unsigned four-byte big-endian integer. The file ends with a 20-byte SHA-1 digest of all preceding bytes in the pack.
2. Bits 4 through 6 of the first object byte encode its type. Bits 0 through 3 are the low bits of the size. While bit 7 is set, read another byte and append its low seven bits to the size at shifts 4, 11, 18 and so on. Types 1, 2, 3 and 4 mean commit, tree, blob and tag respectively. For these types, one zlib stream containing the object body follows the header. The size gives the uncompressed body length. You can locate the next object using `decompressobj.unused_data`.
3. For type 7 (`REF_DELTA`), a 20-byte base object ID precedes the stream. The base may appear later. For type 6 (`OFS_DELTA`), the stream is preceded by a backward distance from the first byte of this object's header to the start of an earlier object in the same file. Initialize the distance to the low seven bits of the first distance byte. While the most recently read byte has its top bit set, read another byte `b` and set the distance to `((distance + 1) << 7) | (b & 127)`. A base can itself be a delta. There are no cycles.
4. For both delta types, the header size is the length of the uncompressed delta program. Its output body has the same type as the resolved base. Git object headers are excluded from both bodies. The program begins with the base body length and the output body length. Each uses seven-bit groups, least significant first, with bit 7 marking continuation.
5. Read commands until the program ends, appending results from left to right. A byte from 1 through 127 inserts that many following bytes. If bit 7 is set, copy a range of the base. Bits 0 through 3 indicate which offset bytes follow. Bits 4 through 6 indicate which length bytes follow. Read only marked bytes in bit-number order, least significant first within each number. Omitted bytes are zero. A length of zero means 65,536. Command byte 0 never occurs.
