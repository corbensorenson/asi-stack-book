# Project briefs for model and evidence teams

**PN1.** **Small inference service.** One quantized looped model handles exact product-code lookups and invoice reconciliation. The service can choose one, two or four loops. It has a single GPU, a normal request log and an exact calculator. Its p95 objective is tight and incorrect accepted values cause rework.

**PN2.** **Citation assistant.** A small scientific team releases only verdicts with a complete citation. Its assistant reads one paper per claim, and users want to raise that limit. It has previously adjudicated claims, a deferred-review queue, and one afternoon of compute. Extra unsupported verdicts are expensive, and the team cannot hire graders.

**PN3.** **Byte representation.** An organization is prototyping an encoder for machine logs. Compressed tokens feed both a semantic incident classifier and a literal lookup of device IDs with similar prefixes. The prototype has a fixed representation budget. Two engineers want to switch from fixed separators to learned boundary positions because a broad language benchmark improved. They can reserve a shift of logs for a paired check.

**PN4.** **Investigating synthesis reuse.** A lab has a small symbolic enumerator with whole-program retrieval and wants to replace its library with extracted routines. It can vary ordering and choose a cap, has verified solutions from an older workload, and can reserve new task families. The team needs a fair comparison before committing to preprocessing and maintaining a library.
