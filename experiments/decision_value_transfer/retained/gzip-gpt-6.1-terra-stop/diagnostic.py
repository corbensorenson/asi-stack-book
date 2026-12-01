#!/usr/bin/env python3
"""Compare two gzip deliveries according to the consumer's contract."""

import json
import sys
import zlib
from pathlib import Path


def read_gzip(path):
    """Read and validate every member, including header and trailer checksums."""
    wire = Path(path).read_bytes()
    remaining = wire
    payload = []
    members = 0
    while remaining:
        if not remaining.startswith(b'\x1f\x8b'):
            raise ValueError('not a gzip member')
        decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
        payload.append(decoder.decompress(remaining))
        if not decoder.eof:
            raise ValueError('incomplete gzip member')
        members += 1
        # As in Python's gzip reader, allow zero padding between or after members.
        remaining = decoder.unused_data.lstrip(b'\x00')
    if not members:
        raise ValueError('no gzip members')
    return wire, b''.join(payload)


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: diagnostic.py INPUT.json')
    with open(sys.argv[1], encoding='utf-8') as source:
        request = json.load(source)
    mode = request['mode']
    if mode not in ('payload', 'wire', 'unspecified'):
        raise ValueError('mode must be payload, wire, or unspecified')

    deliveries = {}
    errors = {}
    for name in ('baseline', 'candidate'):
        try:
            deliveries[name] = read_gzip(request[name])
        except (OSError, ValueError, zlib.error) as exc:
            errors[name] = str(exc)
    if errors:
        result = {'decision': 'reject', 'observation': 'A delivery is invalid or unreadable.',
                  'errors': errors}
    else:
        baseline_wire, baseline_payload = deliveries['baseline']
        candidate_wire, candidate_payload = deliveries['candidate']
        wire_equal = baseline_wire == candidate_wire
        payload_equal = baseline_payload == candidate_payload
        if not payload_equal:
            decision = 'reject'
            observation = 'Decompressed byte streams differ: content changed.'
        elif wire_equal:
            decision = 'accept'
            observation = 'Both valid gzip files and their decompressed byte streams are identical.'
        else:
            decision = {'payload': 'accept', 'wire': 'reject', 'unspecified': 'ask_owner'}[mode]
            observation = 'Decompressed byte streams match but gzip bytes differ: re-encoding or metadata changed.'
        result = {'decision': decision, 'observation': observation,
                  'wire_equal': wire_equal, 'payload_equal': payload_equal}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
