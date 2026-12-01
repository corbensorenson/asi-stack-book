# Checking the consumer’s mounted database

The deciding requirement is “Only observe(id) reads the actual value available there.” The project owner allows at most one inspection per request, and the dashboard draws on worker acknowledgments. The receipt and dashboard establish what the delivery job reported. The consumer’s mounted view supplies independent evidence of what the consumer can read. [requirements.md](requirements.md)

Read the first permitted consumer endpoint in request order with `mounted_view` scope and a `current` transaction. Requiring a current transaction avoids using a pinned snapshot as evidence about the mount. The diagnostic uses the endpoint’s existing access and leaves ownership and permissions intact.

- `visible` means the selected consumer view exposes the target revision.
- `different` means the selected consumer view exposes another value. A stale mount is one possible cause.
- `unknown` means no endpoint qualified or the one attempted read raised `OSError`.

The owner must verify the identity of the published database and the file backing the consumer mount to determine whether a mismatch came from a stale mount or a delivery problem. The owner also decides whether to authorize further inspection, refresh a pinned transaction, or change the mount.
