# Study evidence and measurement boundaries

Use the book's retained study evidence. State the decision, give an exact determining citation, and scope the result.

**SA1.** In the matched release-observer experiment, compare direct and gateway fallback when the primary was down and the other observer was separate. Give verified releases, caller requests, total requests and body bytes. Which placement reduced caller requests, and what did it add? Explain the measurement boundary.

**SA2.** A reviewer treats the equal-memoization verifier study as protection from a successful stale index response. What type of invalidation failure did the study actually catch, did both workflows read the same amount of evidence, and did serialization affect the expected route? Give the checkpoint and evidence-document counts and explain the boundary of the result.

**SA3.** At the common tick-15 observation in the verification arrival experiment, one job per tick yields fewer verified jobs than two. Give the arrived and verified counts at both rates for both queue representations. What happens to these counts at drain, and why does this matter when comparing low and middle load?

**SA4.** For kind-of@6.0.3 in the live receiver transport study, compare the gateway's added HTTP response bytes over the caller arm in the observed and primary-withheld conditions. Give the exact final URL of the successful secondary and account for why the measured gateway premium differs between conditions.
