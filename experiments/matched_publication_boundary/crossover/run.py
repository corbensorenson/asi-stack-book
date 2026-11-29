#!/usr/bin/env python3
"""Collect paired burst traces from separate HTTP processes on loopback."""

import argparse
import asyncio
import hashlib
import itertools
import json
import platform
import sys
import time
from pathlib import Path

from analyze import ARMS, compare

HOST = "127.0.0.1"
FRESH_NS = 35_000_000
FAILURE = b"primary unavailable\n".ljust(512)


def digest(body):
    return hashlib.sha256(body).hexdigest()


async def exchange(port, route, spans, body=b""):
    method = "POST" if body else "GET"
    request = (
        f"{method} {route} HTTP/1.1\r\nHost: localhost\r\n"
        f"Connection: close\r\nContent-Length: {len(body)}\r\n\r\n"
    ).encode() + body
    reader, writer = await asyncio.open_connection(HOST, port)
    try:
        writer.write(request)
        await writer.drain()
        header = await reader.readuntil(b"\r\n\r\n")
        first, *fields = header[:-4].decode().split("\r\n")
        headers = dict(field.split(": ", 1) for field in fields)
        response = await reader.readexactly(int(headers["Content-Length"]))
        spans.append({"bytes": len(request) + len(header) + len(response), "route": route})
        return int(first.split()[1]), headers, response
    finally:
        writer.close()
        await writer.wait_closed()


def fresh(reply, now):
    status, headers, body = reply
    if status != 200 or "X-Observed-Ns" not in headers:
        return False
    age = now - int(headers["X-Observed-Ns"])
    return 0 <= age <= FRESH_NS and headers.get("X-Digest") == digest(body)


class ObservationCache:
    def __init__(self, primary, observer, spans):
        self.primary = primary
        self.observer = observer
        self.spans = spans
        self.requests = {}

    async def fetch(self):
        reply = await exchange(self.primary, "/status", self.spans)
        if reply[0] == 503:
            reply = await exchange(self.observer, "/status", self.spans)
        return reply

    async def read(self, group):
        pending = self.requests.get(group)
        if pending is None or (pending.done() and not fresh(pending.result(), time.monotonic_ns())):
            pending = asyncio.create_task(self.fetch())
            self.requests[group] = pending
        return await pending


class Service:
    def __init__(self, role, upstream):
        self.role = role
        self.upstream = upstream
        self.payload = b""
        self.spans = []
        self.cache = None

    async def reply(self, route, body):
        if route == "/configure":
            self.payload = body
            self.spans = []
            if self.role == "gateway":
                self.cache = ObservationCache(*self.upstream, self.spans)
            return 200, {}, str(time.monotonic_ns()).encode()
        if route == "/metrics":
            return 200, {}, json.dumps(self.spans).encode()
        if self.role == "primary":
            await asyncio.sleep(.004)
            return 503, {}, FAILURE
        if self.role == "observer":
            await asyncio.sleep(.006)
            return 200, {
                "X-Observed-Ns": str(time.monotonic_ns()), "X-Digest": digest(self.payload)
            }, self.payload
        status, headers, payload = await self.cache.read("shared")
        return status, {key: value for key, value in headers.items() if key.startswith("X-")}, payload

    async def respond(self, reader, writer):
        try:
            request = (await reader.readuntil(b"\r\n\r\n")).decode()
            line, *fields = request[:-4].split("\r\n")
            headers = dict(field.split(": ", 1) for field in fields)
            body = await reader.readexactly(int(headers["Content-Length"]))
            status, evidence, payload = await self.reply(line.split()[1], body)
            headers = {"Connection": "close", "Content-Length": str(len(payload)), **evidence}
            reason = {200: "OK", 503: "Service Unavailable"}[status]
            response = f"HTTP/1.1 {status} {reason}\r\n"
            response += "".join(f"{key}: {value}\r\n" for key, value in headers.items())
            writer.write(response.encode() + b"\r\n" + payload)
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()


async def serve(role, upstream):
    server = await asyncio.start_server(Service(role, upstream).respond, HOST, 0)
    print(server.sockets[0].getsockname()[1], flush=True)
    async with server:
        await server.serve_forever()


async def wait_until(when):
    await asyncio.sleep(max(0, (when - time.monotonic_ns()) / 1e9))


async def burst(ports, lineage, cell, arm):
    primary, observer, gateway = ports
    n, sharing, spacing, update = cell
    stratum = f"{n:02d}-{sharing}-{spacing}-{update}"
    payloads = [(f"release:{lineage}:{revision}".encode()).ljust(192, b".") for revision in (0, 1)]
    control = []
    status, _, start = await exchange(primary, "/configure", control, payloads[0])
    await exchange(observer, "/configure", control, payloads[0])
    await exchange(gateway, "/configure", control, b"reset")
    timeline = [(int(start), digest(payloads[0]))]
    observed_update = None
    zero = time.monotonic_ns() + 4_000_000
    spans = []
    cache = ObservationCache(primary, observer, spans)

    async def revise():
        nonlocal observed_update
        if update == "update":
            await wait_until(zero + 24_000_000)
            _, _, commit = await exchange(primary, "/configure", control, payloads[1])
            timeline.append((int(commit), digest(payloads[1])))
            await wait_until(int(commit) + 6_000_000)
            _, _, receipt = await exchange(observer, "/configure", control, payloads[1])
            observed_update = int(receipt)

    async def caller(index):
        due = zero + (index % 3 * 16_000_000 if spacing == "spread" else 0)
        await wait_until(due)
        if arm == "direct":
            reply = await cache.read("shared" if sharing == "shared" else index)
        else:
            reply = await exchange(gateway, "/status", spans)
        now = time.monotonic_ns()
        accepted = fresh(reply, now)
        return {
            "id": f"caller-{index}",
            "due_ns": due,
            "decision_ns": now,
            "decision_ms": max(0, now - due) / 1e6,
            "observed_digest": reply[1]["X-Digest"] if accepted else None,
            "sample_ns": int(reply[1]["X-Observed-Ns"]) if accepted else None,
        }

    _, *calls = await asyncio.gather(revise(), *(caller(i) for i in range(n)))
    for call in calls:
        call["expected_digest"] = next(
            value for when, value in reversed(timeline) if when <= call["decision_ns"]
        )
    upstream = []
    if arm == "gateway":
        _, _, values = await exchange(gateway, "/metrics", control)
        upstream = json.loads(values)
    return {
        "pair": f"{lineage}/{stratum}", "lineage": lineage, "stratum": stratum, "arm": arm,
        "requests": len(spans) + len(upstream),
        "http_bytes": sum(span["bytes"] for span in spans + upstream),
        "calls": calls, "commit_timeline": timeline, "fallback_update_ns": observed_update,
        "direct_or_outer_http": spans, "gateway_upstream_http": upstream,
    }


async def collect():
    procs = []
    ports = []
    try:
        for role in ("primary", "observer", "gateway"):
            process = await asyncio.create_subprocess_exec(
                sys.executable, __file__, "--serve", role, *(str(port) for port in ports),
                stdout=asyncio.subprocess.PIPE,
            )
            procs.append(process)
            ports.append(int(await asyncio.wait_for(process.stdout.readline(), timeout=10)))
        cells = list(itertools.product(
            (2, 8, 16), ("shared", "isolated"), ("simultaneous", "spread"), ("stable", "update"),
        ))
        for index in range(8):
            lineage = f"crossover-release-{index + 1:02d}"
            ordered = cells[index:] + cells[:index]
            for seq, cell in enumerate(ordered):
                for arm in (ARMS if (index + seq) % 2 else ARMS[::-1]):
                    yield await burst(ports, lineage, cell, arm)
    finally:
        for process in procs:
            if process.returncode is None:
                process.terminate()
            await process.wait()


async def run(target):
    target.mkdir(parents=True, exist_ok=True)
    rows = []
    raw = target / "observations.jsonl"
    with raw.open("x") as stream:
        async for row in collect():
            rows.append(row)
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    (target / "analysis.json").write_text(json.dumps(compare(rows), indent=2) + "\n")
    (target / "environment.json").write_text(json.dumps({
        "platform": platform.platform(), "python": platform.python_version(),
        "transport": "HTTP/1.1, IPv4 loopback, connection close",
        "services": ["primary", "observer", "gateway"], "observer_store": "separate subprocess memory",
    }, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    if args.serve:
        asyncio.run(serve(args.paths[0], [int(port) for port in args.paths[1:]]))
    else:
        asyncio.run(run(Path(args.paths[0])))
