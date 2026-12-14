"""Regression checks for the voice study, follow-ups and reader ballots."""

import copy
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "evaluations/voice-2026-12"
sys.path.insert(0, str(ROOT / "scripts"))
from validate import FROZEN_RECORDS  # noqa: E402


def module(name):
    spec = importlib.util.spec_from_file_location(name, FOLDER / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SCORE = module("score")
BALLOT = module("ballot")


class VoiceTrial(unittest.TestCase):
    def test_published_inputs(self):
        for name in ("protocol", "en", "fr", "ru", "brief", "repair", "spoken"):
            path = FOLDER / (name + ".json")
            raw = path.read_text(encoding="utf-8").encode()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),
                             FROZEN_RECORDS[path.relative_to(ROOT).as_posix()])

    def test_result_and_limits(self):
        report = SCORE.all_results()
        main = report["main"]
        self.assertEqual((main["edits"], main["pairs"]), (125, 62))
        self.assertFalse(main["replicate"])
        for scheme in ("strict", "lenient"):
            r = main[scheme]
            self.assertEqual((r["gains"], r["losses"]), (["R2"], []))
            self.assertEqual([r["arms"][a]["runs"] for a in "bc"], [[10, 13, 12], [13, 10, 13]])
            self.assertEqual([r["arms"][a]["counts"]["safe"] for a in "bc"], [40, 36])
            self.assertEqual([r["arms"][a]["counts"]["voice"] for a in "bc"], [40, 45])
            self.assertEqual(r["preferences"], dict(b=7, c=14, split=5, tied=9, excluded=10))
        self.assertEqual(report["brief"]["adequate"], 125)
        self.assertEqual([len(report["brief"]["arms"][a]["majority"]) for a in "bc"], [14, 15])

    def test_reversed_sides_and_exact_ties(self):
        row = dict(runs=dict(b1="x", c1="y", b2="y", c2="x", b3="x", c3="x"),
                   pairs={"p": dict(ids=["x", "y"], first="y", votes=[["A", "1"], ["B", "2"]])})
        self.assertEqual(SCORE.preference(row, "1"), ["c", "c"])
        self.assertEqual(SCORE.preference(row, "2"), ["b", "b"])
        self.assertEqual(SCORE.preference(row, "3"), ["=", "="])

    def test_voice_cannot_override_a_fact_or_cap(self):
        rows = SCORE.load()
        item = next(r for r in rows if r["id"] == "E1")
        self.assertTrue(SCORE.mark(item, "c1")["passed"])
        grade = item["edits"][item["runs"]["c1"]]["meaning"][0]
        grade[0] = "011"
        self.assertFalse(SCORE.mark(item, "c1")["passed"])
        self.assertTrue(SCORE.mark(item, "c1", True)["passed"])
        item["limit"] = 1
        self.assertFalse(SCORE.mark(item, "c1", True)["passed"])

    def test_missing_review_and_control_change(self):
        rows = SCORE.load()
        sample = copy.deepcopy(rows[0])
        sample["pairs"] = {}
        with self.assertRaises(ValueError):
            SCORE.validate(sample)
        control = next(r for r in rows if r["id"] == "R8")
        e = copy.deepcopy(control["edits"][control["runs"]["c1"]])
        control["edits"]["revision"] = e
        control["runs"]["c1"] = "revision"
        e["text"] += "!"
        old = control["runs"]["b1"]
        control["pairs"]["new"] = dict(ids=sorted([old, "revision"]), first=old,
                                        votes=[["=", "tie"], ["=", "tie"]])
        SCORE.validate(control)
        self.assertEqual(SCORE.summarize(rows)["arms"]["c"]["changes"], ["R8/1"])
        self.assertEqual(SCORE.summarize(rows)["arms"]["b"]["changes"], [])
        self.assertFalse(SCORE.report(rows)["gates"]["exact"])

    def test_followups_scored_separately(self):
        repair, chat = SCORE.followup(), SCORE.followup(chat=True)
        self.assertEqual([len(repair[a]["both"]) for a in "bcr"], [3, 4, 4])
        self.assertFalse(repair["changed"] or chat["changed"])
        self.assertEqual(chat["checks"], [3, 3, 3, 0, 3, 0])
        self.assertEqual([len(chat[a]["unanimous"]) for a in "bn"], [8, 8])
        self.assertEqual(chat["neither"], [])


class AuthorResponse(unittest.TestCase):
    def setUp(self):
        tasks = SCORE.read_record("spoken", FOLDER)["tasks"]
        self.packet, self.key = BALLOT.packets(tasks, seed=3)
        self.ids = list(self.key)

    def test_blind_sheet(self):
        self.assertEqual(len(self.packet["items"]), 16)
        for row in self.packet["items"]:
            self.assertEqual(set(row), {"brief", "A", "B", "id", "task"})
            self.assertEqual({self.key[row["id"]][s] for s in "AB"}, {"b", "n"})

    def test_neither_is_a_separate_outcome(self):
        answers = [dict(id=i, choice=s) for i, s in zip(self.ids, ("A", "both", "neither", "skip"))]
        counts = BALLOT.decode(self.key, answers)["counts"]
        self.assertEqual([counts[s] for s in ("both", "neither", "skip", "unanswered")], [1, 1, 1, 12])
        self.assertEqual(counts[self.key[self.ids[0]]["A"]], 1)
        for bad in (answers * 2, [dict(id="?", choice="A")], [dict(id=self.ids[0], choice="bad")]):
            with self.assertRaises(ValueError):
                BALLOT.decode(self.key, bad)
