# Serving boundary and comparator briefs

The measurements in the briefs are supplied planning inputs for the hypothetical projects.

**SB1.** A router must choose the fewest loops that meet a fixed exactness, queue-inclusive p95 and peak-memory contract. Two loops passed all three on current matched traffic. One loop passed exactness and memory, with a faster reported mean, but the team has no queue-inclusive p95 for it under the target workload. Four loops also passed. The service can replay one brief production arrival window before choosing. What can the team decide today and what should the replay determine?

**SB2.** A vendor offers locked one-loop and four-loop endpoints for separate customer tiers. Both advertise average processing time; neither provides p95 with queue time, accepted quality, or peak memory on the same arrivals. Procurement wants to meet explicit gates and then pick the shallower depth. It has permission to request one vendor trace and no permission to benchmark the hosted service. Can it qualify a default from the current evidence?

**SB3.** A serving team needs exactly four loops for its verifier. It can vary only the cache policy, with no change to the engine, prompts, traffic, timing boundary or acceptance rule. One engineer cites a reported Dory speculative speedup as proof that last-loop-only KV will improve production p95. What comparison is relevant to the actual decision?

**SB4.** A different service has an explicit policy to minimize measured dollars per accepted answer among configurations that meet exact-quality, p95 and memory gates. Depth itself has no contractual preference. On matched reserve trials, two and four loops both meet all gates; their costs are 0.31 and 0.25 units per accepted answer. One loop does not reach the quality floor. What should the team provisionally select under its stated policy?
