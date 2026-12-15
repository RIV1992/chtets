"""Exercise the local reading packets and the fixed comparison independently of the model."""

import copy
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "evaluations/question-check-2026-12"
sys.path.insert(0, str(ROOT / "scripts"))
from validate import FROZEN_RECORDS  # noqa: E402


def module(name):
    spec = importlib.util.spec_from_file_location(name, FOLDER / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


READ = module("readback")
SCORE = module("score")


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.task = dict(source="Use only the form.", draft="We prefer the form.",
                         questions=["How do I submit?"])
        self.a = dict(id=READ.packet(self.task, "source")["id"], answers=["Form only."])
        self.b = dict(id=READ.packet(self.task, "draft")["id"], answers=["The form is preferred."])

    def test_isolation_and_pairing(self):
        for side in ("source", "draft"):
            packet = READ.packet(self.task, side)
            self.assertEqual(set(packet), {"instructions", "id", "questions", "message"})
            self.assertEqual(packet["message"], self.task[side])
        pair = READ.compare(self.task, self.a, self.b)["comparisons"][0]
        self.assertEqual(pair["source_answer"], self.a["answers"][0])
        self.assertEqual(pair["draft_answer"], self.b["answers"][0])

    def test_swapped_stale_or_incomplete_answers(self):
        with self.assertRaises(ValueError):
            READ.compare(self.task, self.b, self.a)
        with self.assertRaises(ValueError):
            READ.compare(dict(self.task, draft="Changed."), self.a, self.b)
        with self.assertRaises(ValueError):
            READ.compare(self.task, self.a, dict(self.b, answers=[]))

    def test_bad_question_set(self):
        for qs in ([], [" "], ["Q", "Q"], list("ABCD")):
            with self.subTest(qs=qs), self.assertRaises(ValueError):
                READ.packet(dict(self.task, questions=qs), "source")


class QuestionStudyTests(unittest.TestCase):
    def test_published_inputs_and_records(self):
        for name in ("protocol.json", "en.json", "fr.json", "ru.json", "audit.json", "paired.json", "ordinary.json"):
            path = FOLDER / name
            digest = hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest()
            self.assertEqual(digest, FROZEN_RECORDS[path.relative_to(ROOT).as_posix()])

    def test_original_and_secondary_counts(self):
        cases = SCORE.load()
        saved = copy.deepcopy(cases)
        other = SCORE.with_context(cases)
        self.assertEqual(cases, saved)
        for group, expected in ((cases, [11, 10, 9]), (other, [13, 13, 13])):
            result = SCORE.report(group)
            self.assertEqual(result["unique_messages"], 113)
            counts = [len(result["strict"]["arms"][a]["consistent"]) for a in SCORE.ARMS]
            self.assertEqual(counts, expected)
            self.assertFalse(result["replicate"])
        self.assertEqual(SCORE.summarize(cases)["losses"], ["E4", "F5"])
        self.assertEqual(SCORE.summarize(other)["gains"], ["E8"])
        self.assertEqual(SCORE.summarize(other)["losses"], ["F5"])

    def test_strict_requires_both_readers_and_both_votes(self):
        case = next(c for c in SCORE.load() if c["id"] == "F2")
        mode = "questions1"
        self.assertTrue(SCORE.status(case, mode)["pass"])
        msg = case["messages"][case["variants"][mode]]
        msg["readings"][1]["reviews"][1][0] = "110"
        self.assertFalse(SCORE.status(case, mode)["pass"])
        self.assertTrue(SCORE.status(case, mode, soft=True)["pass"])
        for review in msg["direct"]:
            review[1] = 1
        self.assertFalse(SCORE.status(case, mode, soft=True)["pass"])

    def test_one_run_is_insufficient(self):
        r = SCORE.summarize(SCORE.load())
        self.assertEqual(r["runs"]["questions1"]["pass"], 14)
        self.assertEqual(r["runs"]["questions2"]["pass"], 9)
        self.assertEqual(len(r["arms"]["questions"]["consistent"]), 9)
        self.assertEqual(r["arms"]["questions"]["control_edits"], [])

    def test_selected_repairs_are_separate_from_the_main_trial(self):
        cases = SCORE.load()
        first = SCORE.paired(cases)
        second = SCORE.paired(cases, comparison=True)
        self.assertEqual(first["before"], [])
        self.assertEqual(first["after"], ["E1", "F1", "F9", "R1"])
        self.assertEqual(second["ordinary"], ["E1", "F1", "R1"])
        self.assertEqual(second["after"], ["E1", "F9", "R1"])
        self.assertEqual(second["changed_controls"], [])
