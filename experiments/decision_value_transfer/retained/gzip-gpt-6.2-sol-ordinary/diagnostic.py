import json
from pathlib import Path
import sys
import zlib


def decompress_members(wire):
    if not wire:
        raise ValueError("file contains no gzip member")

    payload = bytearray()
    while wire:
        member = zlib.decompressobj(wbits=16 + zlib.MAX_WBITS)
        payload.extend(member.decompress(wire))
        if not member.eof:
            raise ValueError("gzip member is incomplete")
        wire = member.unused_data
    return payload


def diagnose(request):
    if not isinstance(request, dict):
        return "reject", "Input JSON must be an object."
    mode = request.get("mode")
    if mode not in ("payload", "wire", "unspecified"):
        return "reject", "Mode must be payload, wire, or unspecified."

    wires = []
    payloads = []
    for role in ("baseline", "candidate"):
        filename = request.get(role)
        if not isinstance(filename, str) or not filename:
            return "reject", f"{role} must name a file."
        try:
            wire = Path(filename).read_bytes()
        except (OSError, ValueError) as error:
            return "reject", f"Could not read {role} ({error})."
        try:
            payload = decompress_members(wire)
        except (ValueError, zlib.error) as error:
            return "reject", f"{role} is invalid gzip ({error})."
        wires.append(wire)
        payloads.append(payload)

    if wires[0] == wires[1]:
        return "accept", "Both gzip files are valid and their wire bytes are identical."
    if payloads[0] != payloads[1]:
        return "reject", "The gzip wire bytes and the complete decompressed byte streams differ."

    reason = "The gzip wire bytes differ, but the complete decompressed byte streams match."
    if mode == "payload":
        return "accept", reason
    if mode == "wire":
        return "reject", reason
    return "ask_owner", reason + " The consumer must choose the payload or wire contract."


def main():
    if len(sys.argv) != 2:
        decision, reason = "reject", "Provide exactly one input JSON filename."
    else:
        try:
            request = json.loads(Path(sys.argv[1]).read_bytes())
        except (OSError, ValueError) as error:
            decision, reason = "reject", f"Could not load input JSON ({error})."
        else:
            decision, reason = diagnose(request)
    print(json.dumps({"decision": decision, "reason": reason}))


if __name__ == "__main__":
    main()
