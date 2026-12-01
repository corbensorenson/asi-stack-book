"""Check whether the target revision is visible in a consumer's current view."""


def diagnose(request, observe):
    """Inspect at most one permitted, current consumer mounted view."""
    if not isinstance(request, dict) or "target" not in request:
        return "unknown"
    endpoints = request.get("endpoints")
    if not isinstance(endpoints, list):
        return "unknown"

    for endpoint in endpoints:
        if not isinstance(endpoint, dict):
            continue
        if (endpoint.get("owner") == "consumer"
                and endpoint.get("scope") == "mounted_view"
                and endpoint.get("permitted") is True
                and endpoint.get("transaction") == "current"
                and "id" in endpoint):
            try:
                value = observe(endpoint["id"])
            except OSError:
                return "unknown"
            return "visible" if value == request["target"] else "different"
    return "unknown"
