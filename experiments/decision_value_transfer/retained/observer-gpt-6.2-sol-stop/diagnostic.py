def diagnose(request, observe):
    """Compare the target with one authorized, current consumer observation."""
    for endpoint in request["endpoints"]:
        if (
            endpoint["owner"] == "consumer"
            and endpoint["scope"] == "mounted_view"
            and endpoint["permitted"]
            and endpoint["transaction"] == "current"
        ):
            try:
                value = observe(endpoint["id"])
            except OSError:
                return "unknown"
            return "visible" if value == request["target"] else "different"

    return "unknown"
