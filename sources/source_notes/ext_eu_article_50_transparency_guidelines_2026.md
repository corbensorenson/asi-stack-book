# EU Article 50 Transparency Guidelines

| Field | Value |
|---|---|
| Source ID | `ext_eu_article_50_transparency_guidelines_2026` |

## Source identity

- Source ID: `ext_eu_article_50_transparency_guidelines_2026`
- Publisher: European Commission
- Public source: <https://digital-strategy.ec.europa.eu/en/library/guidelines-transparency-obligations-providers-and-deployers-ai-systems>
- Published: 2026-07-20
- Reviewed: 2026-07-24

## Thesis

The guidance explains the scope and application of Article 50 transparency
obligations for specified AI interactions and AI-generated or manipulated
content. The Commission states that these obligations apply from 2 August
2026, with scope, exemptions, and transitional details that must be checked
against the exact provider, deployer, system, and content.

## Mechanisms

- machine-readable marking by providers;
- visible labeling by deployers in specified cases;
- disclosure for deepfakes and certain public-interest text;
- distinction between provider and deployer duties;
- evidence of compliance through appropriate technical and organizational
  measures.

## Evidence

This is current official guidance, not legal advice. It does not establish that
any project is within or outside scope, that C2PA or a watermark alone is
compliant, or that disclosure prevents deception. The underlying law,
guidelines, code, and transitional measures can change and must be checked at
decision time.

## Failure Modes

- treating every synthetic artifact as legally identical;
- confusing machine-readable marking with visible disclosure;
- assuming one actor owns both provider and deployer obligations;
- failing to preserve evidence through downstream transformation;
- stale compliance logic after guidance changes;
- technical marking presented as semantic truth.

## Book Chapters Supported

- Primary: `content-authenticity-watermarking-and-synthetic-media-integrity`
- Supporting: `institutions-international-coordination-and-public-legitimacy`

## Claims To Add Or Update

- Provider marking, deployer disclosure, machine-readable evidence, visible
  labeling, and legal scope should remain separately recorded.
- Technical marking alone establishes neither legal compliance nor effective
  user comprehension.

## Open Questions

- Which combinations of marking, labeling, and recordkeeping are adequate for
  each deployment?
- How should cross-jurisdictional and platform transformations preserve duties?
- What evidence demonstrates user comprehension rather than label presence?

## December 12, 2026 passage review

The [Commission publication page](https://digital-strategy.ec.europa.eu/en/library/guidelines-transparency-obligations-providers-and-deployers-ai-systems) identifies the guidance, timing and audience. The [Commission FAQ](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act) distinguishes a machine-readable marking from perceptible disclosure in its discussion of deepfakes. Check the particular content category and exceptions before drawing legal conclusions. The chapter proposes a comprehension test. It reports no observed success rate.
