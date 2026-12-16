"""Integrity checks and counterexamples for the recorded comparison."""

from copy import deepcopy
import hashlib
from pathlib import Path
import runpy
import unittest

STUDY = Path(__file__).resolve().parents[1] / "evaluations" / "semantic-comparison-v1"
SCORER = runpy.run_path(str(STUDY / "score.py"))


class SemanticComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, cls.keys, cls.rows = SCORER["load"]()
        cls.summary = SCORER["compare"](cls.cases, cls.keys, cls.rows)

    def test_plans(self):
        for name, digest in (
            ("protocol.json", "451fc5f957d7c166ac9a41a23b962c3acc99b002303f5ffcc973b74700190bf0"),
            ("transfer.json", "51f58fe00f184c3880cacc3e7d8f1563b1c005694f9c7e17802888b476ec1753"),
        ):
            self.assertEqual(hashlib.sha256((STUDY / name).read_bytes()).hexdigest(), digest)
        for plot in SCORER["PLOTS"]:
            case, key = self.cases[plot], self.keys[plot]
            source = case["source"]
            distance = plot[1] == "F"
            self.assertEqual(" ".join(source).count("{X}"), 0 if distance else 1)
            self.assertEqual(len(set(case["values"])), 0 if distance else 2)
            self.assertEqual(len(key["keys"]), 2)
            for check in key["checks"]:
                self.assertIn(check["kind"], {"change", "keep", "open"})
                self.assertTrue(check["basis"] and 1 <= min(check["basis"]))
                self.assertLessEqual(max(check["basis"]), len(source))
                self.assertEqual(len(check["test"]), 2)
                if distance:
                    self.assertEqual(check["test"][0], check["test"][1])

    def test_counts_are_per_plot_and_per_generation(self):
        self.assertEqual(self.summary["unique_edits"], 93)
        self.assertEqual(self.summary["restraint"], {"A": 12, "B": 12})
        for family in self.summary["families"].values():
            self.assertEqual(family["stable"], {"both": 3})
            self.assertEqual(family["matched"], {"both": 12})
            for arm in "AB":
                for metric in ("pass", "free_correct", "prompted_correct"):
                    self.assertEqual(family[arm][metric], 12)

    def test_missing_slot_or_reused_reader_fails(self):
        data = deepcopy(self.rows)
        data["RC0"]["A1"]["reader"] = data["RC0"]["B1"]["reader"]
        with self.assertRaisesRegex(ValueError, "reader coverage"):
            SCORER["validate"](data)
        del data["RC0"]["B1"]
        with self.assertRaisesRegex(ValueError, "RC0"):
            SCORER["validate"](data)

    def test_one_split_blocks_stability_without_changing_reception(self):
        data = deepcopy(self.rows)
        data["RC0"]["B2"]["votes"][0][0].append("pickupGate")
        group = SCORER["compare"](self.cases, self.keys, data)["families"]["C"]
        self.assertEqual(group["stable"], {"both": 2, "A_only": 1})
        self.assertEqual(group["matched"], {"both": 11, "A_only": 1})
        for k in ("repeat_disagreement", "split", "keep"):
            self.assertEqual(group["B"][k], 1)
        self.assertEqual(group["B"]["prompted_correct"], 12)

    def test_voice_and_length_have_different_effects(self):
        row = deepcopy(self.rows["FT0"]["A1"])
        row["votes"][0][2] = "awkward repetition"
        direct = SCORER["direct"]
        self.assertTrue(direct(row, self.keys["FT"], 70)["pass"])
        self.assertFalse(direct(row, self.keys["FT"], 1)["pass"])
        self.assertEqual(SCORER["words"]("до 9:45 — у ворот № 3"), 5)
        row["free"]["votes"] = ["correct", "partial"]
        self.assertEqual(SCORER["reception"](row["free"]), "split")

    def test_post_hoc_checks_remain_distinct(self):
        self.assertEqual(self.summary["separate_probes"], {
            "altered": 12, "intact": 12, "correct": 12, "partial": 12, "wrong": 12})
        self.assertEqual(self.summary["exploratory_voice"], {
            "both": 12, "identical": 1, "A": 2, "B": 1, "neither": 1})
        self.assertEqual(self.summary["follow_up"]["volunteered_by"], ["r012", "r052"])
        audit = self.summary["follow_up"]["museum"]
        self.assertEqual(audit["B"], {"ambiguous": 3, "omitted": 1})
        self.assertEqual(audit["C"], {"ambiguous": 2})
        self.assertEqual(audit["D"], {"omitted": 2})
        self.assertEqual(audit["worked"], {"named": 1})
        for case in self.summary["follow_up"]["fresh"].values():
            for arm in "BD":
                self.assertEqual(case[arm]["pass"], 2)
                self.assertEqual(case[arm]["correct"], 2)
