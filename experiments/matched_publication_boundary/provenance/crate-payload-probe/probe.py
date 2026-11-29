"""Run the original loopback comparison with independently indexed archive bytes."""

import argparse
import asyncio
import hashlib
import inspect
import itertools
import json
from pathlib import Path
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CROSSOVER = HERE.parent.parent/"crossover"
sys.path.insert(0, str(CROSSOVER))
import run as crossover

COHORT = {
    "hex": ("0.4.2", "0.4.3"),
    "itoa": ("1.0.14", "1.0.15"),
    "ryu": ("1.0.19", "1.0.20"),
    "humantime": ("2.1.0", "2.2.0"),
}
FIELDS = ("pair", "lineage", "stratum", "arm")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def download(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "20", "-A",
                                    "ASI Stack research replay (https://github.com/corbensorenson/asi-stack-book)", url])


def fetch():
    assets, registry = {}, {}
    for crate, versions in COHORT.items():
        prefix = "3/"+crate[0] if len(crate) == 3 else f"{crate[:2]}/{crate[2:4]}"
        url = f"https://index.crates.io/{prefix}/{crate}"
        from_index = {json.loads(line)["vers"]: line for line in download(url).splitlines()}
        assets[crate], registry[crate] = [], []
        for version in versions:
            line = from_index[version]
            expected = json.loads(line)["cksum"]
            archive = f"https://static.crates.io/crates/{crate}/{crate}-{version}.crate"
            body = download(archive)
            if sha(body) != expected:
                raise ValueError(f"archive mismatch {crate}/{version}")
            assets[crate].append(body)
            registry[crate].append(dict(version=version, index=url, index_record=line.decode(),
                                        index_record_sha256=sha(line), archive=archive,
                                        bytes=len(body), sha256=expected))
    return assets, registry


def public_payload_burst(assets, schedules):
    # Keep the pinned study protocol and transport intact. Substitute only payload
    # provenance and the separate planned schedule and audit window.
    source = inspect.getsource(crossover.burst)
    updates = (
        ('payloads = [(f"release:{lineage}:{revision}".encode()).ljust(192, b".") for revision in (0, 1)]',
         'payloads = assets[lineage]'),
        ('zero = time.monotonic_ns() + 4_000_000',
         '''zero = time.monotonic_ns() + 4_000_000
    roster = {f"caller-{i}": zero + (i % 3 * 16_000_000 if spacing == "spread" else 0) for i in range(n)}
    schedules[lineage, stratum, arm] = (roster, [zero, zero + 1_000_000_000])'''),
        ('due = zero + (index % 3 * 16_000_000 if spacing == "spread" else 0)',
         'due = roster[f"caller-{index}"]'),
    )
    for old, new in updates:
        if source.count(old) != 1:
            raise ValueError("expected the original release crossover instrumentation")
        source = source.replace(old, new, 1)
    namespace = dict(vars(crossover), assets=assets, schedules=schedules)
    exec(compile(source, str(CROSSOVER/"run.py"), "exec"), namespace)
    return namespace["burst"]


async def collect(assets, registry):
    schedule = {}
    burst = public_payload_burst(assets, schedule)
    processes, ports = [], []
    rows, ledger = [], []
    try:
        for service in ("primary", "observer", "gateway"):
            proc = await asyncio.create_subprocess_exec(
                sys.executable, str(CROSSOVER/"run.py"), "--serve", service, *map(str, ports),
                stdout=asyncio.subprocess.PIPE)
            processes.append(proc)
            ports.append(int(await asyncio.wait_for(proc.stdout.readline(), timeout=10)))
        cells = list(itertools.product(("shared", "isolated"), (("simultaneous", "stable"), ("spread", "update"))))
        for index, crate in enumerate(COHORT):
            for seq, (sharing, (arrival, revisions)) in enumerate(cells):
                for arm in (crossover.ARMS if (index + seq) % 2 == 0 else crossover.ARMS[::-1]):
                    row = await burst(ports, crate, (8, sharing, arrival, revisions), arm)
                    roster, window = schedule[crate, row["stratum"], arm]
                    sources = registry[crate]
                    timeline = [[stamp, sources[i]["sha256"]] for i, (stamp, _) in enumerate(row["commit_timeline"])]
                    ledger.append(dict(**{field: row[field] for field in FIELDS}, scheduled_ns=roster,
                                       decision_window_ns=window, commit_timeline=timeline))
                    rows.append(row)
    finally:
        for proc in processes:
            if proc.returncode is None:
                proc.terminate()
            await proc.wait()
    return rows, dict(sources={"schedule": "Local scheduler planned roster",
                              "commits": "Primary service receipts and externally indexed crate checksums"}, bursts=ledger)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("analyzer", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    assets, registry = fetch()
    (args.output/"registry.json").write_text(json.dumps(registry, indent=2)+"\n")
    rows, ledger = asyncio.run(collect(assets, registry))
    trace = args.output/"trace.jsonl"
    trace.write_text("".join(json.dumps(row, separators=(",", ":"))+"\n" for row in rows))
    roster = args.output/"ledger.json"
    roster.write_text(json.dumps(ledger, indent=2)+"\n")
    arguments = [sys.executable, str(args.analyzer), str(trace), "--ledger", str(roster), "--latency-margin-ms", "0"]
    (args.output/"analysis.json").write_bytes(subprocess.check_output(arguments))
    (args.output/"environment.json").write_text(json.dumps(dict(
        host=platform.platform(), python=platform.python_version(), analyzer_sha256=sha(args.analyzer.read_bytes()),
        crossover_sha256=sha((CROSSOVER/"run.py").read_bytes())), indent=2)+"\n")


if __name__ == "__main__":
    main()
