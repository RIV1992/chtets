"""Replay a historical trial independently of later edits to the live core."""
from pathlib import Path
import runpy
import unittest

EVAL = Path(__file__).resolve().parents[1] / "evaluations/actor-reasons-v1"
SCORER = runpy.run_path(str(EVAL / "score.py"))


class ActorReasonsTests(unittest.TestCase):
    def test_recorded_decisions(self):
        scores = SCORER["totals"]()
        for arm in ("base", "main", "rc3", "candidate"):
            self.assertEqual(scores["first"][arm], 12)
            self.assertEqual(scores["additional"][arm], 6)
        self.assertEqual(scores["control_decisions_correct"], [16, 16])

    def test_veto_and_length_follow_the_right_arm_after_shuffling(self):
        data = SCORER["read"]("study.results.json")
        case = SCORER["TOOLS"]["expand"](data)[0]
        case["panels"][1]["accept"][case["panels"][1]["order"].index("candidate")] = 0
        case["results"]["main"]["text"] = "word " * (case["cap"] + 1)
        self.assertEqual(SCORER["decode"](case),
                         dict(main=False, candidate=False, rc3=True, base=True))
        case["panels"][0]["order"] = ["main"] * 4
        with self.assertRaises(ValueError):
            SCORER["decode"](case)
