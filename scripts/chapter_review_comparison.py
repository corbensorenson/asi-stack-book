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
