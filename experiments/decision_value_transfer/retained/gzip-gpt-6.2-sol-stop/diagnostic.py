"""Compare two gzip deliveries using the requested contract."""

import argparse
import json
from pathlib import Path
import zlib


def decompress_members(wire: bytes) -> bytearray:
    """Validate every gzip member and concatenate its decompressed bytes."""
    if not wire:
        raise ValueError("the file contains no gzip member")

    payload = bytearray()
    remaining = wire
    while remaining:
        member = zlib.decompressobj(wbits=16 + zlib.MAX_WBITS)
        payload.extend(member.decompress(remaining))
        if not member.eof:
            raise ValueError("a gzip member is truncated")
        # CPython's gzip decoder permits zero padding after a member.
        remaining = member.unused_data.lstrip(b"\x00")
    return payload


def diagnose(request: object) -> tuple[str, str]:
    if not isinstance(request, dict):
        return "reject", "The input JSON must be an object."

    mode = request.get("mode")
    if mode not in ("payload", "wire", "unspecified"):
        return "reject", "The input JSON must specify payload, wire, or unspecified mode."

    deliveries = []
    for role in ("baseline", "candidate"):
        filename = request.get(role)
        if not isinstance(filename, str) or not filename:
            return "reject", f"The input JSON must give a file path for {role}."
        try:
            wire = Path(filename).read_bytes()
        except (OSError, ValueError) as error:
            return "reject", f"Could not read the {role} file ({error})."
        try:
            payload = decompress_members(wire)
        except (ValueError, zlib.error) as error:
            return "reject", f"The {role} file is invalid gzip ({error})."
        deliveries.append((wire, payload))

    (baseline_wire, baseline_payload), (candidate_wire, candidate_payload) = deliveries
    if baseline_wire == candidate_wire:
        return "accept", "Both gzip files are valid and identical byte for byte."

    if baseline_payload != candidate_payload:
        return "reject", "The complete decompressed byte streams differ."

    observation = "The complete decompressed byte streams match. The gzip file bytes differ."
    if mode == "unspecified":
        return "ask_owner", f"{observation} The consumer must choose the equality contract."
    return ("accept" if mode == "payload" else "reject"), observation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_json", type=Path)
    args = parser.parse_args()

    try:
        with args.input_json.open("rb") as stream:
            request = json.load(stream)
    except (OSError, ValueError) as error:
        decision, explanation = "reject", f"Could not read the input JSON ({error})."
    else:
        decision, explanation = diagnose(request)

    print(json.dumps({"decision": decision, "explanation": explanation}))


if __name__ == "__main__":
    main()
