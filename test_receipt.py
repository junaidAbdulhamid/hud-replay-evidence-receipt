import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from receipt import assess

ROOT = Path(__file__).resolve().parent
DEMO = json.loads((ROOT / "demo.json").read_text())

class TestReceipt(unittest.TestCase):
    def setUp(self):
        self.doc = copy.deepcopy(DEMO)

    def test_demo(self):
        r = assess(self.doc)
        self.assertEqual((r["declared_passes"], r["trusted_passes"], r["expected_tasks"], r["verdict"]), (3, 1, 4, "HOLD"))
        self.assertEqual([r["mismatches"] for r in r["tasks"]], [["missing_replay"], [], ["fixture_revision"], ["final_room"]])

    def test_ready(self):
        self.doc["replays"] = [dict(x, rubric_pass=True) for x in self.doc["manifest"]]
        self.assertEqual(assess(self.doc)["verdict"], "READY")

    def test_order_independent(self):
        self.assertEqual(assess(self.doc), assess({k:list(reversed(v)) for k,v in self.doc.items()}))

    def test_false_comparable(self):
        self.doc["replays"][1]["rubric_pass"] = False
        r = assess(self.doc)
        self.assertTrue(r["tasks"][1]["comparable"])
        self.assertEqual(r["trusted_passes"], 0)

    def test_changed_rubric(self):
        self.doc["replays"][1]["rubric_revision"] = "room-v1"
        self.assertEqual(assess(self.doc)["tasks"][1]["mismatches"], ["rubric_revision"])

    def test_unexpected_replay(self):
        self.doc["replays"][0]["task"] = "unexpected"
        self.assertEqual(assess(self.doc)["tasks"][-1]["mismatches"], ["unexpected_task"])

    def test_duplicate(self):
        self.doc["replays"].append(self.doc["replays"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assess(self.doc)

    def test_no_manifest(self):
        self.doc["manifest"] = []
        with self.assertRaisesRegex(ValueError, "empty"):
            assess(self.doc)

    def test_integer_not_bool(self):
        self.doc["replays"][0]["rubric_pass"] = 1
        with self.assertRaisesRegex(ValueError, "Boolean"):
            assess(self.doc)

    def test_demo_cli(self):
        r = subprocess.run([sys.executable, "-B", str(ROOT/"receipt.py"), str(ROOT/"demo.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout), assess(self.doc))

    def test_deep_json_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "too-deep.json"
            path.write_text("[" * 15000 + "0" + "]" * 15000)
            run = subprocess.run(
                [sys.executable, "-B", str(ROOT/"receipt.py"), str(path)],
                capture_output=True, text=True,
            )
        self.assertEqual(run.returncode, 2)
        self.assertIn("invalid input:", run.stderr)
        self.assertNotIn("Traceback", run.stderr)
