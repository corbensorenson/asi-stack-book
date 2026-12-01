"""An altered historical lookup count must fail even as a valid JSON packet."""

import json
from pathlib import Path
import subprocess
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_historical_comparison as history


class HistoricalDoryRows(unittest.TestCase):
    def test_changed_accepted_count(self):
        records = json.loads((history.HISTORY / "comparisons.json").read_text())
        names = ("scifact-dory-handoff-2026-11-29", "dory-compact-citation-2026-11-30")
        with ZipFile(history.HISTORY / "verified-routes.zip") as routes:
            for name in names:
                with self.subTest(name=name):
                    record = records[name]
                    receipt_path = history.STUDIES / name / "retained/live-verification.json"
                    receipt = json.loads(subprocess.check_output(
                        ["git", "show", f"{record['results_commit']}:{receipt_path}"], cwd=ROOT))
                    packet = json.loads(routes.read(receipt["routes"][history.DORY_POLICY]))
                    history.verify_dory_rows(packet, record["site_commit"])
                    rows = packet["fixed_checkpoint"]
                    rows["rows"][0][rows["columns"].index("accepted")] = 0
                    with self.assertRaisesRegex(ValueError, "measurement differs from the retained run"):
                        history.verify_dory_rows(packet, record["site_commit"])


if __name__ == "__main__":
    unittest.main()
