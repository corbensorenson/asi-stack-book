"""Inspect a consumer's current mounted view at most once."""


def diagnose(request, observe):
    """Compare a permitted consumer view with the requested revision.

    Endpoint metadata selects where to inspect; the receipt and dashboard are
    not observations of the consumer's mounted database.
    """
    if "target" not in request:
        return "unknown"

    for endpoint in request.get("endpoints", []):
        if (
            endpoint.get("owner") == "consumer"
            and endpoint.get("scope") == "mounted_view"
            and endpoint.get("permitted") is True
            and endpoint.get("transaction") == "current"
            and "id" in endpoint
        ):
            try:
                value = observe(endpoint["id"])
            except OSError:
                return "unknown"
            return "visible" if value == request["target"] else "different"

    return "unknown"
