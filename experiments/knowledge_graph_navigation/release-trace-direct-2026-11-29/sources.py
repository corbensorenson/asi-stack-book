"""Read or copy a benchmark source while logging bytes charged."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?")
    parser.add_argument("destination", nargs="?", type=Path)
    parser.add_argument("--archive", action="store_true", help="list fallback audit sources")
    args = parser.parse_args()
    menu = json.loads((BASE / "source-menu.json").read_text())
    archive_path = BASE / "archive-menu.json"
    archive = json.loads(archive_path.read_text()) if archive_path.exists() else {}
    if args.archive:
        print(json.dumps(archive, indent=2))
        return
    if args.source is None:
        print(json.dumps(menu, indent=2))
        if archive:
            print("Use python3 sources.py --archive for historical or audit material when the primary source leaves a detail open.")
        return
    if args.source not in menu and args.source not in archive:
        parser.error("select a source from the menu")
    journal = BASE / "opens.jsonl"
    if journal.exists() and len(journal.read_text().splitlines()) >= 12:
        parser.error("source budget exhausted")
    body = (BASE / "_evidence" / args.source).read_bytes()
    if args.destination:
        if not args.destination.resolve().is_relative_to(BASE):
            parser.error("write only inside the workspace")
        with args.destination.open("xb") as stream:
            stream.write(body)
    else:
        sys.stdout.buffer.write(body)
    with journal.open("a") as stream:
        stream.write(json.dumps({
            "source": args.source, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
            "action": "copy" if args.destination else "print",
        })+"\n")


if __name__ == "__main__":
    main()
