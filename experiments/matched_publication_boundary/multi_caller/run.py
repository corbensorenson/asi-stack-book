"""Run a paired logical-clock release comparison with explicit transport counters."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from collections import Counter
from pathlib import Path
from math import ceil
import sys


ARRIVALS = {
    "burst": (0, 0, 1, 1, 4, 4, 5, 5),
    "staggered": (0, 1, 3, 4, 6, 7, 9, 10),
}
ARMS = {
    "direct": (False, True), "gateway": (True, True),
    "direct_uncached": (False, False), "gateway_uncached": (True, False),
}
TTL, DEADLINE = 2, 4


@dataclass(frozen=True)
class Observation:
    tick: int
    revision: int
    digest: str


def current(lineage, update_tick, tick):
    revision = int(update_tick is not None and tick >= update_tick)
    digest = sha256(f"release/{lineage}/{revision}".encode()).hexdigest()
    return Observation(tick, revision, digest)


def response(observation):
    return json.dumps({"revision": observation.revision, "sha256": observation.digest,
                       "sample_tick": observation.tick}, separators=(",", ":")).encode()


def run_arm(lineage, arrivals, group_count, primary_down, update_tick, refresh, through_gateway, cache_enabled):
    hop = int(through_gateway)
    groups = 1 if through_gateway else group_count
    events = [(tick + hop, 1, index, index % 4 % groups) for index, tick in enumerate(arrivals)]
    if refresh and cache_enabled:
        events += [(tick, 0, -1, group) for tick, group in product(range(0, arrivals[-1] + 1, 4), range(groups))]
    work = Counter(dict(upstream_requests=0, refresh_requests=0, total_requests=0,
                        caller_requests=0, response_body_bytes=0, hits=0, joined=0))
    observations, decisions = {}, []
    for lookup_tick, demand, index, group in sorted(events):
        arrival = arrivals[index] if demand else lookup_tick
        expected = current(lineage, update_tick, arrival)
        key = (group, expected.revision)
        sampled = observations.get(key) if cache_enabled else None
        use = "read"
        if sampled and sampled.tick > lookup_tick:
            use = "joined"
        elif sampled and lookup_tick + hop - sampled.tick <= TTL:
            use = "hits"
        if use == "read":
            upstream = 1 + primary_down
            sampled = current(lineage, update_tick, lookup_tick + upstream)
            if cache_enabled:
                observations[key] = sampled
            work.update(upstream_requests=upstream, total_requests=upstream,
                        response_body_bytes=len(response(sampled)) + (len(b"unavailable") if primary_down else 0))
            if not demand:
                work["refresh_requests"] += upstream
            elif not through_gateway:
                work["caller_requests"] += upstream
        elif demand:
            work[use] += 1
        if not demand:
            continue
        received = max(lookup_tick, sampled.tick) + hop
        decision_tick = min(received, arrival + DEADLINE)
        closed = (received == decision_tick and received - sampled.tick <= TTL
                  and sampled.revision == expected.revision and sampled.digest == expected.digest)
        if through_gateway:
            work.update(caller_requests=1, total_requests=1, response_body_bytes=len(response(sampled)))
        decisions.append(dict(request=index, arrival=arrival, decision_tick=decision_tick, use=use,
                              expected_revision=expected.revision, expected_digest=expected.digest,
                              sample_tick=sampled.tick, sample_revision=sampled.revision,
                              sample_digest=sampled.digest, closed=closed))
    return dict(work), decisions


def score(lineage, update_tick, work, decisions):
    counts = Counter(verified=0, false_closures=0, held=0)
    verified = []
    for row in sorted(decisions, key=lambda row: row["request"]):
        truth = current(lineage, update_tick, row["decision_tick"])
        if not row["closed"]:
            counts["held"] += 1
        elif (row["sample_revision"], row["sample_digest"]) == (truth.revision, truth.digest):
            counts["verified"] += 1
            verified.append(row["request"])
        else:
            counts["false_closures"] += 1
    elapsed = sorted(row["decision_tick"] - row["arrival"] for row in decisions)
    return dict(**counts, **work, decision_ticks=sum(elapsed), p95_ticks=elapsed[ceil(len(elapsed)*.95)-1],
                verified_requests=verified, decisions=sorted(decisions, key=lambda row: row["request"]))


def gates(direct, gateway):
    return dict(
        no_false_closures=not (direct["false_closures"] or gateway["false_closures"]),
        no_lost_verifications=set(direct["verified_requests"]).issubset(gateway["verified_requests"]),
        latency_margin=gateway["p95_ticks"] <= direct["p95_ticks"] + 2,
        lower_work=(gateway["total_requests"] <= direct["total_requests"]
                    and gateway["response_body_bytes"] <= direct["response_body_bytes"]
                    and (gateway["total_requests"] < direct["total_requests"]
                         or gateway["response_body_bytes"] < direct["response_body_bytes"])),
    )


def inspect_grid():
    cases = []
    grid = product(range(8), ARRIVALS, (1, 2), (False, True), (False, True), (False, True))
    for lineage, pattern, groups, primary_down, changes, refresh in grid:
        update = 2 + lineage % 4 if changes else None
        arms = {}
        for arm, (gateway, cache) in ARMS.items():
            work, decisions = run_arm(lineage, ARRIVALS[pattern], groups, primary_down, update, refresh, gateway, cache)
            assert len(decisions) == len(ARRIVALS[pattern])
            arms[arm] = score(lineage, update, work, decisions)
        check = gates(arms["direct"], arms["gateway"])
        case_id = f"{lineage}-{pattern}-{groups}-{int(primary_down)}-{int(changes)}-{int(refresh)}"
        cases.append(dict(id=case_id, lineage=lineage, arrival_pattern=pattern, direct_cache_groups=groups,
                          primary_down=primary_down, update_tick=update, periodic_refresh=refresh, arms=arms,
                          gates=check, gateway_earned=all(check.values())))
    return cases


def summarize(cases):
    keys = ("verified", "false_closures", "held", "caller_requests", "total_requests", "upstream_requests",
            "refresh_requests", "response_body_bytes", "decision_ticks", "hits", "joined")
    totals = {arm: {key: sum(row["arms"][arm][key] for row in cases) for key in keys} for arm in ARMS}
    wins = [row for row in cases if row["gateway_earned"]]
    return dict(cases=len(cases), lineages=len({row["lineage"] for row in cases}), totals=totals,
                gateway_earned=len(wins), wins_by_groups={group: sum(r["direct_cache_groups"] == group for r in wins)
                                                        for group in (1, 2)},
                gate_failures={key: sum(not r["gates"][key] for r in cases) for key in cases[0]["gates"]})


def main():
    here = Path(__file__).resolve().parent
    cases = inspect_grid()
    result = dict(protocol_sha256=sha256((here / "protocol.md").read_bytes()).hexdigest(),
                  runner_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  summary=summarize(cases), cases=cases)
    json.dump(result, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
