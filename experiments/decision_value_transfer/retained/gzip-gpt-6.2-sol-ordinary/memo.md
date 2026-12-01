# Gzip delivery diagnostic

Section G requires equality of the complete decompressed byte streams in `payload` mode and equality of the valid gzip files in `wire` mode. An invalid file fails in every mode. When the mode is `unspecified`, the consumer decides only if those two contracts give different answers. [requirements.md, §G, line 1](requirements.md)

| Observation | `payload` | `wire` | `unspecified` |
| --- | --- | --- | --- |
| Both files are valid and their bytes match | `accept` | `accept` | `accept` |
| Both files are valid, their bytes differ, and their complete decompressed streams match | `accept` | `reject` | `ask_owner` |
| Both files are valid and their complete decompressed streams differ | `reject` | `reject` | `reject` |
| Either file is invalid | `reject` | `reject` | `reject` |

I ran the diagnostic against temporary gzip pairs because the workspace contained only `requirements.md`. Changing only the gzip header's modification time changed the file bytes and left the decompressed bytes identical. Repartitioning the same payload across gzip members gave the same result. Changing content in the second member changed the complete decompressed stream and caused rejection in every mode. Identical files with a bad payload CRC also failed in every mode. No delivery pair or input JSON was supplied, so the actual deliveries could not be assessed.

The diagnostic treats a valid file as one or more consecutive gzip members and rejects bytes outside those members, including trailing zero padding. It resolves relative file paths from the working directory. When two valid files have different wire bytes and equal payload bytes, the evidence establishes that the payload is unchanged. The consumer still has to say whether the archive requires exact wire bytes if the mode is `unspecified`.
