"""Integrity checks for the masked intent comparisons, independent of future releases."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parents[1] / "evaluations" / "intent-links"
SCORE = runpy.run_path(str(HERE / "score.py"))


class IntentLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = SCORE["read"](HERE / "plan.json")
        cls.first = SCORE["load"]("study")

    def test_locked_sources(self):
        for name, digest in (
            ("plan.json", "f1d02e2292809dcb6bfb7cf74d5318bc858d71d995d0d242ecb0f2babc0f7142"),
            ("confirmation.json", "aac0183c8a9c4ed8cb11f9aa716f1f0a8aea663253c3be0bad339f57fe82e345"),
        ):
            self.assertEqual(sha256((HERE / name).read_bytes()).hexdigest(), digest)
            for family in SCORE["read"](HERE / name)["families"]:
                self.assertEqual(family["source"].count("{pivot}"), 1)
                options = family["variants"]
                self.assertIn("U", options)
                self.assertEqual(len(options), len({v["pivot"] for v in options.values()}))

    def test_unknown_motive_and_recovery_are_separate(self):
        row = deepcopy(self.first["FRU"]["results"]["R1"])
        case = SCORE["inputs"](self.plan)["FRU"]
        self.assertEqual(SCORE["grade"](row, case), ("false", "fail", "wrong"))
        row["direct"][0] = ["clear", [], "", ""]
        self.assertEqual(SCORE["grade"](row, case), ("split", "split", "wrong"))

    def test_repeated_variant_rejected(self):
        records = deepcopy(self.first)
        first = records["RUA"]["results"]["R1"]
        first["reader"] = records["RUB"]["results"]["R1"]["reader"]
        with self.assertRaisesRegex(ValueError, "reader coverage"):
            SCORE["recount"](self.plan, records)

    def test_pair_sides_reversed(self):
        a, b = {"side": "R"}, {"side": "L"}
        votes = [["L", "natural"], ["R", "natural"]]
        self.assertEqual(SCORE["preference"](a, b, votes, "XY"), "Y")
        votes[1][0] = "tie"
        self.assertEqual(SCORE["preference"](a, b, votes, "XY"), "split")

    def test_first_round(self):
        summary = SCORE["recount"](self.plan, self.first)
        self.assertEqual(summary["complete_sets"], {"R": 4, "X": 4})
        self.assertEqual(summary["supported"]["X"]["direct_pass"], 12)
        self.assertEqual(summary["supported"]["X"]["reader_split"], 1)
        for arm in "RX":
            self.assertEqual(summary["unstated"][arm]["link_false"], 2)

    def test_confirmed_controls_and_review(self):
        for name, digest in (
            ("confirmation.json", "aac0183c8a9c4ed8cb11f9aa716f1f0a8aea663253c3be0bad339f57fe82e345"),
            ("review.json", "ce82cc67fae6831d3157b561cbd75bd6001e56fbac985cf17cb59487a2360e9e"),
        ):
            self.assertEqual(sha256((HERE / name).read_bytes()).hexdigest(), digest)
        summary = SCORE["replay"]()
        second = summary["confirmation"]
        self.assertEqual(second["complete_sets"], {"X": 2, "Y": 4})
        self.assertEqual(second["control"]["X"]["direct_pass"], 14)
        self.assertEqual(second["control"]["Y"]["direct_pass"], 13)
        self.assertEqual(second["control"]["Y"]["reader_correct"], 11)
        review = summary["review"]
        self.assertEqual(review["fresh"]["B"]["decision_ok"], 11)
        self.assertEqual(review["reused"]["B"]["decision_ok"], 8)
        self.assertEqual(review["reused"]["A"]["sound"], 11)

    def test_keep_must_be_verbatim(self):
        records = SCORE["load"]("review")
        records["FRU"]["results"]["A1"]["decision"] = "keep"
        with self.assertRaisesRegex(ValueError, "decision and text"):
            SCORE["audit"](SCORE["read"](HERE / "review.json"), records,
                           {"study": self.first, "confirmation": SCORE["load"]("confirmation")})
