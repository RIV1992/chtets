"""Protect recorded calibration evidence and test the decision logic without model calls."""

import hashlib
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / "evaluations/semantic-dependencies-v1"
SCORER = runpy.run_path(str(ROOT / "score.py"))
# The protocol and retest also bind the original cases, rubrics, controls and votes.
FROZEN = {
    "protocol.json": "036e5eb536ce42c31b7f50a99c3459e72a53621a717db34c985059e16bc86f02",
    "reader-retest.json": "aa5feb86e82ed1e464f82c8159dbbc70808c6a2ff7b0c43e8dfcd76f623fa607",
    "reader-retest.results.json": "564f5048b67b3bc3f402398fac288cb6f201324e9d69095672eec1926a74244b",
}


class SemanticPilot(unittest.TestCase):
    def setUp(self):
        self.data = SCORER["load"]()
        self.cases = self.data[-1]

    def replay(self):
        return SCORER["score"](*self.data)

    def test_decisions_remain_separate(self):
        for name, expected in FROZEN.items():
            raw = (ROOT / name).read_text(encoding="utf-8").encode()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), expected, name)
        result = self.replay()
        self.assertFalse(result["initial_gate"])
        self.assertTrue(result["retest_gate"])
        self.assertTrue(result["ready_for_study_design"])
        self.assertEqual(result["observations"]["C/current_asked"], "split")
        self.assertEqual(result["counts"]["fault localized passed"], 8)
        self.assertEqual(result["counts"]["valid accepted passed"], 8)
        self.assertEqual(result["counts"]["reading controls passed"], 8)
        self.assertEqual(result["counts"]["repeat controls passed"], 6)
        self.assertEqual(result["counts"]["reading free passed"], 3)
        self.assertEqual(result["counts"]["reading asked passed"], 2)

    def test_retest_cannot_shadow_the_initial_record(self):
        expand = SCORER["TOOLS"]["expand"]
        initial = expand(SCORER["read"]("study.results.json"))
        retest = expand(SCORER["read"]("reader-retest.results.json"))
        retest.append(initial[0])
        with patch.dict(SCORER["TOOLS"], {"expand": lambda obj: initial if "C" in obj["cases"] else retest}):
            with self.assertRaisesRegex(ValueError, "retest IDs"):
                SCORER["load"]()

    def test_missing_vote_is_not_agreement(self):
        self.cases["F"]["near"]["votes"].pop()
        with self.assertRaisesRegex(ValueError, "two independent votes"):
            self.replay()

    def test_unknown_criterion_is_not_a_valid_failure(self):
        self.cases["T"]["current"]["votes"][0] = [["taste"], "Preference"]
        with self.assertRaisesRegex(ValueError, "unknown or repeated check"):
            self.replay()

    def test_rejecting_for_the_wrong_reason_fails_calibration(self):
        self.cases["C"]["miss_guide"]["votes"] = [[["title"], "Wrong location"]] * 2
        report = self.replay()
        self.assertEqual(report["counts"]["fault localized passed"], 7)
        self.assertFalse(report["ready_for_study_design"])

    def test_bad_prompted_reading_blocks_retest(self):
        self.cases["M"]["asked_1"]["votes"] = [["wrong", "Wrong channel"]] * 2
        self.assertFalse(self.replay()["retest_gate"])

    def test_retest_split_is_not_averaged(self):
        self.cases["R"]["free_1"]["votes"][0] = ["partial", "Omitted threshold"]
        result = self.replay()
        self.assertEqual(result["observations"]["R/free_1"], "split")
        self.assertFalse(result["ready_for_study_design"])

    def test_retest_does_not_clear_an_unrelated_disagreement(self):
        self.cases["T"]["current_free"]["votes"][0] = ["partial", "Missing reason"]
        self.assertFalse(self.replay()["ready_for_study_design"])

    def test_control_text_is_frozen(self):
        self.cases["E"]["match"]["text"] += " Extra words."
        with self.assertRaisesRegex(ValueError, "controls changed"):
            self.replay()
