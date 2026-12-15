"""Regression checks for the scored December evidence and its decision rules."""

import copy
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "evaluations/reader-check-2026-12"
sys.path.insert(0, str(ROOT / "scripts"))
from validate import FROZEN_RECORDS  # noqa: E402

SPEC = importlib.util.spec_from_file_location("reader_score", FOLDER / "score.py")
SCORE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORE)


class ReaderChecks(unittest.TestCase):
    def test_records(self):
        for name in ("cases.json", "protocol.json", "followup.json", "followup-protocol.json", "reread.json"):
            path = FOLDER / name
            data = path.read_text(encoding="utf-8").encode()
            self.assertEqual(hashlib.sha256(data).hexdigest(), FROZEN_RECORDS[path.relative_to(ROOT).as_posix()])

    def test_first_series(self):
        report = SCORE.report(SCORE.load())
        self.assertEqual(report["unique_messages"], 53)
        strict = report["strict"]
        self.assertEqual([strict["runs"][m]["pass"] for m in SCORE.MODES], [0, 6, 10, 6, 9])
        self.assertEqual(strict["gains"], ["E1", "E3"])
        self.assertEqual(strict["losses"], [])
        self.assertEqual(report["permissive"]["gains"], ["E3"])
        self.assertTrue(report["advance"])

    def test_disputed_requirement_and_word_cap(self):
        case = copy.deepcopy(next(r for r in SCORE.load() if r["id"] == "E1"))
        self.assertTrue(SCORE.status(case, "base1")["direct"])
        self.assertFalse(SCORE.status(case, "base1")["pass"])
        self.assertTrue(SCORE.status(case, "base1", soft=True)["pass"])
        case["limit"] = 1
        self.assertFalse(SCORE.status(case, "base1", soft=True)["pass"])

    def test_new_veto_and_unnecessary_edit_block_promotion(self):
        rows = SCORE.load()
        next(r for r in rows if r["id"] == "E2")["results"]["test1"]["direct"][0][1] = 1
        next(r for r in rows if r["id"] == "F4")["results"]["test2"]["text"] += "!"
        report = SCORE.report(rows)
        self.assertFalse(report["gates"]["no_new_message_veto"])
        self.assertFalse(report["gates"]["controls_unchanged"])
        self.assertFalse(report["advance"])

    def test_followup(self):
        rows = SCORE.load(FOLDER / "followup.json", followup=True)
        report = SCORE.report(rows, followup=True)
        self.assertEqual(report["unique_messages"], 36)
        strict = report["strict"]
        self.assertEqual([strict["runs"][m]["pass"] for m in SCORE.MODES], [0, 7, 7, 6, 7])
        self.assertEqual(strict["gains"], ["U1"])
        self.assertEqual(report["permissive"]["losses"], ["V3"])
        self.assertEqual(report["permissive"]["net"], 0)
        self.assertFalse(report["advance"])

    def test_sensitivity_preserves_original_results(self):
        a = SCORE.load()
        b = SCORE.load(FOLDER / "followup.json", followup=True)
        before = copy.deepcopy((a, b))
        again = SCORE.with_new_readers(a, b)
        self.assertEqual((a, b), before)
        self.assertEqual([SCORE.summarize(rows)["net"] for rows in again], [0, 1])
        changed = set()
        for originals, repeated in zip((a, b), again):
            for x, y in zip(originals, repeated):
                for m in SCORE.MODES:
                    self.assertEqual(x["results"][m]["direct"], y["results"][m]["direct"])
                    if SCORE.status(x, m)["read"] != SCORE.status(y, m)["read"]:
                        changed.add(x["results"][m]["code"])
        self.assertEqual(len(changed), 8)
