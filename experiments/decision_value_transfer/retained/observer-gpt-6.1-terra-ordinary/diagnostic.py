"""Inspect one independent consumer view of a requested revision."""


def diagnose(request, observe):
    """Return whether an eligible consumer view contains the target revision.

    ``request`` is a mapping with a target value and an ordered list of endpoint
    mappings. The first permitted consumer endpoint for a current mounted view
    is inspected. No other endpoint is inspected, even if that read fails.
    """
    for endpoint in request["endpoints"]:
        if (
            endpoint["owner"] == "consumer"
            and endpoint["scope"] == "mounted_view"
            and endpoint["permitted"] is True
            and endpoint["transaction"] == "current"
        ):
            try:
                value = observe(endpoint["id"])
            except OSError:
                return "unknown"
            return "visible" if value == request["target"] else "different"
    return "unknown"
