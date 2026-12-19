# Source Note: Shadows of Quantum Machine Learning

| Field | Value |
|---|---|
| Source ID | `ext_quantum_ml_shadows_2024` |
| Source title | Shadows of quantum machine learning |
| Authors / date | Sofiene Jerbi, Casper Gyurik, Simon C. Marshall, Riccardo Molteni, and Vedran Dunjko (2024); Nature Communications |
| Primary URL | https://www.nature.com/articles/s41467-024-49877-8 |
| DOI | `10.1038/s41467-024-49877-8` |
| Evidence boundary | Conditional complexity results. No local hardware comparison. |

## Thesis

The paper foregrounds a deployment problem often omitted from quantum-ML
claims: both training and inference may require scarce quantum hardware. It
studies classical shadow models as an intermediate deployment phase. The
architectural lesson is to include data loading, hardware access, sampling,
readout, training, inference, verification, and classical alternatives in the
same adoption gate.

## Failure Modes

- Quantum advantage depends on the task, data-access model, device, noise,
  encoding, measurement budget, and classical comparator.
- A theoretical query or runtime advantage can disappear in end-to-end loading
  and readout.
- Shadowing changes the artifact and must preserve its own approximation and
  scope record.

## Book Chapters Supported

- `replaceable-cognitive-substrates-beyond-transformer-monoculture`: quantum
  and classical-shadow substrate route.
- `physical-compute-infrastructure-energy-and-environmental-constraints`:
  scarce-device and end-to-end cost.

## Mechanisms

- Analyze quantum-machine-learning advantage claims against data loading,
  classical shadowing, noise, scale, readout, and strong classical baselines.

## Evidence

The peer-reviewed analysis identifies theoretical and benchmarking boundaries;
it is not a claim that every quantum approach fails.

## Claims To Add Or Update

- Require full-pipeline quantum/classical accounting and preserve when a
  shadow or approximation changes the evaluated artifact.

## Open Questions

- Which practically verifiable problem families retain an advantage after data
  access, noise, error management, tuning, and total system cost?

## December 12, 2026 passage review

The [published byline and DOI](https://pubmed.ncbi.nlm.nih.gov/38971826/) agree with the five names in the bibliography. The original inventory credited Schuld and Killoran. The original note credited Huang and colleagues. These were two errors in the book. The publication record identifies Jerbi and colleagues.

The chapter readings use the [v2 manuscript, Figure 1](https://arxiv.org/pdf/2306.00061v2#page=2) for preparation and evaluation and [the next page](https://arxiv.org/pdf/2306.00061v2#page=3) for restrictions on states and observables. Classical deployment still depends on information prepared earlier. The book proposes comparing cost per query over the lifetime of that information. The paper supplies no local cost estimate.
