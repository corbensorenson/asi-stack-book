def diagnose(request, observe):
    """Check whether a current consumer mount exposes the target revision."""
    for endpoint in request["endpoints"]:
        if (
            endpoint["owner"] == "consumer"
            and endpoint["scope"] == "mounted_view"
            and endpoint["permitted"]
            and endpoint["transaction"] == "current"
        ):
            try:
                actual = observe(endpoint["id"])
            except OSError:
                return "unknown"

            return "visible" if actual == request["target"] else "different"

    return "unknown"
