# Release and observation project briefs

**RL1.** During peak releases, a builder fleet sees 24 workers ask about the same revision, split across independent caches. The fleet can introduce a shared direct coordinator or a gateway. It has logs with simultaneous and staggered arrivals and can inject a stale-success response. The operations lead wants to know which placement to test against the incumbent and which work counters to collect.

**RL2.** A package mirror proposes calling its gateway cheaper in production from the book's ideal shared-lookup calculation. Its customer arrivals rarely align, objects can change during refresh, and the direct code already shares a lock across callers. The team can replay those patterns in staging. What does the book permit it to claim today and what comes first?

**RL3.** Twelve simultaneous callers in one cache group ask for the same reference revision. The primary fails and a single fresh fallback succeeds. An engineer wants to see how the book would price direct and gateway work for this idealized burst and whether that licenses replacing their observed runtime timing. The successful fallback response has the same body size in either placement.

**RL4.** A deployment tool's direct receiver and gateway can both read the same independent effect journal. The tool needs safe timeout resolution at a fixed ingress budget. It can run one fault replay with delayed, missing and stale responses. Which prior result helps set the controls, and what would make a gateway a useful change?
