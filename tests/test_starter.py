import json
import subprocess
import sys
import unittest
from pathlib import Path
from cli import validate, process
from generate import generate

ROOT = Path(__file__).resolve().parents[1]


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "fixtures/shifts.json").read_text())

    def test_valid_snapshot_preserves_order(self):
        shift = validate(self.data[0])
        self.assertEqual([j["job_id"] for j in shift["jobs"]], list("ABCDEFG"))

    def test_repeated_job_invalid(self):
        raw = self.data[0]
        raw["jobs"].append(raw["jobs"][0])
        self.assertIsNone(validate(raw))

    def test_unknown_recipe_invalid(self):
        self.data[0]["jobs"][0]["recipe"] = "unknown"
        self.assertIsNone(validate(self.data[0]))

    def test_invalid_result(self):
        self.assertEqual(process(self.data[4]), {"shift_id":"BAD", "status":"invalid_shift"})
        self.assertEqual(process(None), {"shift_id":None, "status":"invalid_shift"})

    def test_generator_valid(self):
        self.assertEqual(len(validate(generate(100)[0])["jobs"]), 100)

    def test_cli_output_order(self):
        result = subprocess.run([sys.executable, str(ROOT / "cli.py"), str(ROOT / "fixtures/shifts.json")],
                                capture_output=True, text=True, check=True)
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([row["shift_id"] for row in rows], [s["shift_id"] for s in self.data])
        self.assertEqual(rows[4]["status"], "invalid_shift")


if __name__ == "__main__":
    unittest.main()
