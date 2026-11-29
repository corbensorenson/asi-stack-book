# Release observer crossover protocol

The decision is where to place a fresh fallback check for the **latest
committed digest at the caller's decision time**. Both arms reach the same
primary and separately stored fallback. Compare direct checking, with
single-flight coalescing and a time-bounded cache where callers can share
one, against a gateway offering those same features across all callers.

## Prediction recorded before evaluation

In a simultaneous, stable burst of n callers across g cache groups, direct
uses 2g HTTP requests and gateway uses n+2 after the primary fails. Expect
no request crossover with a shared direct cache. With isolated caches
(g=n), expect a request crossover at n>2. The gateway repeats the success
payload, so a request crossover may disappear once bytes are charged.
Expect the gateway to save both requests and wire bytes in at least one
stable, isolated cell with 8 or 16 callers. Scheduled updates and widely
spaced arrivals can invalidate that prediction. The 2-caller cell checks
the request boundary itself. Treat these as workload predictions, and
report counterexamples and latency separately.

## Design

Cross 2, 8 and 16 callers, one direct cache per burst versus one per caller,
simultaneous versus arrivals spread across 0, 16 and 32 ms, and stable
versus a revision change scheduled for 24 ms after burst start. The fallback
receives the new revision 6 ms after the actual primary commit. Primary HTTP
reads return 503. Primary and fallback add 4 and 6 ms of service delay
respectively. Each serves its own in-memory version in its own subprocess.
A third subprocess mediates for the gateway arm. Each exchange uses HTTP/1.1
over loopback on one machine. The direct clients share a runtime in this
instrument and can use a common in-process cache without network exchanges
in the shared-cache stratum.

Eight fresh synthetic lineages are each crossed with all 24 cells. A pair is
the same lineage, cell, payloads and planned schedule, once per arm with
counterbalanced order. Actual local interleaving is measured and can differ
between arms. A version is committed when the primary records it and labels
the actual monotonic time. Capture independently expected digests using
that commit timeline and the generated release payloads. Workers see only
HTTP evidence and validate the returned bytes against the reported digest,
with a 35 ms maximum observation age and a single fallback when the primary
fails. Freshness is checked again at the caller after gateway transport.
Record all callers, including holds and false closes. A cached observation
can remain inside its age bound when the latest committed digest changes.

## Decision and accounting

Compare each named cell separately, with a paired burst per lineage. Select
the gateway only if both arms have zero false closures, the gateway verifies
at least as many callers in every pair, gateway requests and HTTP bytes each
do not increase and at least one falls, and the gateway's all-attempt p95
decision latency is at most 3 ms above direct. Apply the symmetric rule to
select direct. Otherwise report an unresolved placement. Unknown work is
never a zero. Report exact counts and descriptive nearest-rank p95, with
latency measured from scheduled caller arrival to decision. Use the supplied
expected digest and observation digests to recompute closure in replay.

HTTP bytes include request and response start lines, headers and bodies at
every measured hop. Scheduling and service-control traffic prepares the
experiment and is excluded from placement totals. The fixed control
messages are identical across arms. TCP framing, TLS, process overhead,
operator labor and natural outage rates are unmeasured. Separate processes
and stores on one machine measure actual local transport and service time.
They share the machine, clock, controller and failure domain. Update order
and skew are deliberately manipulated. These are eight repeated lineages,
not 192 independent deployments.
