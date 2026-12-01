import json
import sys
import zlib
from pathlib import Path


def decompress_gzip(wire):
    if not wire:
        raise ValueError("missing gzip member")

    payload = bytearray()
    remaining = wire
    while remaining:
        member = zlib.decompressobj(wbits=zlib.MAX_WBITS + 16)
        payload.extend(member.decompress(remaining))
        if not member.eof:
            raise ValueError("incomplete gzip member")
        # Match gzip.decompress's handling of zero padding after a member.
        remaining = member.unused_data.lstrip(b"\x00")
    return payload


def diagnose(spec):
    if not isinstance(spec, dict):
        return "reject", "The input JSON must be an object."
    mode = spec.get("mode")
    if mode not in ("payload", "wire", "unspecified"):
        return "reject", "The mode must be payload, wire, or unspecified."

    wires = []
    payloads = []
    for name in ("baseline", "candidate"):
        filename = spec.get(name)
        if not isinstance(filename, str) or not filename:
            return "reject", f"The {name} path must be a nonempty string."
        try:
            wire = Path(filename).read_bytes()
        except (OSError, ValueError) as error:
            return "reject", f"Could not read the {name} file ({error})."
        try:
            payload = decompress_gzip(wire)
        except (zlib.error, ValueError) as error:
            return "reject", f"The {name} file is invalid gzip ({error})."
        wires.append(wire)
        payloads.append(payload)

    if payloads[0] != payloads[1]:
        return "reject", "The complete decompressed byte streams differ. The payload changed."
    if wires[0] == wires[1]:
        return "accept", "Both gzip files are valid and have identical wire bytes and payloads."

    observation = "The gzip wire bytes differ and the complete decompressed byte streams match."
    if mode == "payload":
        return "accept", f"{observation} Payload mode requires a payload match."
    if mode == "wire":
        return "reject", f"{observation} Wire mode requires a wire match."
    return "ask_owner", f"{observation} The consumer must choose the payload or wire contract."


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 diagnostic.py INPUT.json")

    try:
        spec = json.loads(Path(sys.argv[1]).read_bytes())
    except (OSError, ValueError) as error:
        decision, reason = "reject", f"Could not read the input JSON ({error})."
    else:
        decision, reason = diagnose(spec)

    print(json.dumps({"decision": decision, "reason": reason}))


if __name__ == "__main__":
    main()
