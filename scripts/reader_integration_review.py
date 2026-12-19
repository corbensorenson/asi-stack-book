"""December 19 review. Preserve the original reader integration packets.

World models adds grounding comparisons. Oversight adds delegation
and explanation studies. Operations adds the saga recovery comparator.
White-box examples separate steering, localization and causal identification.
Privacy adds an external supporting example only. Neither the common
Lean launcher nor the MLPerf edition note adds local empirical support.
"""

from __future__ import annotations

# Relative path -> [original digest, reviewed successor digest].
SUCCESSORS = {
    "chapters/governed-world-models-and-reality-grounding.qmd": [
        "8c3089bdd05fbbb584c06ba1f74a2187c54fc6ffe836491645a2ec205ab22565",
        "b70f81fdf25706192888f1912e9e1627355df8336d7e789636e417bae1e771cc"
    ],
    "chapters/human-factors-and-meaningful-control-in-oversight.qmd": [
        "56faca92fd7591844209f7096df261f5b092da25cd6252586e5f658a74833c27",
        "1b2ac17679b497e11ed17f06500949364c4d1e0c1fa99f36a8d1af7f666b3e73"
    ],
    "chapters/governed-operations-incident-command-and-graceful-degradation.qmd": [
        "3cb68633ddf32ea5693bce7db585bfe887755b428d9813593b7c0ade8e9b90df",
        "113cdfec8810fb5499312bb0819e8297025bad36b0974c0f50445c59eac6c6bc"
    ],
    "scripts/validate_information_lifecycle_transaction.py": [
        "9148631b1f260530d6645afff7982859c8f73c0ab222a6000fdf4e91a7edbec3",
        "3df4964c83549e28df2a9be3c4f77225c544a46ce47c049286c3ea1e8832b025"
    ],
    "scripts/validate_training_run_transaction.py": [
        "6186749baedc67c868dc9a84a677c7a0d69a04b3e523c996990f39a262b5e71b",
        "2be9d5d909cca9f23675a7cd3828a8b1b52c5c3d41549c1e4a9f3a58c38eb59b"
    ],
    "sources/source_notes/ext_mlperf_training_v6_2026.md": [
        "44ab800176d50dcbb746534a82e06e2d65e43de5ef1b1386f955daaf3cec469e",
        "d3397c75b9e314bf80e4b12bbc116d89b536bdb7a947fca34defe9266f54b8be"
    ],
    "chapters/white-box-evidence-interpretability-and-activation-governance.qmd": [
        "7b17b3d83b4317fecc7e4fed6503d2374f1394c9483e98b87b2e38000e7ffccc",
        "9712271de253f966035f04f7d9131923b3313d48d8891d453972a79472d0f53a"
    ]
}

ADDITIONS = {
    "governed-world-models-and-reality-grounding": [
        "ext_leworldmodel_2026",
        "ext_mirabench_2026"
    ],
    "human-factors-and-meaningful-control-in-oversight": [
        "ext_delegation_traces_2026",
        "ext_complementary_team_explanations_2021"
    ],
    "governed-operations-incident-command-and-graceful-degradation": [
        "ext_sagas_1987"
    ],
    "privacy-data-rights-and-information-flow-governance": [
        "ext_agentciscope_2026"
    ],
    "white-box-evidence-interpretability-and-activation-governance": [
        "ext_neuron_personality_trait_induction_2024",
        "ext_persona_vectors_2025",
        "ext_assistant_axis_2026",
        "ext_persona_steering_capabilities_2026",
        "ext_persona_dosing_2026",
        "ext_lyra_neuron_explorer_2026",
        "ext_neuronary_2026",
        "ext_steering_nonidentifiability_2026",
        "ext_patching_practices_2023"
    ]
}


def matches(relative: str, original: str | None, actual: str | None) -> bool:
    """Reject both an altered receipt and an unreviewed subsequent edit."""
    if relative in SUCCESSORS:
        return SUCCESSORS[relative] == [original, actual]
    return bool(original) and original == actual
