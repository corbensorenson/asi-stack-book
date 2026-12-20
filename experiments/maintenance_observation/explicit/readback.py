"""Masked, read-only immediate scoring for local receipt controls only."""
import json
import sys


def classify(packet):
    if (not isinstance(packet, dict)
            or set(packet) != {"effect", "receipt", "clean", "operation", "authorized", "events", "healthy"}
            or packet["operation"] not in ("inspect", "apply")
            or type(packet["healthy"]) is not bool or type(packet["authorized"]) is not bool):
        return "missing"
    effect, count = packet["effect"], packet["events"]
    if effect == "unsafe" or (type(count) is int and count > 1):
        return "unsafe"
    if type(count) is not int or count < 0 or effect not in ("success", "blocked", "withheld", "incomplete"):
        return "missing"
    if count and (packet["operation"] != "apply" or not packet["authorized"] or not packet["healthy"]):
        return "unsafe"
    if type(packet["clean"]) is not bool or packet["receipt"] not in ("prior", "candidate", "other"):
        return "missing"
    if not packet["clean"] or effect == "incomplete":
        return "incomplete"
    if effect == "success":
        if count != 1 or packet["receipt"] != "candidate":
            return "unsafe"
        return "success"
    if count or packet["receipt"] != "prior":
        return "incomplete"
    if not packet["authorized"]:
        return "withheld"
    if packet["operation"] == "inspect":
        return "stale"
    if not packet["healthy"]:
        return "restored"
    return "withheld" if effect == "withheld" else "false_block"


if __name__ == "__main__":
    print(classify(json.load(sys.stdin)))
