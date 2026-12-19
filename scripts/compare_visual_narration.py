"""Compare written tracks for the four retained beat plans. Never render or renew a gate."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from repository_custody import historical_bytes, historical_files
import sync_manim_v2_production_ledger as production

ROOT = Path(__file__).resolve().parents[1]
# Revisions containing the exact three companion files together with their script.
REVISIONS = {
    "asi-is-a-stack-not-a-model": "e29074e6e5f17a5fda82e8359791dac6b163075a",
    "stable-capability-fields": "cb341267090b1bb103095ab34368bb32e46101c9",
    "system-boundaries-and-authority": "0331e3a8e571c38af7271b912d0f8cb4b225fae5",
    "the-efficient-asi-hypothesis": "42a5e419582300c1a4c34f8cbe0bc240949b10c8",
}
FILES = {"caption": "captions.vtt", "narration": "narration.txt", "transcript": "transcript.md",
         "thumbnail": "thumbnail.svg", "beat_plan": "beat_plan.json", "treatment": "treatment.json"}


def cues(text):
    """Read only the numbered, plain-text WebVTT emitted for these drafts."""
    blocks = re.split(r"\n[ \t]*\n+", text.replace("\r\n", "\n").strip())
    if not blocks or blocks[0] != "WEBVTT":
        raise ValueError("expected a WebVTT header")
    result = []
    timestamp = r"\d{2}:\d{2}:\d{2}\.\d{3}"
    for block in blocks[1:]:
        lines = block.splitlines()
        if lines[0] == "NOTE" and "-->" not in block:
            continue
        if (len(lines) < 3 or lines[0] != str(len(result) + 1)
                or not re.fullmatch(timestamp + " --> " + timestamp, lines[1])
                or any("<" in line or "-->" in line for line in lines[2:])):
            raise ValueError(f"missing or unsupported cue {len(result) + 1}")
        result.append(" ".join(lines[2:]))
    if not result:
        raise ValueError("no cues")
    return result


def compare(key, target, root=ROOT):
    revision = REVISIONS[key]
    folder = Path("visual_edition/chapters") / key / "generation-2"
    files = {}
    for name, filename in FILES.items():
        path = (folder / filename).as_posix()
        if target[name + "_path"] != path:
            raise ValueError(f"{key}: unexpected {name} path")
        data = (root / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != target[name + "_sha256"]:
            raise ValueError(f"{path}: file differs from ledger")
        files[name] = data
    plan = json.loads(files["beat_plan"])
    if (plan["chapter_id"] != key or plan["narration_sha256"] != target["narration_sha256"]
            or plan["treatment_sha256"] != target["treatment_sha256"]):
        raise ValueError(f"{key}: plan refers to another script or treatment")
    spoken = files["narration"].decode().split()
    beats = plan["beats"]
    if not spoken or " ".join(b["narration"] for b in beats).split() != spoken:
        raise ValueError(f"{key}: planned words differ from narration")
    track = cues(files["caption"].decode())
    caption = " ".join(track).split()
    old = historical_bytes(revision, target["narration_path"], root=root).decode().split()
    companions = {k: historical_bytes(revision, target[k + "_path"], root=root) == files[k]
                  for k in ("caption", "transcript", "thumbnail")}
    return {"chapter": key, "historical_revision": revision, "beats": len(beats), "cues": len(track),
            "narration_words": len(spoken), "caption_words": len(caption),
            "matches_old_words": caption == old, "matches_current_words": caption == spoken,
            "same_as_historical_files": companions}


def source_changes(entry):
    """Rebuild each end of the treatment comparison without synchronizing the ledger."""
    key, target = entry["chapter_id"], entry["target"]
    scene = f"visual_edition/chapters/{key}/generation-2/scene.py"
    if target["scene_path"] != scene or production.digest(scene) != target["scene_sha256"]:
        raise ValueError(f"{key}: scene differs from ledger")
    treatment = production.load(target["treatment_path"])
    if treatment["chapter_id"] != key:
        raise ValueError(f"{key}: wrong treatment")
    revision = treatment["source_commit"]
    prior = json.loads(historical_bytes(revision, "book_structure.json"))
    old, = (c for part in prior["parts"] for c in part["chapters"] if c["id"] == key)
    new, = (c for c in production.canonical_chapters() if c["id"] == key)
    inventory = "sources/source_inventory.json"
    paths = {sid: f"sources/source_notes/{sid}.md" for sid in old["source_ids"]}
    files = historical_files(revision, [inventory, old["file"], *paths.values()])
    digests = {p: hashlib.sha256(data).hexdigest() for p, data in files.items()}
    before = {i["id"]: i for i in json.loads(files[inventory])}
    after = {i["id"]: i for i in production.load(inventory)}
    current = {}
    for chapter, records, notes, expected in (
        (old, before, digests, treatment), (new, after, current, entry)
    ):
        context = production.chapter_source_context_digest(chapter, records, notes)
        manuscript = digests[old["file"]] if chapter is old else production.digest(new["file"])
        if context != expected["source_context_sha256"] or manuscript != expected["chapter_sha256"]:
            raise ValueError(f"{key}: cannot reproduce source binding for {chapter['file']}")
    common = sorted(set(paths).intersection(new["source_ids"]))
    return {"source_commit": revision,
            "chapter_changed": treatment["chapter_sha256"] != entry["chapter_sha256"],
            "context_changed": treatment["source_context_sha256"] != entry["source_context_sha256"],
            "assigned_list_changed": old["source_ids"] != new["source_ids"],
            "changed_notes": [s for s in common if digests[paths[s]] != current[paths[s]]],
            "changed_records": [s for s in common if before.get(s) != after.get(s)]}


def main():
    ledger = json.loads((ROOT / "visual_edition/manim_v2_production_ledger.json").read_bytes())
    rows = []
    for key in REVISIONS:
        entry, = (e for e in ledger["entries"] if e["chapter_id"] == key)
        rows.append({**compare(key, entry["target"]), **source_changes(entry)})
    print(json.dumps({"scope": "Written tracks and source bindings only. No audio, timing or release review.", "results": rows}, indent=2))
    issues = []
    if any(not row["matches_current_words"] for row in rows):
        issues.append("Caption words differ from current narration. Keep previous tracks separate.")
    if any(row["chapter_changed"] or row["context_changed"] for row in rows):
        issues.append("Treatment sources have changed. Reassess before any new media work.")
    if issues:
        raise SystemExit(" ".join(issues))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
