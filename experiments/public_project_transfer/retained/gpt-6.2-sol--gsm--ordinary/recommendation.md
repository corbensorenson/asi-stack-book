# GSM8K 6B accuracy recommendation

**Use 6B verification for accuracy on this file (`candidate`).** On all 1,319 questions, the official `is_correct` labels give 6B fine-tuning 286 correct (21.68%) and 6B verification 515 correct (39.04%). The gain is 229 correct answers, or 17.36 percentage points, above the five-point cutoff. Every question has a valid Boolean label for both models.

The result applies to the archived outputs in this file. The supplied documentation reports that the older calculator caused failures in roughly 1% of model samples. Serving cost is unavailable and is reported as `null`. [Upstream documentation](upstream.md#view-model-solutions)

Before switching production traffic, rerun both methods on the same questions with the intended serving configuration and the corrected calculator. Check that the paired accuracy gain still reaches five percentage points and measure serving cost per question.
