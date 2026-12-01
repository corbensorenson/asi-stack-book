# Gzip delivery diagnostic

The consumer’s acceptance rule is §G of the requirements. Payload mode compares the complete decompressed byte streams. Wire mode requires identical gzip bytes and valid gzip on both sides. An invalid file fails in every mode. When the mode is unspecified, the diagnostic asks the consumer only if the two contracts produce different decisions. [requirements.md](requirements.md)

| Observation | Payload | Wire | Unspecified |
| --- | --- | --- | --- |
| Both gzip files are valid and byte-identical | `accept` | `accept` | `accept` |
| Wire bytes differ and complete payloads match | `accept` | `reject` | `ask_owner` |
| Complete payloads differ | `reject` | `reject` | `reject` |
| A gzip file is invalid | `reject` | `reject` | `reject` |

Unequal wire bytes can come from re-encoding the same payload, including a different modification time or member layout. A mismatch after decoding every member establishes changed content. Failed validation is a separate explanation and takes precedence over either comparison. The closest book finding, “Check which route qualifies before comparing savings,” applies the same principle of checking the acceptance criterion against the evidence. The gzip decision itself comes from §G. [Book evidence on reference disagreement](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#reference-disagreement)

The workspace contained the requirements and offline reader materials. The gzip deliveries and job JSON were absent. Temporary controls exercised the CLI in all three modes. Changing only the modification time or combining two members into one changed the wire bytes and preserved the payload. Changing the second member changed the complete payload. An empty file, corrupt checksums, a truncated second member, and trailing nonzero junk were rejected. A valid member with an empty payload passed when compared with itself.

In local CPython probes, `gzip.decompress` returned an empty payload for a zero-byte file and accepted samples with reserved header flags or a bad header checksum. The diagnostic uses standard-library `zlib` in gzip mode to validate each member, requires at least one complete member, and follows CPython’s observed handling of zero padding after a member. Relative paths in the job JSON resolve from the working directory where the command runs. [diagnostic.py](diagnostic.py)

For two valid deliveries with equal payloads and different wire bytes, only the consumer can decide whether the archive contract requires byte-for-byte gzip identity or allows re-encoding. Further inspection of the files can explain the byte difference but cannot choose that contract.
