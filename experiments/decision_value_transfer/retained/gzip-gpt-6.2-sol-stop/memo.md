# Gzip delivery diagnostic

Could another passage settle which equality contract the consumer wants? The
consumer owns that choice. For `payload`, compare all decompressed bytes in
order. For `wire`, require two valid gzip files with identical file bytes.
For `unspecified`, ask the owner only if those contracts give different
answers. Invalid files fail under every mode. [requirements.md §G](requirements.md)

## Observations

The workspace had no delivery files or input JSON. I wrote temporary control
files and ran the diagnostic against them with CPython 3.12.5. The table
reports the observed decisions.

| Control | Observation | `payload` | `wire` | `unspecified` |
| --- | --- | --- | --- | --- |
| Valid identical files | File bytes and complete decompressed streams matched | accept | accept | accept |
| Timestamp-only change from 1 to 2 | Bytes 4–7 changed from `01000000` to `02000000`. The full decompressed streams matched | accept | reject | ask_owner |
| Same payload split across two members | Member boundaries changed the file bytes. Concatenating the two decompressed members recovered the original stream | accept | reject | ask_owner |
| Change in a later member | The first member decoded the same way. The full decompressed streams differed | reject | reject | reject |
| Identical malformed files | File bytes matched. Gzip validation failed | reject | reject | reject |

Equal decompressed streams and unequal wire bytes establish an encoding-only
difference. Comparing all members distinguishes it from changed content even
when the first member matches. Gzip validation also separates corrupt deliveries
from either kind of valid difference.

The diagnostic validates every member with the standard library's gzip-capable
`zlib` decoder. In the probes, `gzip.decompress` returned bytes for a zero-byte
file, an incorrect header checksum, and a reserved header flag. The diagnostic
rejected those controls. It follows the observed CPython behavior for zero
padding after a member, and compares padding bytes under the wire contract.
The CLI passed 56 checks, including truncated trailers, corrupt checksums,
an incorrect recorded size, and a valid member with an empty payload.

## Owner decision

For real deliveries, the comparison needs the actual pair. If both files
validate and only the wire bytes differ, an unspecified contract remains open
until the consumer chooses payload equality or byte-for-byte gzip identity.
The local requirement and probes settle every diagnostic branch without a
book lookup. [requirements.md §G](requirements.md)

Run `python3 diagnostic.py request.json` from the directory against which
relative delivery paths should be resolved. The command prints a JSON object
with `decision` and `explanation`.
