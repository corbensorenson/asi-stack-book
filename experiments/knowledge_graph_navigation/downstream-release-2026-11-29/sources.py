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
    args = parser.parse_args()
    menu = json.loads((BASE / "source-menu.json").read_text())
    if args.source is None:
        print(json.dumps(menu, indent=2))
        return
    if args.source not in menu:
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
