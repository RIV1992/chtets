"""Reproduce the two compact trials independently of later instruction changes."""

from copy import deepcopy
import hashlib
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parents[1] / "evaluations" / "compact-rc"
SCORE = runpy.run_path(str(HERE / "score.py"))


class CompactStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = SCORE["read"]("plan.json")
        cls.cases = {t["id"]: t for t in cls.plan["fresh"]}
        cls.cases.update({i: cls.plan["museum"] for i in ("RF0", "RF1")})
        cls.first = SCORE["load"]("study")
        cls.result = SCORE["replay"]()

    def test_protocols(self):
        for name, digest in (
            ("plan.json", "463f32ab8becc389b29aa1e0a57a52962e512ab28b0f54f2e98281e258641393"),
            ("followup.json", "bb3fe91a1d945824bbfb4dfc1326ec4cab979d2b26d58c154be54d92779ba50a"),
        ):
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), digest)
            for case in SCORE["read"](name)["fresh"]:
                for item in case["checks"].values():
                    self.assertTrue(item["basis"])
                    self.assertTrue(all(1 <= i <= len(case["source"]) for i in item["basis"]))
        self.assertEqual(self.plan["changed"]["C"]["SKILL.md"],
                         SCORE["read"]("followup.json")["hashes"]["C"])

    def test_reversed_sides(self):
        pair = {"B": {"text": "first", "side": "R"}, "C": {"text": "second", "side": "L"}}
        totals = {a: SCORE["Counter"]() for a in pair}
        votes = [["L", "clearer", "", "first"], ["R", "clearer", "first", ""]]
        self.assertEqual(SCORE["voice"](pair, votes, totals), "C")
        self.assertEqual(totals["B"]["flagged_by_both"], 1)
        votes[1][0] = "tie"
        self.assertEqual(SCORE["voice"](pair, votes, totals), "split")
        votes[0][3] = "second"
        with self.assertRaisesRegex(ValueError, "excerpt"):
            SCORE["voice"](pair, votes, totals)

    def test_duplicate_reader(self):
        rows = deepcopy(self.first)
        task = rows["RF0"]["results"]
        task["C1"]["reader"] = task["B1"]["reader"]
        with self.assertRaisesRegex(ValueError, "reader assignment"):
            SCORE["compare"](self.plan, self.cases, rows)

    def test_distinct_endpoints(self):
        first = self.result["first"]
        self.assertEqual(first["fresh"]["voice"], {"B": 2, "C": 4, "split": 6})
        self.assertEqual(first["museum"]["B"]["pass"], 1)
        self.assertEqual(first["museum"]["C"]["pass"], 3)
        self.assertEqual(self.result["isolated"]["B"]["pass"], 2)
        self.assertEqual(self.result["wording"]["FR1"]["intact"]["split"], 1)
        for tid in ("RU2", "RF1"):
            self.assertEqual(self.result["wording"][tid]["intact"], {"partial": 4})
            self.assertEqual(self.result["wording"][tid]["edit"], {"correct": 4})

    def test_missing_repair(self):
        diag = SCORE["read"]("diagnostics.json")
        diag["wording"]["edits"]["RU2"][1][0][0] = "absent"
        with self.assertRaisesRegex(ValueError, "substitution"):
            SCORE["diagnostics"](self.cases, self.first, diag)

    def test_followup_and_late_revision(self):
        second = self.result["followup"]
        for arm, passes in (("C", 3), ("D", 1)):
            self.assertEqual(second["museum"][arm]["pass"], passes)
            self.assertEqual(second["museum"][arm]["reader_correct"], passes)
            self.assertEqual(second["fresh"][arm]["pass"], 4)
            self.assertEqual(second["fresh"][arm]["reader_correct"], 4)
            self.assertEqual(second["reused"][arm]["pass"], 10)
            self.assertEqual(second["reused"][arm]["reader_correct"], 11)
        self.assertEqual(self.result["late_revision"],
                         {"direct": "failed", "reception": "partial", "voice": "split"})
