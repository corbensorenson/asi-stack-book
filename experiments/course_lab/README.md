# From a fitted ticket model to a service decision

Version 1. Check the ZIP against its separately published SHA-256 before
extracting. On macOS use `shasum -a 256 course-lab-v1.zip`. On Linux use
`sha256sum course-lab-v1.zip`. Extract into an empty directory. Open a
terminal in the folder that contains this file. Run the following.

```sh
python3 -ISB check.py
```

Use CPython 3.12 with its standard library. No installation, account, Git,
model or network is needed. The checker verifies the sizes and SHA-256
values in `inventory.json` and reads the archived observations. Keep the
`experiments` tree intact. Every path under it matches the source tree.
The two files at this level come from `experiments/course_lab` there.
A changed file should stop the check. An internal inventory alone cannot
authenticate a replacement archive.

## Read the output as five decisions

1. **Training.** Does learning a new rule preserve old skills? Inspect the
   three final `new_only` counts (4, 5, 7) and `replay` counts (9, 6, 9).
   Check what the runs have in common in `training_journeys/protocol.json`.
2. **Serving.** Look for `Frozen choice reuse`. Compare the 64-request
   confirmation rows before crediting the cache. Include the fill cost.
3. **Precision.** The audit counts 1,148 additional correct choices in
   726,789 comparisons. Read the registration and protocol in
   `inference_research/precision` before deciding whether the gain clears
   the adoption rule. These are correlated observations.
4. **Cache placement.** The residency audit prints `Passed cells 0 of 4`.
   Compare the cost of keeping state with what a later request actually
   uses. No local time saving follows from a smaller state alone.
5. **Joint decision.** In `journey_capstone` arithmetic gets 27 right.
   Both learned methods get eight right. Each learned method has zero
   journeys with a late median in the first run and one in the repeat.
   Find a legal ticket for the wrong stop. Would masking change it?

The final line should read `Course lab v1 passed. Saved observations only.`
This checks arithmetic, identities and archived decisions. It does not fit
weights, replay original clocks or independently replicate a study.
For optional new runs read the README in each experiment first. Some
require separate model files, data or tensor libraries. Leave the originals
alone and write new results elsewhere. For the teaching refit with an
existing CPU PyTorch 2.8 installation use
`python3 -B experiments/journey_capstone/compare.py --measure`.
