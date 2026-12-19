#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from admission_guard import canonical_access, ordinary
from projection_files import file_identity, install_file_set
from review_capture import capture, review_workspace
from source_readiness_report import AUTH_GATE_MARKERS
from source_refresh import check_stages

MAX_FILE = 32 * 1024 * 1024
MAX_BATCH = 64 * 1024 * 1024
MAX_CACHE = 256 * 1024 * 1024
ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "sources" / "source_inventory.json"
RAW_DIR = ROOT / "sources" / "raw" / "google_docs"
MANIFEST = ROOT / "sources" / "cache" / "cache_manifest.json"


def load_inventory() -> list[dict]:
    return json.loads(INVENTORY.read_text(encoding="utf-8"))


def file_id_from_url(url: str) -> str | None:
    patterns = [
        r"/document/d/([^/]+)",
        r"/spreadsheets/d/([^/]+)",
        r"/presentation/d/([^/]+)",
        r"/file/d/([^/]+)",
        r"[?&]id=([^&]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def source_kind(url: str) -> str:
    if "docs.google.com/document/" in url:
        return "google_doc"
    if "docs.google.com/spreadsheets/" in url:
        return "google_sheet"
    if "docs.google.com/presentation/" in url:
        return "google_slide"
    if "drive.google.com/file/" in url:
        return "drive_file"
    return "unknown"


def export_url(record: dict) -> tuple[str | None, str]:
    url = record.get("url") or ""
    file_id = file_id_from_url(url)
    if not file_id:
        return None, "missing_file_id"
    kind = source_kind(url)
    if kind == "google_doc":
        return f"https://docs.google.com/document/d/{quote(file_id)}/export?format=txt", "txt"
    if kind == "google_sheet":
        return f"https://docs.google.com/spreadsheets/d/{quote(file_id)}/export?format=csv", "csv"
    if kind == "google_slide":
        return f"https://docs.google.com/presentation/d/{quote(file_id)}/export/txt", "txt"
    if kind == "drive_file":
        return f"https://drive.google.com/uc?export=download&id={quote(file_id)}", "bin"
    return None, "unsupported_url"


def output_path(record: dict, extension: str) -> Path:
    safe_id = re.sub(r"[^A-Za-z0-9_.-]+", "-", record["id"]).strip("-")
    return RAW_DIR / f"{safe_id}.{extension}"


def download(url: str, destination: Path, timeout: int, allowance: int) -> tuple[bytes | None, str]:
    # Only the final HTTP status reaches stdout. Never put response text into tracked metadata.
    cmd = ["curl", "--disable", "--location", "--max-redirs", "5", "--proto", "=https",
           "--silent", "--show-error", "--max-time", str(timeout), "--max-filesize", str(allowance),
           "--write-out", "%{http_code}", "--output", str(destination), url]
    result = capture(ROOT, cmd, work=destination.parent, timeout=timeout + 5)
    code = result.stdout.strip()
    if code != "200":
        return None, "connector_required" if code in ("401", "403") else "failed"
    if not file_identity(destination, allowance):
        return None, "failed"
    data = destination.read_bytes()
    if not data or len(data) > allowance:
        return None, "failed"
    head = data[:16384].decode("utf-8", "ignore")
    if any(marker in head for marker in AUTH_GATE_MARKERS):
        return None, "connector_required"
    if re.match(r"\s*<(?:!doctype\s+html|html)\b", head, re.I):
        return None, "failed"
    return data, "cached"


def cache_size() -> int:
    ordinary(RAW_DIR)
    total = 0
    if RAW_DIR.exists():
        for path in RAW_DIR.rglob("*"):
            ordinary(path)
            if not path.is_dir():
                if not path.is_file():
                    raise ValueError(f"unexpected entry in cache: {path}")
                total += path.stat().st_size
    return total


def refresh(args) -> int:
    with canonical_access(ROOT):
        stage = check_stages(ROOT, "source-cache")
        inventory_id = file_identity(INVENTORY, MAX_FILE)
        previous = file_identity(MANIFEST, MAX_FILE)
        inventory = load_inventory()
        manifest = json.loads(MANIFEST.read_bytes()) if previous else {
            "inventory_path": str(INVENTORY.relative_to(ROOT)), "raw_dir": str(RAW_DIR.relative_to(ROOT)),
            "note": "Raw files are intentionally ignored by git.", "records": []}
        records = {row["id"]: row for row in manifest["records"]}
        if (len(records) != len(manifest["records"]) or manifest["inventory_path"] != str(INVENTORY.relative_to(ROOT))
                or manifest["raw_dir"] != str(RAW_DIR.relative_to(ROOT))):
            raise ValueError("inspect ambiguous source cache metadata before updating")
        paths = {}
        selected = []
        wanted = set(args.only)
        if len({row["id"] for row in inventory}) != len(inventory):
            raise ValueError("duplicate source IDs in inventory")
        for row in inventory:
            url, extension = export_url(row)
            if url:
                path = output_path(row, extension)
                key = path.name.casefold()
                if key in paths:
                    raise ValueError(f"ambiguous cache filename: {path.name}")
                paths[key] = row["id"]
            if wanted and row["id"] not in wanted:
                continue
            saved = records.get(row["id"])
            if saved and saved["cache_mode"] != "public_url_export":
                continue
            if url and (not args.check or wanted or (saved and saved.get("raw_path"))):
                selected.append((row, url, path, saved))
        if wanted - {row["id"] for row, *_ in selected}:
            raise ValueError("selection includes an unknown, unsupported or connector-managed source")
        if args.check and not selected:
            raise ValueError("no public exports selected for verification")
        if args.limit is not None:
            selected = selected[:args.limit]
        before = {MANIFEST: previous}
        planned = []
        for row, url, path, saved in selected:
            identity = before[path] = file_identity(path, MAX_FILE)
            if saved and (saved["url"] != row["url"] or saved.get("raw_path") not in
                          (None, str(path.relative_to(ROOT)))):
                raise ValueError(f"source location changed for {row['id']}, inspect the original record")
            if identity:
                if (not saved or not saved.get("raw_path") or identity[-1] != saved["sha256"]
                        or not saved["bytes"] or path.stat().st_size != saved["bytes"]):
                    raise ValueError(f"preserve unverified local file for inspection: {path}")
                if not args.force:
                    continue
            planned.append((row, url, path, saved))
        if args.check or not planned:
            print(f"Verified {len(selected)-len(planned)} exports, {len(planned)} missing. No downloads or writes.")
            return int(bool(planned))
        size = cache_size()

    outputs = {}
    failures = 0
    total = 0
    with review_workspace(ROOT) as work:
        for number, (row, url, path, saved) in enumerate(planned):
            if number:
                time.sleep(args.sleep)
            old_size = saved["bytes"] if before[path] else 0
            allowance = min(MAX_FILE, MAX_BATCH-total, MAX_CACHE-size+old_size)
            if allowance <= 0:
                raise ValueError("source cache allowance exhausted, use --only or --limit for a smaller batch")
            temp = work / str(number)
            data, status = download(url, temp, args.timeout, allowance)
            temp.unlink(missing_ok=True)
            print(f"{row['id']}: {status}")
            if data is None:
                failures += 1
                if saved:
                    continue
            else:
                if not 0 < len(data) <= allowance:
                    raise ValueError("source export exceeded its allowance")
                digest = hashlib.sha256(data).hexdigest()
                if saved and saved.get("raw_path") and saved["sha256"] != digest and not args.force:
                    raise ValueError(f"export for {row['id']} changed, review before using --force")
                outputs[path] = data
                total += len(data)
                size += len(data) - old_size
                if saved and saved.get("sha256") == digest:
                    continue
            records[row["id"]] = {
                "id": row["id"], "title": row.get("title"), "url": row["url"],
                "attempted_at": datetime.now(timezone.utc).isoformat(), "cache_mode": "public_url_export",
                "status": status, "raw_path": str(path.relative_to(ROOT)) if data else None,
                "bytes": len(data) if data else 0, "sha256": digest if data else None,
                "error": None if data else status,
            }

    if list(records.values()) != manifest["records"]:
        manifest.update(records=list(records.values()), generated_at=datetime.now(timezone.utc).isoformat())
        outputs[MANIFEST] = (json.dumps(manifest, indent=2) + "\n").encode()
    elif not outputs:
        return int(bool(failures))
    else:
        outputs[MANIFEST] = MANIFEST.read_bytes()

    def verify():
        if (file_identity(INVENTORY, MAX_FILE) != inventory_id or cache_size() > MAX_CACHE
                or any(file_identity(p, MAX_FILE) != stamp for p, stamp in before.items() if p not in outputs)):
            raise ValueError("source inputs or cache changed during refresh")
        return outputs

    with canonical_access(ROOT, write=True):
        check_stages(ROOT, "source-cache")
        verify()
        if cache_size() + sum(len(data)-(p.stat().st_size if p.exists() else 0)
                              for p,data in outputs.items() if p != MANIFEST) > MAX_CACHE:
            raise ValueError("source cache would exceed 256 MiB")
        install_file_set(ROOT, stage, MANIFEST, outputs, verify, expected=before, limit=MAX_BATCH+MAX_FILE)
    return int(bool(failures))


def main() -> None:
    parser = argparse.ArgumentParser(description="Cache public Google Drive/Docs source exports locally.")
    parser.add_argument("--only", action="append", default=[], help="Source ID to cache. Repeatable.")
    parser.add_argument("--limit", type=int, help="Maximum records to consider.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--force", action="store_true", help="Refresh verified public cache files.")
    mode.add_argument("--check", action="store_true", help="Verify recorded public cache hashes offline.")
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--sleep", type=float, default=0.25)
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if not 1 <= args.timeout <= 600 or not math.isfinite(args.sleep) or not 0 <= args.sleep <= 60:
        parser.error("use a timeout of 1 to 600 seconds and a delay of 0 to 60 seconds")
    try:
        if refresh(args):
            raise SystemExit("Some public exports are missing or unavailable. Prior verified records were preserved.")
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Source cache refresh refused: {error}") from error


if __name__ == "__main__":
    main()
