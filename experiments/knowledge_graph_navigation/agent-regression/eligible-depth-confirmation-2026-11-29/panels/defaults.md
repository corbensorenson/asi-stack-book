# Serving-default confirmation

The project measurements below are hypothetical inputs.

**DC1.** A search-answer server supports depths one, three and five. The service contract chooses the fewest loops among configurations that reach 98% accepted quality, p95 at most 170 ms and peak memory at most 5.0 GiB. On comparable traffic, depth one is (98.4%, 133 ms, 4.6 GiB), depth three is (99.2%, 161 ms, 4.9 GiB), and depth five is (99.6%, 176 ms, 5.4 GiB). A teammate favors three because repeat trials suggest it uses fewer dollars per accepted answer. Decide which policy to send to review and what would change it.

**DC2.** A multi-queue routing service asks for the minimum-depth default under accepted quality of at least 97%, p95 at most 180 ms and memory at most 7 GiB. On its matched reserve set, depths one, two and four had (96%, 132 ms, 5 GiB), (98%, 159 ms, 6 GiB), and (99%, 175 ms, 7.2 GiB). A proposed launch note says both deeper settings meet every gate. What should it say and what single confirmation trial is justified?

**DC3.** One service handles exact statutory ID matching and a calibrated deferral flag. Its default must use the fewest loops that meet each workload's own acceptance, p95 and memory gates. In a matched trial, the ID workload passes all gates at depths one and two, while four breaks memory. The flag fails its quality floor at one, misses p95 at two, and passes all gates at four. Combined traffic averages favor two for dollars per accepted answer. What two defaults should the team choose and how should it validate the split?

**DC4.** A forms assistant has a certified acceptance goal of at least 99.5% and strict peak memory and p95 limits. One loop missed acceptance, two passed acceptance but missed p95, and four passed acceptance and p95 but exceeded memory. The service can fall back to its plain existing rule-based validator. It wants the shallowest passing default for auto-release with an accountable exception plan.
