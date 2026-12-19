"""One local input list for synopsis review, generation and change planning."""

from pathlib import Path


CROSSWALK = "editions/x_article/claim_crosswalk.json"
BASE_INPUTS = (
    "book_structure.json",
    "evidence_quality/claim_atom_registry.json",
    "evidence_quality/core_claim_vectors.json",
    "sources/source_inventory.json",
    "editions/reader_manuscript/v2_2/evidence_freeze.json",
    "release_records/2026-07-13-v2.3.0-qcsa-e2766116.json",
)


def source_paths(claims: list[dict]) -> dict[str, str]:
    paths = {Path(name).stem: name for name in BASE_INPUTS}
    paths["frozen_reconciliation"] = "experiments/p7_book_evidence_reconciliation/result.json"
    paths["synopsis_contract"] = "docs/x_article_synopsis_contract.md"
    cited = set()
    for row in claims:
        cited.update(row["artifacts"])
        cited.add(row["book_anchor"].partition("#")[0])
    for name in sorted(cited.difference(paths.values())):
        path = Path(name)
        if (not path.parts or path.is_absolute() or ".." in path.parts or path.as_posix() != name
                or any(c in name for c in "*?[]\\") or path.parts[0] not in {
                    "appendices", "chapters", "docs", "evidence_quality", "evidence_transitions",
                    "experiments", "proofs", "scripts", "sources",
                }):
            raise ValueError(f"Expected a local reference in the synopsis crosswalk: {name!r}")
        # Many results share the same basename. A chapter may cite several.
        paths["citation/" + name] = name
    return paths


def source_file(root: Path, name: str) -> Path:
    path = root / name
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Missing or linked synopsis input: {name}")
    return path
