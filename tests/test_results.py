"""Lossless reuse of texts and reviews in new experimental records."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ResultTests(unittest.TestCase):
    def run_tool(self, command, data, *, invalid=False):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "data.json"
            path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/results.py"), command, str(path)],
                                    capture_output=True, encoding="utf-8")
            if invalid:
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("invalid result data", result.stderr)
                self.assertFalse(result.stdout)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                if command != "check":
                    return json.loads(result.stdout)

    def test_round_trip_preserves_slots_provenance_and_disagreement(self):
        first = {"text": "À mardi.\n", "read": [[1, "точно"]], "handover": "Tuesday"}
        cases = [
            {"id": "a", "source": "A", "results": {"base": first, "repeat": first,
             "second": {**first, "read": [[0, "неясно"]]}}},
            {"id": "b", "source": "B", "results": {"trial": {**first, "text": "À mardi."}}},
        ]
        data = self.run_tool("pack", cases)
        self.assertEqual(len(data["messages"]), 2)
        self.assertEqual(len(data["assessments"]), 3)
        self.assertEqual(data["runs"]["a"]["base"], data["runs"]["a"]["repeat"])
        self.assertEqual(self.run_tool("expand", data), cases)

    def test_rejects_duplicate_ids_keys_and_dangling_or_unused_records(self):
        case = {"id": "a", "results": {"x": {"text": "Hi"}}}
        self.run_tool("pack", [case, case], invalid=True)
        self.run_tool("pack", '[{"id":"a","id":"b","results":{"x":{"text":"Hi"}}}]', invalid=True)
        data = self.run_tool("pack", [case])
        self.run_tool("check", data)
        self.run_tool("check", {**data, "messages": {}}, invalid=True)
        data["assessments"]["unused"] = {"text": "m1"}
        self.run_tool("check", data, invalid=True)

    def test_documented_example_and_new_study_files(self):
        guide = (ROOT / "docs/results.md").read_text(encoding="utf-8")
        example = json.loads(guide.split("```json\n", 1)[1].split("```", 1)[0])
        packed = self.run_tool("pack", example)
        self.assertEqual(self.run_tool("expand", packed), example)
        for path in (ROOT / "evaluations").rglob("*.results.json"):
            with self.subTest(path=path):
                self.run_tool("check", path.read_text(encoding="utf-8"))
