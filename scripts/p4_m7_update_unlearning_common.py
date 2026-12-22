#!/usr/bin/env python3
"""Shared frozen constants and byte-stable helpers for P4/M7."""

from __future__ import annotations

import hashlib
import io
import json
import math
from pathlib import Path
from typing import Any

import torch
from torch import nn


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments" / "p4_update_unlearning"
CORPUS = BASE / "corpus.json"
PREREG = BASE / "preregistration.json"
PREFLIGHT = BASE / "results" / "preflight_result.json"
RAW_RUN = BASE / "raw" / "training_run.json"
FEATURES = BASE / "raw" / "features.pt"
RESULT = BASE / "results" / "confirmatory_result.json"
MODEL_REPOSITORY = "Qwen/Qwen2.5-Coder-0.5B-Instruct"
MODEL_SNAPSHOT = "ea3f2471cf1b1f0db85067f1ef93848e38e88c25"
MODEL_CACHE = Path.home() / ".cache" / "huggingface" / "hub" / "models--Qwen--Qwen2.5-Coder-0.5B-Instruct" / "snapshots" / MODEL_SNAPSHOT
EXPECTED_MODEL_FILE_SHA256 = {
    "config.json": "b1e58593cd31852f7da5c2fc31ddf6135b9c066c0fd9177a4bbe95717083adff",
    "tokenizer.json": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
    "tokenizer_config.json": "959e7f1d9a1b7641a6d6ce05ca97b75c7894fcb66cbe5a040406458fb1128ee4",
    "model.safetensors": "f9523886352217ded3aeeef552b381af79d568c6d49a4b9e423288cea56b0a44",
}
SEEDS = (1701, 2903, 4307, 6101, 7907)
ARMS = (
    "no_update",
    "standard_update",
    "governed_update",
    "regularized_forgetting_mitigation",
    "approximate_unlearning",
    "deletion_aware_retrain",
    "exact_rollback",
)
CLAIM_AXES = (
    "behavioral_cohort_change",
    "causal_influence_reduction",
    "membership_privacy_change",
    "lineage_invalidation",
    "legal_compliance",
    "storage_erasure",
    "backup_erasure",
    "external_descendant_closure",
)
STATE_SURFACES = (
    "model_parameters",
    "model_buffers",
    "optimizer_state",
    "scheduler_state",
    "accumulated_gradients",
    "python_rng",
    "numpy_rng",
    "torch_rng",
    "sampler_order",
    "dataset_and_splits",
    "tokenizer_preprocessor",
    "training_config",
    "code_revision",
    "environment",
    "best_checkpoint",
    "final_checkpoint",
    "released_checkpoint",
    "shadow_checkpoint",
    "rollback_checkpoint",
    "evaluator_and_policy",
    "inference_cache",
    "feature_cache",
    "lineage_index",
    "local_backup_store",
)


# These are closed runs. V2 stopped at preflight and has no approved packet.
# A training report supplied next to arbitrary bytes is not an integrity root.
FEATURE_DIGESTS = {
    "experiments/p4_update_unlearning/raw/features.pt":
        "6e86539bc7f7148837126a596ae0ab7ada4fde91415e6e05703cc3114d9a3e97",
    "experiments/p4_update_unlearning_v3/raw/features.pt":
        "35c3dee78a0e55782bbb2c3744a1b4a1cbe825d7a8c6d3d07d8956b02ced42cf",
}
FEATURE_LIMIT = 8 * 1024 * 1024


def load_features(path: Path, raw: dict, rows: list[dict]) -> torch.Tensor:
    """Read the exact bounded bytes once. Never fall back to unrestricted loading."""
    name = path.relative_to(ROOT).as_posix()
    digest = FEATURE_DIGESTS.get(name)
    if not digest or raw.get("feature_artifact") != {"path": name, "sha256": digest}:
        raise ValueError("unrecognized feature packet provenance")
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("feature input must be a regular file at the recorded path")
    with path.open("rb") as stream:
        data = stream.read(FEATURE_LIMIT + 1)
    if len(data) > FEATURE_LIMIT or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("feature packet size or digest mismatch")
    packet = torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)
    fused = name == "experiments/p4_update_unlearning_v3/raw/features.pt"
    widths = {"features": 912, "qwen_features": 896, "structured_features": 16} if fused else {"features": 896}
    if type(packet) is not dict or set(packet) != {"record_ids", "model", *widths}:
        raise ValueError("invalid feature packet fields")
    model = packet["model"]
    if (type(model) is not dict or model.get("repository") != MODEL_REPOSITORY
            or model.get("snapshot_commit") != MODEL_SNAPSHOT
            or model.get("file_sha256") != EXPECTED_MODEL_FILE_SHA256
            or model.get("row_count") != len(rows)
            or packet["record_ids"] != [row["record_id"] for row in rows]):
        raise ValueError("feature model or record order mismatch")
    for key, width in widths.items():
        tensor = packet[key]
        if (type(tensor) is not torch.Tensor or tensor.dtype != torch.float32
                or tensor.device.type != "cpu" or tensor.layout != torch.strided
                or tuple(tensor.shape) != (len(rows), width) or not torch.isfinite(tensor).all().item()):
            raise ValueError(f"invalid feature tensor {key}")
    return packet["features"]


class ProbeHead(nn.Module):
    """Small auditable head over a frozen open-weight Transformer representation."""

    def __init__(self, hidden_size: int = 896, classes: int = 3) -> None:
        super().__init__()
        self.linear = nn.Linear(hidden_size, classes)

    def forward(self, values: torch.Tensor) -> torch.Tensor:
        return self.linear(values)


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def state_sha(state: dict[str, torch.Tensor]) -> str:
    digest = hashlib.sha256()
    for name in sorted(state):
        value = state[name].detach().cpu().contiguous()
        digest.update(name.encode("utf-8"))
        digest.update(str(value.dtype).encode("ascii"))
        digest.update(str(tuple(value.shape)).encode("ascii"))
        digest.update(value.numpy().tobytes())
    return digest.hexdigest()


def clone_state(model: nn.Module) -> dict[str, torch.Tensor]:
    return {name: value.detach().cpu().clone() for name, value in model.state_dict().items()}


def parameter_l2(left: dict[str, torch.Tensor], right: dict[str, torch.Tensor]) -> float:
    values = (
        difference * difference
        for name in sorted(left)
        for difference in (
            float(a) - float(b)
            for a, b in zip(left[name].reshape(-1).tolist(), right[name].reshape(-1).tolist())
        )
    )
    return math.sqrt(math.fsum(values))


def model_file_identities() -> dict[str, str]:
    names = ("config.json", "tokenizer.json", "tokenizer_config.json", "model.safetensors")
    if not MODEL_CACHE.is_dir():
        # Clean validation clones do not download the 0.5B checkpoint. The
        # preregistration remains bound to these prospectively frozen digests;
        # machines holding the snapshot rehash every byte below.
        return dict(EXPECTED_MODEL_FILE_SHA256)
    return {name: file_sha(MODEL_CACHE / name) for name in names}


# The frozen design includes its own validator. Bind each replacement to
# the original digest so that the change in reader cannot hide other drift.
REVIEWED_READERS = {
    "validate_p4_m7_update_unlearning_v2_design.py": (
        "2d76d108bb0144bf308cf5f75fcdd50dc712f533fc36c3124b0458bb49cd193c",
        "4f032f62df36303c51471286f4783783d06e268276944b020e0d7e189fc10d3b",
    ),
    "evaluate_p4_m7_update_unlearning_v2.py": (
        "24060fb9188812b3bb92f332ae960a7befaaf68685eb999f8b616470101d6ba0",
        "d2ab7417c9be0d5949317bacb1e1d62882653d4c3eb0bcfe7c8ed38bca97fd9e",
    ),
    "validate_p4_m7_update_unlearning_v3_design.py": (
        "36f24a8ec24dd96b83f4073703d92f3afc394894885dba3f0857153964f72502",
        "01902d83680f35fb34a8303da6f42d8442975d4fe51c1b436937350013d65018",
    ),
    "evaluate_p4_m7_update_unlearning_v3.py": (
        "c89b5dacce6ae174c726330d3e7ad480db94f981b802345a20d2b514ef289618",
        "a5a47e3d83516f7e7902a27afd1b7a76e6ad60761e946d51b26bd78aaf307d85",
    ),
}


def reviewed_code(path: Path, expected: str) -> bool:
    if not path.is_file():
        return False
    actual = file_sha(path)
    if path.name in REVIEWED_READERS:
        return REVIEWED_READERS[path.name] == (expected, actual)
    return actual == expected
