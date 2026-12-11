import json
import subprocess
import sys
import unittest
from pathlib import Path
from noticegrid import load, normalize

ROOT = Path(__file__).resolve().parents[1]


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((ROOT / "fixtures/batch.json").read_text())

    def test_normalized_retries(self):
        batch = load(self.raw)
        self.assertEqual(len(batch["rules"]), 13)
        self.assertEqual(len(batch["notices"]), 7)
        self.assertEqual(batch["notices"][0]["id"], "Z9")

    def test_unicode(self):
        self.assertEqual(normalize("STRASSE"), normalize("Straße"))
        self.assertEqual(normalize("cafe\u0301"), "café")
        self.assertNotEqual(normalize("fire!"), normalize("fire"))

    def test_conflict(self):
        self.raw["notices"][-1]["tokens"] = []
        with self.assertRaises(ValueError):
            load(self.raw)

    def test_unknown_tenant(self):
        self.raw["rules"][0]["tenant"] = "UNKNOWN"
        with self.assertRaises(ValueError):
            load(self.raw)

    def test_cli_validation(self):
        run = subprocess.run([sys.executable, "noticegrid.py", "--validate"], cwd=ROOT,
                             capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout), {"tenants": 3, "rules": 13, "notices": 7})


if __name__ == "__main__":
    unittest.main()
