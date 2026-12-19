# Maintained X Article Synopsis Contract

The local synopsis has a [maintained source and historical composer receipt](x_article_synopsis_completion.md).
The platform draft needs a new review before publication.

Owner: Corben Sorenson

Roadmap authority:
`docs/post_v2_3_claim_proof_and_sota_challenge_roadmap.md`, P9

## Purpose

Maintain one concise public synopsis of *The ASI Stack* for publication as an X
Article. It is a derivative of the evidence-reconciled living book, not an
independent manuscript or a marketing substitute for the book. It must help a
reader understand the architecture, the strongest results, the strongest
failures, what is formally versus empirically supported, and what remains open.

## Canonical artifacts

- Article source: `editions/x_article/asi_stack_synopsis.md`
- Manifest and staleness record: `editions/x_article/manifest.json`
- Primary header: `editions/x_article/asi_stack_synopsis_header.png`
- Header provenance and alt text: `editions/x_article/header_provenance.json`
- Optional platform fallback: `editions/x_article/asi_stack_synopsis_header.jpg`
- Publication or ready-not-published record:
  `release_records/<date>-x-article-synopsis-disposition.json`

Read the July disposition against the source it identified. Later edits to
the local text require a new comparison with the platform draft.

## Hard article gates

1. The first visible body line after the X-native title is exactly
   `https://corbensorenson.github.io/asi-stack-book/`.
2. Title, visible body, headings, captions, and footnotes total no more than
   9,999 words. The drafting target is 7,500–9,250 words.
3. Every substantive claim maps to a stable chapter/claim atom, current support
   state, evidence lane, artifact, and book anchor.
4. The article does not strengthen scope, independence, transfer, causality,
   certainty, safety, implementation, or SOTA status beyond the book record.
5. Decisive negative, null, narrowed, refuted, and blocked results are included
   when they change how a reader should understand the stack.
6. Formal theorem, executable conformance, empirical measurement, causal
   intervention, reproduction/transfer, source synthesis, and normative
   argument remain visibly distinct.
7. Repeated definitions, roadmap mechanics, count theater, hype, and details
   that do not change understanding or action are removed.
8. The canonical Markdown source, not the X composer, remains the editable
   source of truth. Any platform formatting delta is recorded.

## Hard header gates

- Exact dimensions: 2000×800 pixels.
- Exact aspect ratio: 5:2.
- Primary format: RGB PNG; JPEG fallback only when the current composer needs
  it.
- Essential content remains in a centered safe region and survives real
  desktop and mobile X preview crops.
- The visual represents a governed, layered AI architecture without implying
  that ASI, universal safety, or beyond-SOTA performance has been achieved.
- Provenance records the design brief or prompt, source/generation tool and
  version, rights state, dimensions, color mode, byte size, SHA-256, alt text,
  preview results, and any platform derivative digest.
- Alt text uses natural sentence structure, describes the image, and does not
  merely repeat the article title.

## X compatibility gate

On December 13, 2026, [X's Articles guide](https://help.x.com/en/using-x/articles)
listed several eligible subscription plans and organization accounts,
described rich formatting and audience selection, and explained that
editing a published Article takes it offline until republication. Treat the
word budget and header dimensions above as project requirements.
[The image description guide](https://help.x.com/en/using-x/write-image-descriptions)
gives a general 1,000-character limit. Neither guide establishes that this
account can enter and retrieve a description for an Article header.

This was a documentation check only. At the next authorized platform
review, check the guidance again and test the following in the composer.

- account eligibility and selected audience;
- full-body acceptance and rendered word/character behavior;
- top-link visibility and destination;
- heading, list, emphasis, caption, and link preservation;
- PNG/JPEG upload, crop, compression, and desktop/mobile preview;
- alt-text entry and readback; and
- draft, edit/unpublish, and publication behavior that affects maintenance.

Official references checked 2026-07-14:

- `https://help.x.com/en/using-x/articles`
- `https://help.x.com/en/using-x/write-image-descriptions`

The repository's 9,999-word and exact 5:2 rules remain binding even if X later
permits a larger article or a different image shape.

## Maintenance and staleness

The manifest binds the article and header to digests or stable identities for:

- `book_structure.json` and the summarized chapter set;
- the claim-atom registry and core evidence-quality vectors;
- cited proof/result/source artifacts and their chapter anchors;
- the latest public release identity and canonical live-book URL;
- the article source, rendered word count, claim crosswalk, header, alt text,
  and provenance; and
- the X help-page check date and composer-preview receipt.

The derivative becomes stale when any summarized chapter or claim is added,
removed, renamed, promoted, narrowed, deprecated, or refuted; a decisive result
or source changes; the public release identity or live-book URL changes; the
header changes; or X changes relevant composer/media behavior. Each public book
release must refresh and revalidate it or record an exact `not_refreshed`
disposition. A stale article must not be represented as current.

## Publication authority

Repository readiness and external publication are separate decisions. No
automation may publish, edit, unpublish, or delete the X Article without
Corben's explicit authorization for that mutation. P9 may terminate as
`ready_not_published`. If publication is authorized, the release record must
bind the X URL, audience, timestamp, source/header digests, composer preview,
and exact live-book destination.

## Non-claims

This contract does not prove a book claim, promote a support state, establish
X compatibility before the live preflight, grant media rights, create a header
image, publish an Article, or authorize account access.
