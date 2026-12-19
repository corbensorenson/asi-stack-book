#!/usr/bin/env python3
"""Generate a narration-script candidate from the reader edition source.

This script does not synthesize audio. It creates a review workspace for a
future audiobook release and flags tables, diagrams, images, and code blocks
that need human narration treatment before MP3, M4B, or audio-embedded EPUB
artifacts can be claimed.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import re
import tempfile
import textwrap
from pathlib import Path

import build_curated_reader_edition
import build_reader_edition
from admission_guard import ordinary
from book_rehearsal import budget, workspace

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "build" / "audio_script"
DEFAULT_READER_TEMP_NAME = "reader_source"
DEFAULT_SOURCE_MODE = "generated_reader_edition"
KEY_FIGURE_COMPANION_NOTE = ROOT / "editions" / "reader_manuscript" / "v1_0" / "companion_notes" / "key-figures.md"
IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]+\).*")
INLINE_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\([^)]+\)")
IMPLEMENTATION_HORIZON_HEADINGS = (
    "## Minimum Viable Implementation",
    "## Mature Research Target",
)


def narration_note(text: str) -> str:
    return f"> Narration note: {text}"


def scan_audio_treatments(text: str) -> dict[str, int]:
    counts = {
        "tables": 0,
        "mermaid_diagrams": 0,
        "code_or_schema_blocks": 0,
        "images": 0,
    }
    in_code = False
    in_table = False

    for line in build_reader_edition.strip_frontmatter(text).splitlines():
        stripped = line.strip()

        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                if "mermaid" in stripped.lower():
                    counts["mermaid_diagrams"] += 1
                else:
                    counts["code_or_schema_blocks"] += 1
            else:
                in_code = False
            in_table = False
            continue

        if in_code:
            continue

        if IMAGE_RE.match(stripped):
            counts["images"] += 1
            in_table = False
            continue

        if stripped.startswith("|"):
            if not in_table:
                counts["tables"] += 1
                in_table = True
            continue
        in_table = False

    return counts


def key_figure_companion_summary() -> dict[str, object]:
    text = KEY_FIGURE_COMPANION_NOTE.read_text(encoding="utf-8")
    lines = text.splitlines()
    status = ""
    for line in lines:
        if line.startswith("Status:"):
            status = line.removeprefix("Status:").strip()
            break

    table_lines: list[str] = []
    in_table = False
    for line in lines:
        if line.startswith("| Figure | Asset | Spoken summary | Boundary |"):
            in_table = True
        if in_table:
            if not line.startswith("|"):
                break
            table_lines.append(line)

    figure_rows = [
        line
        for line in table_lines
        if line.startswith("| ")
        and "assets/diagrams/" in line
        and " | " in line
    ]
    return {
        "path": str(KEY_FIGURE_COMPANION_NOTE.relative_to(ROOT)),
        "status": status,
        "figure_count": len(figure_rows),
        "has_audio_treatment": "## Audio Treatment" in text,
        "has_e_reader_treatment": "## E-Reader Treatment" in text,
        "non_claim_boundary_count": text.count("This companion note is not")
        + text.count("This companion note does not"),
        "spoken_summary_table": table_lines,
    }


def qmd_to_audio_markdown(text: str) -> str:
    lines = build_reader_edition.strip_frontmatter(text).splitlines()
    output: list[str] = []
    in_code = False
    skipping_table = False

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                if "mermaid" in stripped.lower():
                    output.append(narration_note("Diagram retained in companion text; write a concise spoken walkthrough before audio release."))
                else:
                    output.append(narration_note("Code or schema block retained in companion text; summarize only if it is essential to the argument."))
            else:
                in_code = False
            continue

        if in_code:
            continue

        if stripped.startswith("|"):
            if not skipping_table:
                output.append(narration_note("Table retained in companion text; replace with the key spoken takeaway before audio release."))
                skipping_table = True
            continue
        skipping_table = False

        if IMAGE_RE.match(stripped):
            output.append(narration_note("Image retained in companion text; add a short verbal description if it carries meaning."))
            continue

        spoken_line = INLINE_LINK_RE.sub(r"\1", line)
        if len(spoken_line) <= 1000:
            output.append(spoken_line)
            continue
        prefix_match = re.match(r"^(\s*(?:(?:[-*+]|\d+\.)\s+|>\s+))", spoken_line)
        subsequent = " " * len(prefix_match.group(1)) if prefix_match else ""
        output.extend(
            textwrap.wrap(
                spoken_line,
                width=1000,
                subsequent_indent=subsequent,
                break_long_words=False,
                break_on_hyphens=False,
            )
        )

    header = [
        "---",
        "audio_script_status: review_required",
        "---",
        "",
        "> Release note: This is a generated narration-script candidate. It is not an audiobook transcript until reviewed.",
        "",
    ]
    return "\n".join(header + output).strip() + "\n"


def build_audio_source_workspace(reader_dir: Path, source_mode: str) -> tuple[dict[str, object], str, str]:
    if source_mode == "curated_reader_manuscript":
        report = build_curated_reader_edition.generate(reader_dir, "reader_release")
        return report, "tracked_curated_reader_manuscript", "scripts/build_curated_reader_edition.py"
    if source_mode == "generated_reader_edition":
        report = build_reader_edition.generate(reader_dir, "reader_release")
        return report, "generated_reader_edition", "scripts/build_reader_edition.py"
    raise ValueError(
        "source_mode must be 'curated_reader_manuscript' or 'generated_reader_edition'"
    )


def write_pronunciation_glossary(
    output_dir: Path,
    glossary_path: str = "pronunciation_glossary.md",
) -> str:
    text = """# Pronunciation Glossary

Status: starter glossary for future audio review.

| Term | Spoken form | Review note |
|---|---|---|
| ASI | A-S-I | Spell the letters. |
| VCM | V-C-M | Spell the letters unless the final manuscript defines a spoken name. |
| MoECOT | moe-ee-cot | Confirm preferred pronunciation before recording. |
| PlanForge | plan forge | Treat as two clear words. |
| Codex | co-dex | Use the normal product pronunciation. |
| Quarto | quar-to | Confirm with narrator if needed. |
| SCF | S-C-F | Spell the letters. |
| RSI | R-S-I | Spell the letters. |
| VIEA | V-I-E-A | Spell the letters unless the final manuscript defines a spoken name. |
| RMI | R-M-I | Spell the letters. |
| RoPE | rope | Say like the ordinary word; spell only when discussing the acronym itself. |
| LoRA | low-ruh | Confirm preferred pronunciation before recording. |
| Mamba | mam-buh | Use the model-family name as ordinary speech. |
| Lean | lean | Say as the ordinary word. |
| JSON | jay-son | Use the common technical pronunciation. |
| EPUB | E-pub | Use the common e-reader pronunciation. |
| DOCX | dock-ex | Use the common document-format pronunciation. |
| MP3 | M-P-three | Spell the letters and number. |
| M4B | M-four-B | Spell the letters and number. |
"""
    (output_dir / glossary_path).write_text(text, encoding="utf-8")
    return glossary_path


def write_proof_equation_reading_rules(
    output_dir: Path,
    rules_path: str = "proof_equation_reading_rules.md",
) -> str:
    text = """# Proof And Equation Reading Rules

Status: starter rules for future audio review.

These rules guide narration-script review. They are not an audio artifact, not a
proof review, and not a release approval.

## Core Rule

Read proof and equation material as scoped evidence boundaries. Do not let a
theorem ID, support state, equation, schema field, or validation command sound
like broader proof than the book records.

## Spoken Rules

| Material | Spoken treatment | Boundary |
|---|---|---|
| Theorem IDs | Name the role, then spell or group IDs only when needed for traceability. | The ID is not itself model-quality evidence. |
| Lean predicates | Say what finite predicate was checked and what remains outside it. | A passed build is not deployed enforcement. |
| Support states | Read the state with its boundary, for example `argument support` or `prototype-backed non-core slice`. | Do not imply chapter-core promotion unless the release record says so. |
| Equations | Summarize the relationship in words before reading symbols. | Do not read equations as stronger evidence than the recorded test or proof. |
| JSON/schema fields | Summarize the record purpose and name only fields that change authority or evidence meaning. | Schema validity is record shape, not event truth. |
| Fingerprints and hashes | Say that a fingerprint makes drift detectable; read the full hash only in companion notes or appendix-style narration. | A hash does not prove usefulness or correctness by itself. |
| Source IDs | Use source names in main narration and route low-level IDs to companion notes unless the ID is meaning-critical. | Citation routing is not support-state promotion. |
| Negative controls | State what failure was expected to block. | A negative control is scoped to the fixture or lane that ran. |

## Non-Claims

- These rules do not claim any narration has been reviewed.
- These rules do not claim MP3, M4B, or audio-embedded EPUB artifacts exist.
- These rules do not promote any chapter core claim.
- This rules file does not promote any support state.
- These rules do not prove theorem validity, semantic adequacy, model quality,
  deployment safety, or release readiness.
"""
    (output_dir / rules_path).write_text(text, encoding="utf-8")
    return rules_path


def write_chapter_markers(output_dir: Path, script_files: list[str]) -> str:
    marker_path = "chapter_markers.md"
    lines = [
        "# Chapter Markers",
        "",
        "Status: generated starter markers for future audio packaging.",
        "",
        "Replace placeholder times with final timecodes only after the reviewed script is recorded and checked.",
        "",
        "| Marker | Script file | Start time | Review note |",
        "|---|---|---|---|",
    ]
    for index, script_file in enumerate(script_files, start=1):
        lines.append(f"| {index} | `{script_file}` | TBD | Verify after audio render. |")
    lines.append("")
    (output_dir / marker_path).write_text("\n".join(lines), encoding="utf-8")
    return marker_path


def load_structure() -> dict:
    value = json.loads((ROOT / "book_structure.json").read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError("book_structure.json must contain an object")
    return value


def flatten_chapters(structure: dict) -> list[dict]:
    chapters: list[dict] = []
    for part in structure.get("parts", []):
        if not isinstance(part, dict):
            continue
        for chapter in part.get("chapters", []):
            if isinstance(chapter, dict):
                chapters.append(chapter)
    return chapters


def ordered_reader_qmd_files(reader_dir: Path) -> list[Path]:
    """Keep unexpected pages visible to the order check. Copied assets are not pages."""
    structure = load_structure()
    ordered_relatives: list[Path] = []
    seen: set[Path] = set()

    def add_if_present(relative: str) -> None:
        path = Path(build_reader_edition.normalized_relative_path(relative, "script source"))
        if path.suffix != ".qmd":
            return
        if path in seen:
            return
        if (reader_dir / path).exists():
            ordered_relatives.append(path)
            seen.add(path)

    for relative in structure.get("front_matter", []):
        if isinstance(relative, str):
            add_if_present(relative)

    for chapter in flatten_chapters(structure):
        relative = chapter.get("file")
        if isinstance(relative, str):
            add_if_present(relative)

    for appendix in structure.get("appendices", []):
        if isinstance(appendix, dict):
            relative = appendix.get("file")
            if isinstance(relative, str):
                add_if_present(relative)

    extras = [
        path.relative_to(reader_dir)
        for path in sorted(reader_dir.rglob("*.qmd"))
        if path.relative_to(reader_dir) not in seen and not path.is_relative_to(reader_dir / "assets")
    ]
    return [reader_dir / relative for relative in ordered_relatives + extras]


def implementation_horizon_script_records(output_dir: Path) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for chapter in flatten_chapters(load_structure()):
        relative = str(chapter.get("file", ""))
        script_path = output_dir / Path(relative).with_suffix(".md")
        text = script_path.read_text(encoding="utf-8", errors="ignore") if script_path.exists() else ""
        missing = [
            heading
            for heading in IMPLEMENTATION_HORIZON_HEADINGS
            if heading not in text
        ]
        records.append(
            {
                "chapter_id": chapter.get("id", ""),
                "script_file": str(script_path.relative_to(output_dir)) if script_path.exists() else str(script_path),
                "missing_headings": missing,
            }
        )
    return records


def write_audio_checklist(
    output_dir: Path,
    audio_profile: dict,
    audio_policy: dict,
    companion_policy: dict,
    bundle_policy: dict,
    script_files: list[str],
) -> str:
    checklist_path = str(audio_policy.get("generated_checklist_path", "AUDIO_RELEASE_CHECKLIST.md"))
    companion_path = str(companion_policy.get("audio_companion_path", "companion_notes.md"))
    pronunciation_path = str(audio_policy.get("pronunciation_glossary_path", "pronunciation_glossary.md"))
    proof_rules_path = str(audio_policy.get("proof_equation_reading_rules_path", "proof_equation_reading_rules.md"))
    review_requirements = audio_policy.get("review_requirements", [])
    packaging_checks = audio_policy.get("audio_packaging_checks", [])
    spoken_rules = audio_policy.get("spoken_treatment_rules", [])
    release_gate = audio_profile.get("release_gate", [])
    artifact_formats = audio_policy.get("audio_artifact_formats", [])

    lines = [
        "# Audio Release Checklist",
        "",
        "Status: generated checklist for narration-script review.",
        "",
        "This workspace is a script-preparation artifact derived from the reader edition. It is not an audiobook, and it does not produce audio files.",
        "",
        "## Generated Script",
        "",
        f"- Profile: `{audio_profile.get('id', 'audio_release')}`",
        f"- Script files: {len(script_files)}",
        f"- Target audio artifacts: {', '.join(artifact_formats)}",
        f"- Companion notes: `{companion_path}`",
        f"- Pronunciation glossary: `{pronunciation_path}`",
        f"- Proof/equation reading rules: `{proof_rules_path}`",
        "",
        "## Required Gate",
        "",
    ]
    for item in release_gate:
        lines.append(f"- [ ] {item}")

    lines.extend(["", "## Review Requirements", ""])
    for item in review_requirements:
        lines.append(f"- [ ] {item}")

    lines.extend(["", "## Spoken Treatment Rules", ""])
    for item in spoken_rules:
        lines.append(f"- [ ] {item}")

    if bundle_policy:
        lines.extend([
            "",
            "## Major-Version Audio Bundle",
            "",
            "- [ ] Confirm the reader manuscript for this major version was reviewed before this script is used.",
            "- [ ] Keep MP3/M4B packaging separate from EPUB/DOCX/PDF reader artifacts in the release record.",
            "- [ ] Treat audio embedded in EPUB as its own checked artifact, not as a side effect of EPUB generation.",
            "",
            "### Audio Quality Gates",
            "",
        ])
        for item in bundle_policy.get("audio_quality_gates", []):
            lines.append(f"- [ ] {item}")

    if packaging_checks:
        lines.extend(["", "## Audio Packaging Checks", ""])
        for item in packaging_checks:
            lines.append(f"- [ ] {item}")

    lines.extend([
        "",
        "## Packaging Checks",
        "",
        "- [ ] Replace generated narration notes for tables, diagrams, images, code, and schemas with reviewed spoken text or companion-note references.",
        f"- [ ] Review `{companion_path}` before claiming MP3, M4B, or audio-embedded EPUB artifacts.",
        f"- [ ] Review `{pronunciation_path}` and `{proof_rules_path}` before recording theorem IDs, equations, proof states, support states, or schema fields.",
        "- [ ] Treat each audio format as `target_not_generated` until the exact audio artifact is produced and checked.",
        "- [ ] Fill chapter markers with final timecodes after audio generation.",
        "- [ ] Spot-check audio against the reviewed script before listing MP3, M4B, or audio-embedded EPUB as produced.",
        "- [ ] Verify an audio-embedded EPUB actually contains the reviewed audio files before naming it in a release record.",
        "",
        "## Non-Claims",
        "",
        "- This checklist does not claim any MP3, M4B, or audio-embedded EPUB exists.",
        "- This checklist does not claim narration quality, pronunciation quality, or accessibility quality.",
        "- The reviewed reader edition remains the source for audio adaptation.",
        "",
    ])
    (output_dir / checklist_path).write_text("\n".join(lines), encoding="utf-8")
    return checklist_path


def write_audio_companion_notes(
    output_dir: Path,
    companion_policy: dict,
    treatment_summary: dict[str, dict[str, int]],
    key_figure_summary: dict[str, object],
) -> str:
    companion_path = str(companion_policy.get("audio_companion_path", "companion_notes.md"))
    totals = {
        "tables": 0,
        "mermaid_diagrams": 0,
        "code_or_schema_blocks": 0,
        "images": 0,
    }
    for counts in treatment_summary.values():
        for key in totals:
            totals[key] += int(counts.get(key, 0))

    lines = [
        "# Audio Companion Notes",
        "",
        "Status: generated starter notes for narration and audio-packaging review.",
        "",
        "These notes identify material that should be spoken, summarized, moved to companion material, or checked inside an audio-embedded EPUB. They are not an audiobook, not a transcript review, and not evidence that audio files exist.",
        "",
        "## Purpose",
        "",
        str(companion_policy.get("purpose", "Keep audio companion decisions explicit for human-listener releases.")),
        "",
        "## Treatment Summary",
        "",
        "| Script file | Tables | Mermaid diagrams | Code/schema blocks | Images |",
        "|---|---:|---:|---:|---:|",
    ]
    for script_file, counts in sorted(treatment_summary.items()):
        lines.append(
            "| "
            f"`{script_file}` | "
            f"{counts.get('tables', 0)} | "
            f"{counts.get('mermaid_diagrams', 0)} | "
            f"{counts.get('code_or_schema_blocks', 0)} | "
            f"{counts.get('images', 0)} |"
        )

    lines.extend([
        "| **Total** | "
        f"{totals['tables']} | "
        f"{totals['mermaid_diagrams']} | "
        f"{totals['code_or_schema_blocks']} | "
        f"{totals['images']} |",
    ])

    lines.extend([
        "",
        "## Key-Figure Spoken Summary Routing",
        "",
        f"- Source note: `{key_figure_summary.get('path')}`",
        f"- Source status: `{key_figure_summary.get('status')}`",
        f"- Draft figure summaries routed: {key_figure_summary.get('figure_count')}",
        "- Boundary: these summaries are drafting companion material, not narration approval, not final figure-artifact approval, not audio approval, and not reader release approval.",
        "",
    ])
    table_lines = key_figure_summary.get("spoken_summary_table", [])
    if isinstance(table_lines, list) and table_lines:
        lines.extend(str(line) for line in table_lines)
        lines.append("")

    companion_routing = build_reader_edition.load_companion_routing(companion_policy)
    if companion_routing.get("configured"):
        records = companion_routing.get("records", [])
        lines.extend([
            "",
            "## Chapter-Level Routing Decisions",
            "",
            f"- Routing manifest: `{companion_routing.get('manifest_path')}`",
            f"- Routing status: `{companion_routing.get('status')}`",
            "",
        ])
        if isinstance(records, list) and records:
            lines.extend([
                "| Chapter | Reader boundary | Spoken/companion treatment |",
                "|---|---|---|",
            ])
            for record in records:
                if not isinstance(record, dict):
                    continue
                route = " ".join(
                    part
                    for part in (
                        str(record.get("companion_treatment", "")).strip(),
                        str(record.get("audio_treatment", "")).strip(),
                    )
                    if part
                )
                lines.append(
                    "| "
                    f"`{build_reader_edition.markdown_table_cell(record.get('chapter_id', ''))}` | "
                    f"{build_reader_edition.markdown_table_cell(record.get('reader_treatment', ''))} | "
                    f"{build_reader_edition.markdown_table_cell(route)} |"
                )

    lines.extend([
        "",
        "## Companion Topics To Review",
        "",
    ])
    for item in companion_policy.get("required_topics", []):
        lines.append(f"- [ ] {item}")

    lines.extend([
        "",
        "## Review Requirements",
        "",
    ])
    for item in companion_policy.get("review_requirements", []):
        lines.append(f"- [ ] {item}")

    lines.extend([
        "",
        "## Audio Packaging Notes",
        "",
        "- [ ] Replace generated narration notes in chapter scripts with reviewed spoken summaries or explicit companion-note references.",
        "- [ ] Confirm chapter markers, metadata, and sample listening checks before listing MP3 or M4B artifacts.",
        "- [ ] Confirm an audio-embedded EPUB actually contains the reviewed audio files and usable navigation before listing it as produced.",
        "- [ ] Preserve uncertainty and evidence limits in the spoken script whenever omission would overstate a claim.",
        "",
        "## Non-Claims",
        "",
    ])
    for item in companion_policy.get("non_claims", []):
        lines.append(f"- {item}")
    lines.append("")

    (output_dir / companion_path).write_text("\n".join(lines), encoding="utf-8")
    return companion_path


def generate(output_dir: Path, source_mode: str = DEFAULT_SOURCE_MODE) -> dict[str, object]:
    ordinary(output_dir)
    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError(f"expected an empty audio script workspace: {output_dir}")
    with tempfile.TemporaryDirectory(prefix="asi-reader-for-audio-") as temp_dir:
        reader_dir = Path(temp_dir) / DEFAULT_READER_TEMP_NAME
        reader_summary, generated_source_mode, source_generator = build_audio_source_workspace(
            reader_dir,
            source_mode,
        )
        profile_data = build_reader_edition.load_release_profiles()
        audio_profile = build_reader_edition.find_profile("audio_release")
        audio_policy = profile_data.get("audio_manuscript_policy", {})
        if not isinstance(audio_policy, dict):
            raise TypeError("audio_manuscript_policy must be an object")
        companion_policy = profile_data.get("companion_material_policy", {})
        if not isinstance(companion_policy, dict):
            raise TypeError("companion_material_policy must be an object")
        bundle_policy = profile_data.get("human_consumption_bundle_policy", {})
        if not isinstance(bundle_policy, dict):
            raise TypeError("human_consumption_bundle_policy must be an object")

        output_dir.mkdir(parents=True, exist_ok=True)
        if any(output_dir.iterdir()):
            raise ValueError(f"expected an empty audio script workspace: {output_dir}")
        reserved = {"audio_manifest.json", "chapter_markers.md", "audio_script_reading_flow_report.json"}
        for field, value in (
            ("glossary", audio_policy.get("pronunciation_glossary_path", "pronunciation_glossary.md")),
            ("rules", audio_policy.get("proof_equation_reading_rules_path", "proof_equation_reading_rules.md")),
            ("checklist", audio_policy.get("generated_checklist_path", "AUDIO_RELEASE_CHECKLIST.md")),
            ("companion", companion_policy.get("audio_companion_path", "companion_notes.md")),
        ):
            name = build_reader_edition.normalized_relative_path(value, field)
            if value != name or name in reserved or not name.endswith(".md"):
                raise ValueError(f"invalid or duplicate audio script destination: {value}")
            reserved.add(name)

        script_files: list[str] = []
        treatment_summary: dict[str, dict[str, int]] = {}
        for source_path in ordered_reader_qmd_files(reader_dir):
            relative = source_path.relative_to(reader_dir)
            target = output_dir / relative.with_suffix(".md")
            if target.relative_to(output_dir).as_posix() in reserved:
                raise ValueError(f"script would replace a review file: {relative}")
            target.parent.mkdir(parents=True, exist_ok=True)
            source_text = source_path.read_text(encoding="utf-8")
            target.write_text(qmd_to_audio_markdown(source_text), encoding="utf-8")
            script_files.append(str(target.relative_to(output_dir)))
            treatment_summary[str(target.relative_to(output_dir))] = scan_audio_treatments(source_text)

        pronunciation_glossary = write_pronunciation_glossary(
            output_dir,
            str(audio_policy.get("pronunciation_glossary_path", "pronunciation_glossary.md")),
        )
        proof_equation_rules = write_proof_equation_reading_rules(
            output_dir,
            str(audio_policy.get("proof_equation_reading_rules_path", "proof_equation_reading_rules.md")),
        )
        chapter_markers = write_chapter_markers(output_dir, script_files)
        key_figure_summary = key_figure_companion_summary()
        companion_notes = write_audio_companion_notes(
            output_dir,
            companion_policy,
            treatment_summary,
            key_figure_summary,
        )
        review_checklist = write_audio_checklist(
            output_dir,
            audio_profile,
            audio_policy,
            companion_policy,
            bundle_policy,
            script_files,
        )
        implementation_horizon_records = implementation_horizon_script_records(output_dir)
        implementation_horizon_status = (
            "pass"
            if all(not record["missing_headings"] for record in implementation_horizon_records)
            else "fail"
        )

        # Never embed disposable reader paths or build times in a reusable script.
        if "baseline_summary" in reader_summary:
            reader_summary.pop("generated_at_utc", None)
            reader_summary["baseline_summary"]["output_dir"] = DEFAULT_READER_TEMP_NAME
        else:
            reader_summary["output_dir"] = DEFAULT_READER_TEMP_NAME
        manifest = {
            "schema_version": "0.1",
            "source_profile": "reader_release",
            "source_mode": generated_source_mode,
            "requested_source_mode": source_mode,
            "source_generator": source_generator,
            "audio_profile": audio_profile.get("id", "audio_release"),
            "content_layer_policy": audio_profile.get("content_layer_policy", {}),
            "source_reader_generation": reader_summary,
            "output_dir": str(output_dir),
            "human_consumption_bundle_policy": bundle_policy,
            "companion_material_policy": companion_policy,
            "script_files": script_files,
            "companion_notes": companion_notes,
            "companion_treatment_summary": treatment_summary,
            "key_figure_companion_note": key_figure_summary,
            "implementation_horizon_script_status": implementation_horizon_status,
            "implementation_horizon_script_records": implementation_horizon_records,
            "pronunciation_glossary": pronunciation_glossary,
            "proof_equation_reading_rules": proof_equation_rules,
            "chapter_markers": chapter_markers,
            "audio_review_checklist": review_checklist,
            "audio_artifact_formats": audio_policy.get("audio_artifact_formats", []),
            "target_artifact_status": {
                str(fmt): "target_not_generated"
                for fmt in audio_policy.get("audio_artifact_formats", [])
            },
            "audio_in_epub_rule": audio_policy.get("audio_in_epub_rule", ""),
            "reader_review_dependency": "Audio release work begins only after the reader manuscript for the same major version is reviewed.",
            "review_requirements": audio_policy.get("review_requirements", []),
            "audio_packaging_checks": audio_policy.get("audio_packaging_checks", []),
            "spoken_treatment_rules": audio_policy.get("spoken_treatment_rules", []),
            "review_status": "review_required",
            "non_claims": [
                "This generated workspace is not an audiobook.",
                "No MP3, M4B, or audio-embedded EPUB artifact is produced by this script.",
                "Tables, diagrams, images, code, and schemas require human narration treatment before release."
            ]
        }
        (output_dir / "audio_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="output directory for generated narration script")
    parser.add_argument(
        "--source-mode",
        choices=("curated_reader_manuscript", "generated_reader_edition"),
        default=DEFAULT_SOURCE_MODE,
        help="reader source workspace to adapt into narration scripts",
    )
    parser.add_argument("--check", action="store_true", help="generate into a temporary directory and verify the script workspace")
    return parser.parse_args()


def validate_workspace(directory: Path, manifest: dict) -> None:
    if not manifest["script_files"]:
        raise ValueError("Audio script check failed: no script files generated.")
    if not (directory / "AUDIO_RELEASE_CHECKLIST.md").exists():
        raise ValueError("Audio script check failed: missing AUDIO_RELEASE_CHECKLIST.md.")
    if not (directory / "chapter_markers.md").exists():
        raise ValueError("Audio script check failed: missing chapter_markers.md.")
    pronunciation_glossary = str(manifest.get("pronunciation_glossary", "pronunciation_glossary.md"))
    proof_equation_rules = str(
        manifest.get("proof_equation_reading_rules", "proof_equation_reading_rules.md")
    )
    if not (directory / pronunciation_glossary).exists():
        raise ValueError(f"Audio script check failed: missing {pronunciation_glossary}.")
    proof_rules_path = directory / proof_equation_rules
    if not proof_rules_path.exists():
        raise ValueError(f"Audio script check failed: missing {proof_equation_rules}.")
    proof_rules_text = proof_rules_path.read_text(encoding="utf-8", errors="ignore").lower()
    for required_phrase in ("theorem id", "equation", "support state", "does not promote"):
        if required_phrase not in proof_rules_text:
            raise ValueError(
                "Audio script check failed: proof/equation reading rules "
                f"must mention {required_phrase!r}."
            )
    profile_data = build_reader_edition.load_release_profiles()
    companion_policy = profile_data.get("companion_material_policy", {})
    companion_path = str(
        companion_policy.get("audio_companion_path", "companion_notes.md")
        if isinstance(companion_policy, dict)
        else "companion_notes.md"
    )
    if not (directory / companion_path).exists():
        raise ValueError(f"Audio script check failed: missing {companion_path}.")
    if manifest["review_status"] != "review_required":
        raise ValueError("Audio script check failed: generated manifest must require review.")
    if manifest.get("implementation_horizon_script_status") != "pass":
        missing = [
            f"{record['script_file']}: {', '.join(record['missing_headings'])}"
            for record in manifest.get("implementation_horizon_script_records", [])
            if record.get("missing_headings")
        ]
        raise ValueError(
            "Audio script check failed: implementation horizon headings missing: "
            + "; ".join(missing)
        )


MAX_SCRIPT_BYTES = build_reader_edition.MAX_SOURCE_BYTES


def source_snapshot(source_mode: str) -> dict[str, str]:
    return build_reader_edition.source_snapshot(
        "reader_release", curated=source_mode == "curated_reader_manuscript",
        extra=("scripts/build_audio_script.py", "scripts/build_curated_reader_edition.py",
               "scripts/validate_reader_audio_script_reading_flow.py",
               KEY_FIGURE_COMPANION_NOTE.relative_to(ROOT).as_posix()),
    )


@contextmanager
def checked_workspace(source_mode: str = DEFAULT_SOURCE_MODE):
    """One private script build for all observations in this invocation."""
    with workspace(ROOT) as work:
        inputs = source_snapshot(source_mode)
        directory = work / "scripts"
        manifest = generate(directory, source_mode)
        if budget(work) > MAX_SCRIPT_BYTES:
            raise ValueError("script output exceeds the 64 MiB staging limit")
        validate_workspace(directory, manifest)
        if source_snapshot(source_mode) != inputs:
            raise ValueError("reader inputs changed during script generation")
        yield directory, manifest, inputs


def install_scripts(output: Path, directory: Path, manifest: dict, inputs: dict[str, str]) -> dict:
    """Only install already checked scripts and refuse edits to previous outputs."""
    from generated_directory import install
    from build_tested_site_bundle import file_rows

    ordinary(output)
    if (output.resolve().is_relative_to(directory.parent.resolve())
            or directory.parent.resolve().is_relative_to(output.resolve())):
        raise ValueError("script destination overlaps the disposable workspace")
    rows = file_rows(directory)
    if sum(row["size"] for row in rows) > MAX_SCRIPT_BYTES:
        raise ValueError("script payload exceeds the 64 MiB staging limit")
    expected = {"audio_manifest.json", *manifest["script_files"],
                *(manifest[key] for key in ("chapter_markers", "pronunciation_glossary",
                                            "proof_equation_reading_rules", "companion_notes",
                                            "audio_review_checklist"))}
    report = "audio_script_reading_flow_report.json"
    names = {row["path"] for row in rows}
    if names - {report} != expected:
        raise ValueError("unexpected or missing file in staged script workspace")
    payload = {row["path"]: (directory / row["path"]).read_bytes() for row in rows}
    if (json.loads(payload["audio_manifest.json"]) != manifest
            or any(hashlib.sha256(payload[row["path"]]).hexdigest() != row["sha256"] for row in rows)):
        raise ValueError("script workspace changed during inspection")
    installed = {**manifest, "output_dir": str(output)}
    payload["audio_manifest.json"] = (json.dumps(installed, indent=2) + "\n").encode()

    def guard():
        if source_snapshot(manifest["requested_source_mode"]) != inputs:
            raise ValueError("reader inputs changed before script installation")

    install(output, family="reader_audio_scripts", payload=payload, inputs=inputs, guard=guard)
    return installed


def main() -> None:
    args = parse_args()
    with checked_workspace(args.source_mode) as (directory, manifest, inputs):
        if args.check:
            print(f"Audio script check passed: {len(manifest['script_files'])} script files generated for review.")
            return
        manifest = install_scripts(Path(args.output), directory, manifest, inputs)
    print(
        "Audio script generated: "
        f"{manifest['output_dir']} ({len(manifest['script_files'])} files)."
    )
    print("Review the script before producing or claiming audio artifacts.")


if __name__ == "__main__":
    main()
