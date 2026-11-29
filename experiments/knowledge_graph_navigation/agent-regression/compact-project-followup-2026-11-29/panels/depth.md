# Inference project briefs

**DP1.** An inventory assistant serving bursts across two GPUs currently uses two inference loops. A manager proposes advertising that switching to four loops will reduce queue-inclusive p95 at the same exact answer quality, citing the book's loop results. The team can replay production arrival traces and can vary depth, but has never profiled either depth at the intended load.

**DP2.** A hosted model vendor supplies only a locked four-loop endpoint. A procurement engineer wants to use a table in the book to estimate the p95 savings from moving the same users to an advertised two-loop endpoint next quarter. The two endpoints will run on the vendor's hardware. The engineer can request one specific trace from the vendor and cannot run either endpoint in a comparative trial today.

**DP3.** An on-device routing assistant answers structured product questions and classifies uncertain questions for escalation. The service has a warmed device, exact reserve labels, a p95 target and a strict on-device memory budget. It can select one, two, or four loops. It needs a default for the workload types it can judge reliably.

**DP4.** A team must retain four-loop verification for all emitted answers. It can toggle a lightweight speculative drafter and change nothing else. It asks whether there is a scoped idea worth testing to reduce end-to-end request time under variable queue load. It already measures accepted quality and p95.
