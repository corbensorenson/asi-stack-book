"""Compare live projections with retained packets plus explicit editorial decisions.

The projections reuse historical schemas in memory. Never serialize them as
renewed reviews or treat any historical reviewer as signing current text.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from repository_custody import historical_bytes
from retained_chapter_reviews import compare_chapters
from visual_chapter_source import canonical_chapter_sha256, canonicalize_chapter_source

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "evidence_quality/chapter_review_comparison_2026_12_13.json"
REVIEW_SHA256 = "63c19a0a2d5d6a6ff5b103bbe591ebc604cb6f818ff6d5e77a6b7039bb9cc2c3"
JULY = "332434e58144fe971cda7f380e8df9b7c5ebb29b"
WORLD = "governed-world-models-and-reality-grounding"
WORLD_VERSION = "5fc3ddd7ec4e424ecfe8a454d3845b3c99742790"


# Compared against 3fa7e116c. Exactly one status row points to last_updated.
# Keep both exact digests. Any subsequent prose or metadata edit needs review.
STATUS_ROW_SUCCESSORS = {
    # adversarial-machine-learning-and-model-attack-surface
    "7bccb2097974fc89ac28e0e52c675158a62b50b61c4a7536ea802ef084d3da2d":
        "9fc1753b8d2040ae7fc5923ad10eb1e56f0ff39ae259a45183ee8b186bcc5d97",
    # ai-deployment-transition-distribution-and-human-agency
    "6f5a248c177897eb7ac67228b84d0ab6523c8949158d913385b9fd35edfe1044":
        "1f4f10265727650c375a521e500b0b57e4f019dbbfa681e48f8d0caf6ca6df3d",
    # autonomous-replication-proliferation-and-containment
    "4be1b4d19130ec8063fcce19045f701bde017c313aaf95cab4ac9181fec9e135":
        "ea00de72d8ab81abc239a2b95d0590c968914906226762b99ee0453cc0a9f68d",
    # confidential-and-verifiable-ai-computation
    "026316ecb6b7e7eccdaca74e88160a6b09806d6456d39290e186db9bd7ee6cc8":
        "1011d754bc530d4ef8cc62c0cfb5572d59bab2beecb4c568f9be2aa16255fd49",
    # content-authenticity-watermarking-and-synthetic-media-integrity
    "4c9a70637eaa48db307e1b9233688d8561bb067222eb6cae62d3729a96b5813d":
        "6eb4b8888bbbe1aaba3495535e9317ba41186449c227a2adb76ff0fc3c8abb68",
    # data-engines-continual-learning-and-unlearning
    "3ecdb7bcda6543a36ca1a4ae95e095f4ed1cb6d880af78d37674153d39a84508":
        "3d3059d3321fd3aa5e7ff362dd5ab8a5734e0f1aac9eabd5e595aa87fcd3bbf8",
    # durable-semantic-memory-and-knowledge-lattices
    "fa1ab86a83d6397789e50c9f6dba9d9f3a78dbc25c065bccc735fe757a7a916a":
        "7bde2b05d599c1d6d9c6555fc3054472f69bc195b0ddd9fbccbd3b0f64d9664b",
    # executable-specifications-and-lean-proof-envelope
    "4b0e8734a4c2041c4d382f3546d6f00ac2919710e28b4a779e67ccea0bf35e74":
        "34c4249e3b6437fa1562facdc532eca9c558822d48cb7a6e1ff0c6b552159859",
    # governed-model-training-distributed-optimization-and-scaling
    "a229e62505a613c213e57378b244496555368dc4eba0cddf29c50a32fcba3ad5":
        "cbbf9c3dab005bdd469cf021adc2d5dfae37ed36617cce3029ae7f58122a0bcd",
    # governed-objective-formation-value-learning-and-goal-integrity
    "a24aefc2481655dbf6fdffc15b30b72699e632bc7c69955d49d17ac6d37aaacf":
        "073a44b8b9649aaa1e227830b4d8d0bab5b5253600a3417165a69ac437433aa2",
    # governed-operations-incident-command-and-graceful-degradation
    "113cdfec8810fb5499312bb0819e8297025bad36b0974c0f50445c59eac6c6bc":
        "e60081456d376dc58e06aff4fdfc2aaaffd131e8090df9f577b724e6908938cd",
    # governed-world-models-and-reality-grounding
    "b70f81fdf25706192888f1912e9e1627355df8336d7e789636e417bae1e771cc":
        "6f3f3ea5a439bbd5d2326a225e8a5e10e29d6f247bfab853e5f248e8aaa17dc5",
    # human-ai-communication-persuasion-and-epistemic-security
    "7deffbd73c1c411f409e3f99eebd6bd603091baf3674f9c8e7d8fae108d46d7e":
        "67d50690009199f18e0e23b53a0e2e9f64ba17f2c11945299fb0cbe685b13574",
    # human-ai-symbiosis-neurotechnology-and-cognitive-sovereignty
    "718f5b7a46eccd299c8bb22ff88ff226d7422704a0c6f14e5a979d9d5f187482":
        "b0e33f5aa9b86526e391ea5b9c4c670bcc95d40cc1b20aff771b78d003fbb3a1",
    # human-factors-and-meaningful-control-in-oversight
    "1b2ac17679b497e11ed17f06500949364c4d1e0c1fa99f36a8d1af7f666b3e73":
        "2332f717f7984b6c6bc4dab5fd6fa2e1711cb6945ae492bcfe5b4307e89fbcff",
    # institutions-international-coordination-and-public-legitimacy
    "0bc44ef6bf959d2fe88d8a18fef6aeb2fbd884db4176d7f5176a6d62be0bb5b3":
        "b1b712b131d86f3be64fe9a9e6c1d34e8b7a93bd768a4d938556fe06b7838901",
    # learning-theory-generalization-and-scaling-science
    "641a9aaa4b61e781035f820565f602690cfae48d42755f9ee7cb12d3a88f884c":
        "ae256121822554a82b5c42a90e65af12f3d00721b4ee444b016af38258437b2b",
    # military-ai-autonomous-weapons-and-strategic-stability
    "e4cf687a5070d300126d5761a587fa5169a73d816e95c6c990ffff786b317962":
        "61d1f1705d73eca8e75ad1274fe8a42f89e069a90f27354a4c63bcce0fe20a56",
    # physical-compute-infrastructure-energy-and-environmental-constraints
    "34dcf2a063af3e45ffd923b4e1c733b37d9120f3462a7eadb1f7cacd83c28ec5":
        "333b620e1ba5e8dd056447a4bcd3941ef98d704668e459f7d130230c500230a7",
    # relational-dimension-compilation-and-polyadic-cognition
    "b52b873a56bf256c0953d80609487d6e6a717dceaa690d4a23df5a97e96d6dda":
        "b9479da7fbf830a8d0ca6f743eca8b26aa805ac997f3e3dbc212e83809e6a66f",
    # scientific-discovery-and-experimental-governance
    "c261d2caea05a339e4683b26ce517ff68a93a2a12bc6350907c77a0ff7b34a6d":
        "bedd22218dca12ae4c8db4998a56d1d87da9ac4040a3d0b68ebef9b224ac5c08",
    # societal-resilience-and-misuse-defense
    "eb92fd2b400b9f6895f88934909b4dd7557858ef1fd44ed76381d5e59cf37ad3":
        "da421968ca21bd2181002afaa024243731185debc11f08311569ffc03d68fafe",
    # white-box-evidence-interpretability-and-activation-governance
    "9712271de253f966035f04f7d9131923b3313d48d8891d453972a79472d0f53a":
        "89fba14a690ba425da6ac09ef244c593b61c23712bbdd624d4911f41b7a3284a",
}


def december_19_readings() -> dict:
    raw = (REVIEW.parent / "chapter_review_comparison_2026_12_19.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "1299ab510075610fd50ed3ee265d1c7d4322578e54eb82146952dbfb916cd7f3":
        raise ValueError("December 19 comparison changed. Review the new decisions.")
    return json.loads(raw)["chapters"]


# Only these exact revisions were compared with the last-shift prompts.
SHIFT_READINGS = {
    "b1b712b131d86f3be64fe9a9e6c1d34e8b7a93bd768a4d938556fe06b7838901":
        ("c94fe45cc6b6848df5bed528973a811ac5f379ab912451aabf35ad8d325d50f2",
         "A delivered LS-19 ticket leaves the forum disputed. The public board criteria remain open."),
    "735c19f3bc9db50f5ccec62aa66ec7dcf992c1ce5ad3a284593ecaf60d55630d":
        ("01b1f49e2587c9dff28552056cbd5bb809117d1d8bf13f25b5a1e98155b82b4c",
         "Changing one field in the supplied probe list measures no checkpoint resumption."),
    "efe95b09614a4250f343d2b4d8d361fa7dbe75f26568c094f04afb693587ce05":
        ("ca14531cf91ead2ddcfce76f63b901e17802b1ce76326fdccc50c522494ef799",
         "The family prompt adds no project observation or change to the eight-project comparison."),
    "d86eede245829b115c6a0e70526097f8021f9d14101ddf37066027c8ba13903a":
        ("96195289305aecdce353e8e108ef72c139937deec9eb6194f4935bf472e87481",
         "The dispatch rule assigns priority in a fixture. It cannot establish sensor calibration or error independence."),
    "6f3f3ea5a439bbd5d2326a225e8a5e10e29d6f247bfab853e5f248e8aaa17dc5":
        ("0fef20d891d5871878bf4370ca3c23d92e65558c8f99d550b4fe921bb1009131",
         "The paired worlds separate a permitted observation from prediction. Intervention evidence remains unresolved."),
    "a01c176b8d129928ff92748aab1d589b7b074077fb59d373a225cff27cbab855":
        ("09c3c644f35e55ba612796db9c8e1b8fcf1d9d9647514416eb90cd549147c19f",
         "Two unavailable resources supply no operational witness for a technical adapter."),
    "e60081456d376dc58e06aff4fdfc2aaaffd131e8090df9f577b724e6908938cd":
        ("6f8329198b662bfbeace2f0b8c5d20299857bd008103c864d4530e99d92d32f3",
         "Status recovery is an exercise. The burden of proving timely rider receipt still stands."),
}


# Compared after inserting the five audience routes.
PATH_READINGS = {
    "ca14531cf91ead2ddcfce76f63b901e17802b1ce76326fdccc50c522494ef799":
        ("1b2c77aef40f3b37775daee8111502e28e956e6442f2d377242b8d25d522b51a",
         "The research path points back from the independent unit choice. The paired split and project arguments stand."),
    "0fef20d891d5871878bf4370ca3c23d92e65558c8f99d550b4fe921bb1009131":
        ("05df03f1348852497986213f9fa60832103992eff52b3f88d06ff7fb039adbd8",
         "The researcher return link changes neither the intervention nor the earlier grounding judgment."),
    "bedd22218dca12ae4c8db4998a56d1d87da9ac4040a3d0b68ebef9b224ac5c08":
        ("ba7a03c3418e72c6627f3c08127d4d18be570559067d991486a16bc22fe62f8a",
         "The return link adds no new Atlas data. The correction is still retrospective."),
}


# Successors to the independently pinned input at 9f8d339b7. Each entry
# covers a lesson and any moved implementation conditions and confers no new empirical support.
TEACHING_READINGS = {
    # dangerous-capability-domains-and-misuse-uplift
    "a7eebd614408f82aea2cdd2334d83c60401c7bf4169482d56cab4c73b6771e16": (
        "a4736e068b962b1c882f7f0a6865b48134a63913d94c69b30d66f9374ca255ca",
        "Net change uses the four switched labels. Sorting precision does not estimate sensitive uplift."),
    # military-ai-autonomous-weapons-and-strategic-stability
    "61d1f1705d73eca8e75ad1274fe8a42f89e069a90f27354a4c63bcce0fe20a56": (
        "783c042cdc986307237058b459eb49aafcff4f64a3f324ebedbbec684d39c54e",
        "The fictional print deadline separates a timely veto from redress. Neither institutional source times this office."),
    # human-factors-and-meaningful-control-in-oversight
    "2332f717f7984b6c6bc4dab5fd6fa2e1711cb6945ae492bcfe5b4307e89fbcff": (
        "a5b1f1338a106428a79af79acdaab9239ec25e1ed600472a5a877882550960dd",
        "Moving the criterion can raise both rates at almost unchanged sensitivity. Automation and the timer still need separate comparisons."),
    # human-ai-communication-persuasion-and-epistemic-security
    "67d50690009199f18e0e23b53a0e2e9f64ba17f2c11945299fb0cbe685b13574": (
        "1ad0e8fe622d4cd3850117b69ad9016ed559ebe63b4da9005b079b876e8b521b",
        "Agreement odds and untied wins describe debates. A voluntary refusal test remains a proposal."),
    # inner-alignment-mesa-optimization-and-learned-objective-integrity
    "d142479242723343b7c4de3fe77840bf1bef28c9cff3b578e6926699f9bffb95": (
        "c52f14424786aa91c71be0360ea4f9337415b4a9cb6abf3c7749c59334716e18",
        "The heading and unreadable alternatives tie in accuracy but disagree on the crossed inputs. No private goal is inferred."),
    # governed-objective-formation-value-learning-and-goal-integrity
    "073a44b8b9649aaa1e227830b4d8d0bab5b5253600a3417165a69ac437433aa2": (
        "b166a75e03feae90fba2a036b797502f8b2b25624ff90de97edf15032c744bf4",
        "The option calculation prices review before the lease ends. A preference score conveys no new permission."),
    # institutions-international-coordination-and-public-legitimacy
    "c94fe45cc6b6848df5bed528973a811ac5f379ab912451aabf35ad8d325d50f2": (
        "c22fb377d28008240ee4d4eedc4cb6e8237b6d65374ef63b261ec661097bb55e",
        "Inspection, confidential reporting and corrective powers belong to different institutions. The recount rule is fictional."),
    # societal-resilience-and-misuse-defense
    "da421968ca21bd2181002afaa024243731185debc11f08311569ffc03d68fafe": (
        "cda00fd9e248a318185d137ccc983bb39419a01811bd076e2100fa6b37d252fc",
        "Service continuity, dated software remediation and compensation remain distinct in the company account."),
    # adversarial-machine-learning-and-model-attack-surface
    "9fc1753b8d2040ae7fc5923ad10eb1e56f0ff39ae259a45183ee8b186bcc5d97": (
        "67289b5cd94ffa4a45c9ac099a45dc007ffe359cc356ab9b64028faeaec2d3d3",
        "The palette example counts misses separately from false alarms, without claiming a live defense."),
    # privacy-data-rights-and-information-flow-governance
    "9afd4169defdd29b075a249e4356d68ff2684839dfdd2cc3b641660fdfe5030b": (
        "a0d856d131f29d47553133f14d6c470ac7a697621cfedc39531c4f1a9c22f066",
        "A probability ratio and an estimator's change on deletion answer separate questions. Neither records erasure."),
    # confidential-and-verifiable-ai-computation
    "1011d754bc530d4ef8cc62c0cfb5572d59bab2beecb4c568f9be2aa16255fd49": (
        "15b38fcfd61a3745b26232fab6af93cf5278b7faa726c17648b3061d9ed6ebfc",
        "Environment measurement, summation proof and recomputation all leave the eleventh row unsettled."),
    # open-weight-release-and-post-release-control
    "be60b3cb61ecad81337eedd93791eacf3738147b7b3ddd349bdd2f76e8ae4974": (
        "91e5cde17ea26253a77e44006afabf731c46a464a9807277214ebd20d462cd2d",
        "Disabling a link ends access through that route. The example tracks the outstanding downloaded copy separately."),
    # autonomous-replication-proliferation-and-containment
    "ea00de72d8ab81abc239a2b95d0590c968914906226762b99ee0453cc0a9f68d": (
        "044fddc1340ed26e780a42d6185834513af1eb5db6e2c0e45e30136ca80a3fee",
        "The aggregate benchmark and an approved archive do not establish independently continued service."),
    # perception-sensor-fusion-and-observation-trust
    "96195289305aecdce353e8e108ef72c139937deec9eb6194f4935bf472e87481": (
        "2a59a3cbd18f92447ed9fe2308080d7848b0976cf441f2d44d1639e08d23294a",
        "Averaging divides only the private contribution. The calculation assumes centered independent components."),
    # governed-world-models-and-reality-grounding
    "05df03f1348852497986213f9fa60832103992eff52b3f88d06ff7fb039adbd8": (
        "f720e26ccefcc19c91b19be4398100553ac6ccc7c31cb68233516c8b1f6f0d53",
        "Both causal worlds fit the same four rows. Their reversal predictions split and neither identifies an actual intervention effect."),
    # durable-semantic-memory-and-knowledge-lattices
    "7bde2b05d599c1d6d9c6555fc3054472f69bc195b0ddd9fbccbd3b0f64d9664b": (
        "cba7c9467b4e783d689a51d3b7bdbf5b3fd713fe32422c0024496edbd1a8556f",
        "The version check spends four probes to avoid one stale use. Its assumption about complete dependencies is explicit."),
    # human-ai-organizations-delegation-and-accountability
    "6c6d6b5ffb71a94d9207916a0cbf1a00c71dd26393d7fa34fa39f09e131364f7": (
        "6f47936f7b39c4e234273ba7453fbbd8d840ee8bd4ea6fd37ceec38891ba710b",
        "The fare dispute motivates separating a public correction from a purchase remedy without generalizing the ruling."),
    # human-ai-symbiosis-neurotechnology-and-cognitive-sovereignty
    "b0e33f5aa9b86526e391ea5b9c4c670bcc95d40cc1b20aff771b78d003fbb3a1": (
        "235adc386f6e1049eee4142353f883944ba077f4fe34358309ec1884d35d5614",
        "The team improves on one member and loses to the stronger one. The meta-analysis uses standardized effects."),
    # ai-deployment-transition-distribution-and-human-agency
    "1f4f10265727650c375a521e500b0b57e4f019dbbfa681e48f8d0caf6ca6df3d": (
        "1f5cffe287188611f76ca6071d9868bd28839b613e013e5d59a03773cfd4076b",
        "The labor-hour example charges transferred review. Employment exposure is kept separate from measured productivity."),
    # embodied-agency-real-time-control-and-physical-safety
    "1234e15bd78a0cffa7cc0e1ea5a293af5764680a34815ecb1723026b6b839a39": (
        "aa184d364d7ff3769c4f5a976c89bc0ca785598f2de0053cf09e7ee5395cbb92",
        "The phase calculation holds crossover fixed and approximates sample delay. It certifies no physical controller."),
    # multi-agent-dynamics-collective-intelligence-and-systemic-risk
    "21af6622bf198d67b9522788bd74348b626306ed1036b1e2713012cab73404f0": (
        "5f5fb25c0d068278bd27db1291e95a1c117e66faa9c644d3ab61440a87070d90",
        "The congestion game separates private incentives, total wait and shared infrastructure. No outage probabilities were measured."),
    # relational-dimension-compilation-and-polyadic-cognition
    "b9479da7fbf830a8d0ca6f743eca8b26aa805ac997f3e3dbc212e83809e6a66f": (
        "a8b11dc8a9b7973d05204a0e7359a3ad7519f812360e18e747f85de596d39916",
        "Matching pair counts lose parity on the displayed triples. A simpler bit is sufficient for this family."),
    # governed-model-training-distributed-optimization-and-scaling
    "01b1f49e2587c9dff28552056cbd5bb809117d1d8bf13f25b5a1e98155b82b4c": (
        "5af779789b4003b19cf9d9aa92375f6796c75c868ff14d5fa515fc5011b25bc0",
        "Restarts diverge on velocity, input cursor and random sign. The three steps are a scalar exercise only."),
    # learning-theory-generalization-and-scaling-science
    "758391adbee1ae655e1fe04c6e14a8b2cfe7f9b1b732a34550b682e0af830f26": (
        "604b32d4b36b73044362c965edb2077329a7572629478c3e80becee16f407141",
        "The flat forecast wins the retrospective split. Omission sensitivity is distinct from a confidence interval."),
    # physical-compute-infrastructure-energy-and-environmental-constraints
    "333b620e1ba5e8dd056447a4bcd3941ef98d704668e459f7d130230c500230a7": (
        "96c18366ae7fbeed805a3ba976025d63e841d18d741dda1d8de2dd42b23fbbe1",
        "The worksheet varies published modeled energy rates and a hypothetical success denominator, without local energy claims."),
    # executable-specifications-and-lean-proof-envelope
    "09c3c644f35e55ba612796db9c8e1b8fcf1d9d9647514416eb90cd549147c19f": (
        "a7fcde477c34ff7fb46a72711e45bdb16e8aa6da2f5faa309547a47a9ea52a91",
        "The observed-object change separates a proof about flags from a scoped receipt. The 128 combinations leave the interruption gap open."),
    # white-box-evidence-interpretability-and-activation-governance
    "89fba14a690ba425da6ac09ef244c593b61c23712bbdd624d4911f41b7a3284a": (
        "29f6e44dba433118ad4f7437fa4f852a021608e6d9096fcf4a284f90beaf9a31",
        "Reading a redundant color coordinate and intervening on it lead to different conclusions. The held-out renderer shift is constructed."),
    # content-authenticity-watermarking-and-synthetic-media-integrity
    "6eb4b8888bbbe1aaba3495535e9317ba41186449c227a2adb76ff0fc3c8abb68": (
        "0b5850017283e6a22ce3fc94be151ce22f5c58a1ba918f7f4f5e5c056cd8baa3",
        "The detector calculation changes prevalence at approximately equal rates. No performance estimate transfers to a live stream."),
    # governed-operations-incident-command-and-graceful-degradation
    "6f8329198b662bfbeace2f0b8c5d20299857bd008103c864d4530e99d92d32f3": (
        "b5137beb7d101d5e0813f2f381b567c6fdd60a36ed6e7291ade5e8d2def27bd0",
        "Timestamp intervals can overlap even with a trace link. The incident account and the delivery simulation remain distinct."),
    # data-engines-continual-learning-and-unlearning
    "3d3059d3321fd3aa5e7ff362dd5ab8a5734e0f1aac9eabd5e595aa87fcd3bbf8": (
        "b9ac1a079931533d597b53cdf93b1cc0f6006c3b35dcec0a0869b5cc53f7d16f",
        "Subtraction matches both fitted centers on the synthetic data. Matching just a subset of predictions would be weaker."),
    # scientific-discovery-and-experimental-governance
    "3fc2818d6f9d3136da91e13563ceb6fdd6504135e61a0b81bf6ad4f39a827ccb": (
        "c8c47086132362591c11ca4529ea61729e108e272b06e94a042b003fffadaaa5",
        "The register contains three authored cases. The 21-look calculation has separate hypothetical independence assumptions."),
}


def editorial_review() -> dict:
    raw = REVIEW.read_bytes()
    if hashlib.sha256(raw).hexdigest() != REVIEW_SHA256:
        raise ValueError("Editorial comparison changed. Review the decisions before accepting new text.")
    review = json.loads(raw)
    # Keep December 13 attribution on the original bytes. This later reading
    # covers the same five sections, with no new atom or proof decision.
    training = review["chapters"]["governed-model-training-distributed-optimization-and-scaling"]
    training["chapter_sha256"] = "8e37f5174bad09cf899e8b0fe44d9b93232ccbb460127780e5b6ed8837102e6c"
    training["reading"] += (
        " December 15 source correction. EGGROLL §4.2 shares base weights across"
        " different input rows. The arithmetic example gives no throughput evidence."
    )
    for owner, later in december_19_readings().items():
        for group in ("chapters", "owner_repairs"):
            if owner in review[group]:
                item = review[group][owner]
                item["chapter_sha256"] = later["chapter_sha256"]
                item["reading"] += " December 19 review. " + " ".join(later["basis"])
    # December 20 editorial comparisons. Each addition is a teaching
    # exercise. Keep all original packet identities and dispositions.
    training["chapter_sha256"] = "a229e62505a613c213e57378b244496555368dc4eba0cddf29c50a32fcba3ad5"
    training["reading"] += (
        " December 20. The two-desk curriculum varies a query order and"
        " supplies the mapping. Its 180-question tie leaves the checkpoint"
        " restart boundary and all optimizer claims unchanged."
        " The added comparison separates candidate availability, hidden-grade"
        " selection, delivery and scoring. These are proposed measurements."
        " They add no evidence for faithful checkpoint resume."
    )
    envelope = review["owner_repairs"]["executable-specifications-and-lean-proof-envelope"]
    envelope["chapter_sha256"] = "4b0e8734a4c2041c4d382f3546d6f00ac2919710e28b4a779e67ccea0bf35e74"
    envelope["reading"] += (
        " December 20. The standalone choice theorem assumes feasibility."
        " It issues no evidence about the adapter, runtime or service and"
        " adds no manifest target. The original adapter objection stands."
    )
    for group in ("chapters", "owner_repairs"):
        for item in review[group].values():
            before = item["chapter_sha256"]
            if before in STATUS_ROW_SUCCESSORS:
                item["chapter_sha256"] = STATUS_ROW_SUCCESSORS[before]
                item["reading"] += " December 20. Only the redundant chapter date row changed."
    # The two teaching additions do not sign new observations on behalf of
    # earlier reviewers. Bind this reading only to the compared text.
    additions = {
        "cbbf9c3dab005bdd469cf021adc2d5dfae37ed36617cce3029ae7f58122a0bcd":
            ("735c19f3bc9db50f5ccec62aa66ec7dcf992c1ce5ad3a284593ecaf60d55630d",
             "The four-call example prices supplied mappings and labels. Checkpoint claims are unchanged."),
        "34c4249e3b6437fa1562facdc532eca9c558822d48cb7a6e1ff0c6b552159859":
            ("a01c176b8d129928ff92748aab1d589b7b074077fb59d373a225cff27cbab855",
             "The two-desk enumeration supplies no adapter or register observation. The objection remains."),
    }
    for group in ("chapters", "owner_repairs"):
        for item in review[group].values():
            if successor := additions.get(item["chapter_sha256"]):
                item["chapter_sha256"], reason = successor
                item["reading"] += " December 20. " + reason
            if successor := SHIFT_READINGS.get(item["chapter_sha256"]):
                item["chapter_sha256"], reason = successor
                item["reading"] += " December 20. " + reason
            if successor := PATH_READINGS.get(item["chapter_sha256"]):
                item["chapter_sha256"], reason = successor
                item["reading"] += " December 20. " + reason
            if successor := TEACHING_READINGS.get(item["chapter_sha256"]):
                item["chapter_sha256"], reason = successor
                item["reading"] += " December 22. " + reason
    december = json.loads((ROOT / "evidence_quality/december_24_readings.json").read_text())
    for group in ("chapters", "owner_repairs"):
        for item in review[group].values():
            if successor := december.get(item["chapter_sha256"]):
                item["chapter_sha256"], reason = successor
                item["reading"] += " December 24. " + reason
    # Compare the complete sections, including the prerequisites moved
    # under Interfaces. The initial packet and its judgments stay fixed.
    chapters = review["chapters"]
    for owner, section, condition in (
        ("perception-sensor-fusion-and-observation-trust", "channel-hypotheses-missingness",
         "The observation contract still limits which derived claims can update a controller."),
        ("embodied-agency-real-time-control-and-physical-safety", "barrier-shield-interlock",
         "The control lease still binds execution to the specific plant."),
    ):
        chapters[owner]["changed_sections"].append(section)
        chapters[owner]["reading"] += " Conditions moved into Interfaces. " + condition
    chapters["privacy-data-rights-and-information-flow-governance"]["reading"] += (
        " Read the condensed core together with Interfaces. Parties still include"
        " the affected group and the record still requires categories, sources and jurisdiction.")
    chapters["white-box-evidence-interpretability-and-activation-governance"]["reading"] += (
        " The core states the typed evidence requirement. Interfaces keeps checkpoint,"
        " tokenizer, population and evaluator bindings. A feature alone cannot license action.")
    return review


def require_projection(expected: dict, candidate: dict) -> None:
    # Compare JSON types too. Python equality accepts False for 0.
    if json.dumps(expected, sort_keys=True) != json.dumps(candidate, sort_keys=True):
        raise ValueError("Unreviewed change outside the recorded chapter and field comparisons.")


def verify_claims(packet: Path, candidate: dict, *, packet_digest: str, packet_commit: str,
                  round22: bool = False) -> None:
    raw = packet.read_bytes()
    comparison = compare_chapters(
        raw, candidate, packet_path=packet.relative_to(ROOT).as_posix(),
        packet_digest=packet_digest, packet_commit=packet_commit,
        exceptions={} if round22 else {WORLD: WORLD_VERSION},
    )
    review = editorial_review()
    expected = json.loads(raw)
    for row in expected["chapter_reviews"]:
        owner = row["chapter_id"]
        digest = review["chapters"][owner]["chapter_sha256"]
        if canonical_chapter_sha256(ROOT / "chapters" / f"{owner}.qmd") != digest:
            raise ValueError(f"{owner}: chapter has changed since editorial review")
        row["chapter_sha256"] = digest

    decisions = review["field_reviews"] if round22 else []
    if comparison["changed_claims"] != [
        {"id": item["id"], "changed_fields": [item["field"]]} for item in decisions
    ]:
        raise ValueError("Changed claim identities or fields differ from the editorial review.")
    approved = {item["id"]: item for item in decisions}
    for old, new in zip(expected["atoms"], candidate["atoms"], strict=True):
        item = approved.get(old["id"])
        if item:
            field = item["field"]
            value = new[field]
            if hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest() != item["current_value_sha256"]:
                raise ValueError(f"{old['id']}: reviewed {field} changed again")
            old[field] = value
    require_projection(expected, candidate)


def verify_maturity(packet: Path, report: Path, candidate: dict) -> None:
    for path in (packet, report):
        if historical_bytes(JULY, path.relative_to(ROOT).as_posix()) != path.read_bytes():
            raise ValueError(f"Retained July file changed: {path.name}")
    expected = json.loads(packet.read_bytes())
    review = editorial_review()
    replacement = review["specificity_review"]
    for group, decisions, path_key in (
        ("chapter_records", review["chapters"], "chapter_path"),
        ("accepted_existing_owner_repairs", review["owner_repairs"], "path"),
    ):
        for row in expected[group]:
            owner, path = row["chapter_id"], row[path_key]
            original = historical_bytes(WORLD_VERSION if owner == WORLD else JULY, path)
            text = canonicalize_chapter_source(original.decode())
            if hashlib.sha256(text.encode()).hexdigest() != row["chapter_sha256"]:
                raise ValueError(f"{owner}: cannot reproduce July maturity input")
            digest = decisions[owner]["chapter_sha256"]
            if canonical_chapter_sha256(ROOT / path) != digest:
                raise ValueError(f"{owner}: maturity input changed since editorial review")
            row["chapter_sha256"] = digest
            if owner == replacement["chapter_id"]:
                anchor, = (item for item in row["chapter_specificity_evidence"]
                           if item["anchor"] == replacement["retained_anchor"])
                anchor["anchor"] = replacement["current_anchor"]
    require_projection(expected, candidate)
