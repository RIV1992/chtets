"""Integrity checks for the two shortening rounds. No new generations."""

from copy import deepcopy
import hashlib
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parents[1] / "evaluations" / "shortening-v1"
SCORER = runpy.run_path(str(HERE / "score.py"))


class ShorteningStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.data = SCORER["load"]("plan.json", "study.results.json")
        cls.summary = SCORER["replay"]()

    def test_plans_and_source_anchors(self):
        for name, digest in (
            ("plan.json", "79ebd6f047fd5d013ed622d1735d03f59ca667f1cbb4fc0cc0e5bfd69cad47fa"),
            ("confirmation.json", "8a030be97b67097eaf21bfb978ae3dbe59e6f34d0df1e3ed45c1ff4df51472fd"),
        ):
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), digest)
            for case in SCORER["read"](name)["fresh"]:
                for criterion in case["required"].values():
                    self.assertTrue(criterion["basis"])
                    self.assertGreaterEqual(min(criterion["basis"]), 1)
                    self.assertLessEqual(max(criterion["basis"]), len(case["source"]))

    def test_missing_session_rejected(self):
        data = deepcopy(self.data)
        del data["RF0"]["X1"]
        with self.assertRaisesRegex(ValueError, "run coverage"):
            SCORER["compare"](self.plan, data)

    def test_ambiguity_and_missing_companion_remain_distinct(self):
        entry = self.data["RF0"]
        self.assertEqual(entry["S1"]["direct"][0][0], ["identity"])
        self.assertEqual(entry["S2"]["direct"][0][0], ["companion"])
        self.assertEqual(self.summary["first"]["museum"]["X"]["split"], 1)

    def test_visitor_doubt_does_not_change_decision_vote(self):
        response = {"text": "Which list?", "votes": [
            ["correct", "Which list?"], ["correct", ""]]}
        self.assertEqual(SCORER["reading"](response), ("correct", True))
        response["votes"][0][0] = "partial"
        self.assertEqual(SCORER["reading"](response), ("split", True))

    def test_paired_results_stay_separate(self):
        for stage in ("first", "confirmation"):
            for family in ("required", "boundary"):
                for arm in "SX":
                    counts = self.summary[stage][family][arm]
                    self.assertEqual(counts["stable_plots"], 3)
                    self.assertEqual(counts["prompted_correct"], 6)
        museum = self.summary["confirmation"]["museum"]
        self.assertEqual(museum["S"]["failed"], 4)
        self.assertEqual(museum["X"]["pass"], 4)
        self.assertEqual(museum["X"]["prompted_correct"], 3)
        self.assertEqual(museum["X"]["prompted_wrong"], 1)
        self.assertEqual(self.summary["development"]["Y"]["failed"], 3)
        for group in self.summary["separate_probe"].values():
            self.assertEqual(group["both_items"], 4)
            self.assertEqual(group["permission_concern"], 0)

    def test_detached_excerpt_is_invalid(self):
        response = {"text": "Which list?", "votes": [
            ["partial", "Which file?"], ["partial", ""]]}
        with self.assertRaisesRegex(ValueError, "unmatched excerpt"):
            SCORER["reading"](response)
