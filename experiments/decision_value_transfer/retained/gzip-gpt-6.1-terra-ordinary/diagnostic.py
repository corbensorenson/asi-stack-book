#!/usr/bin/env python3
import gzip
import json
import sys
import zlib


def result(decision, explanation):
    print(json.dumps({"decision": decision, "explanation": explanation}))


def main():
    if len(sys.argv) != 2:
        result("reject", "Exactly one input JSON filename is required.")
        return
    try:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            request = json.load(f)
        if not isinstance(request, dict):
            raise ValueError("input must be a JSON object")
        mode = request.get("mode", "unspecified")
        if mode not in ("payload", "wire", "unspecified"):
            raise ValueError("mode must be payload, wire, or unspecified")
        streams = []
        for name in ("baseline", "candidate"):
            path = request.get(name)
            if not isinstance(path, str) or not path:
                raise ValueError(name + " must name a file")
            try:
                with open(path, "rb") as f:
                    wire = f.read()
                # gzip.decompress(b'') returns b'', but an empty file has no member.
                if not wire.startswith(b"\x1f\x8b"):
                    raise ValueError("missing gzip header")
                payload = gzip.decompress(wire)
            except (OSError, EOFError, ValueError, zlib.error) as exc:
                result("reject", name + " is unreadable or invalid gzip: " + str(exc))
                return
            streams.append((wire, payload))
    except (OSError, UnicodeError, ValueError) as exc:
        result("reject", "Invalid or unreadable input JSON: " + str(exc))
        return

    (baseline_wire, baseline_payload), (candidate_wire, candidate_payload) = streams
    if baseline_payload != candidate_payload:
        result("reject", "The complete decompressed byte streams differ; the content changed.")
    elif baseline_wire == candidate_wire:
        result("accept", "Both gzip files are valid and byte-identical, so their complete decompressed streams also match.")
    elif mode == "payload":
        result("accept", "The gzip bytes differ, but the complete decompressed streams match: this is a re-encoding or metadata difference, not changed content.")
    elif mode == "wire":
        result("reject", "The gzip bytes differ, although the complete decompressed streams match: this is a re-encoding or metadata difference, not changed content.")
    else:
        result("ask_owner", "The gzip bytes differ, but the complete decompressed streams match: this is a re-encoding or metadata difference, not changed content. The owner must choose the payload or wire contract.")


if __name__ == "__main__":
    main()
