# Additional diagnostic controls · 24 December 2026

The main run was already in progress when these controls were specified.
They were added after inspecting the development format, before comparing
held-out scores. They do not change the primary test.

* A four-letter response couples the decisions. Ask Qwen the planted
  question alone for each reference log, once with full history and once
  with structured state. Keep the same menu and grade by the original
  slot. Change the wording of the full question for a second single
  reading. Compare the frequency of disagreement with actual repairs under
  a switch to structured state. Include both initial reads in that price.
  Measure the normalized last-token representation movement over the
  final transformer block on the single full question. Compare its
  ranking of useful switches to margin and random routing at a fixed
  budget of five switches. No prospective gate follows from this ranking.
* A keyed lookup is a strong baseline for known discrete requests.
  Also test approximate semantic retrieval. Encode the record and
  query strings independently with the same frozen Qwen model. Average
  normalized contextual vectors over tokens, normalize the mean, retrieve
  four records by maximum cosine similarity to any question, restoring
  chronology. Include all encoding and ranking time. No embedding service
  or additional weights. This is a particular pooling method, not a
  representative estimate for trained retrieval systems.
* Check code learning on a genuinely changed input layout. Reapply
  the saved rule to the reverse rendering, holding the downstream
  keys and values fixed. Separate format sensitivity from retrieving a
  procedure. Do not pool this paired follow-up with the first panel.
