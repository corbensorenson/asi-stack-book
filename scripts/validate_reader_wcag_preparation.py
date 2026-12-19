#!/usr/bin/env python3
"""Run the curated reader HTML WCAG-preparation release gate."""

from __future__ import annotations

import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NODE_SCRIPT = ROOT / "scripts" / "validate_curated_reader_wcag_preparation.js"


def main() -> None:
    # Keep Node in the registry's supervised process group and stream both
    # channels directly to its bounded log. No intermediate capture buffer.
    os.chdir(ROOT)
    os.execvp("node", ["node", str(NODE_SCRIPT), *sys.argv[1:]])


if __name__ == "__main__":
    main()
