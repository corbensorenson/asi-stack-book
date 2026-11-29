# Can the release instrument judge externally authored bundle bytes?

The existing public record contains no paired production arrival roster,
commit timeline and both-hop counters from an independent operator. A
public immutable registry can supply canonical bytes and an expected
digest for each version without supplying those telemetry fields.

Freeze four small crates and two versions each before running the probe.
Fetch the registry index and the separately served crate archive. Match
the archive SHA-256 to the index cksum. Attach exact URLs, index record
hashes and archive hashes. The local scheduler emits the arrival roster
before awaiting any callers. Populate the ledger with that roster and
the index digests, assigning effective times from the primary service's
configuration receipts. Reuse the original real localhost transport
on these externally sourced bytes. The two placements read the same
artifacts and use the same freshness and fallback rules.

Use eight callers in each burst. Cross shared and isolated direct caches
with stable simultaneous arrivals and updates during staggered arrivals.
Counterbalance arm order by crate and stratum. Use the original cost and
closure gates, and freeze a zero added p95-latency allowance as an
experimental no-regression screen. There is no production traffic SLO for
this probe. Retain all attempts and charge HTTP headers and bodies on both
hops. Report each stratum without pooling and retain raw trace and ledger.

This tests portability of the measurement and separate records using public
payloads. The publication timings, scheduler and HTTP work are locally
generated. The index and CDN share registry custody. Neither observed
traffic nor operator involvement comes from the external crate maintainers.
A production confirmation needs independently recorded matched traffic,
real revision histories, complete transport counters, deadlines, and a
deployment-specific latency allowance agreed before analysis.

Sources: [Cargo registry index format](https://doc.rust-lang.org/cargo/reference/registry-index.html)
and [crates.io static artifact host](https://static.crates.io/crates/).
