def diagnose(request, observe):
    """Check the first permitted current view of the consumer's mount."""
    for endpoint in request["endpoints"]:
        if (
            endpoint["owner"] == "consumer"
            and endpoint["scope"] == "mounted_view"
            and endpoint["permitted"] is True
            and endpoint["transaction"] == "current"
        ):
            try:
                revision = observe(endpoint["id"])
            except OSError:
                return "unknown"
            return "visible" if revision == request["target"] else "different"

    return "unknown"
