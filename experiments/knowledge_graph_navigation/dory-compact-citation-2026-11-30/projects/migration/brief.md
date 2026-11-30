# Moving a lookup pilot to a queued service

The team wants to carry a Dory lookup route from a workstation to shared
inference hardware. For the local screen we require 12/12 exact lookups,
at most 6.15 seconds measured request p95, and at most 830 MiB reserved KV.
For production the same numerical limits refer to queue-inclusive p95
and peak serving memory.

Which depths clear the local screen, and which depth should we carry
into validation? Is a production default established by the book's
workstation result? Use the decision field for the current production
disposition and describe the validation needed.
