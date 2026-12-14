"""Structure checks only. The exercise answers are editorial examples."""

import json
from pathlib import Path
import unittest
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1] / "research" / "author-contrast-2026-12"


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class AuthorContrastTest(unittest.TestCase):
    def setUp(self):
        self.rows = load("catalog.json")
        self.ids = {f"{p}{i:02}" for p in "BHP" for i in range(1, 11)}

    def test_pairs_and_origins(self):
        self.assertEqual(len(self.rows), 30)
        self.assertEqual({r["id"] for r in self.rows}, self.ids)
        self.assertEqual(len({r["original"] for r in self.rows}), 30)
        interviews = []
        for r in self.rows:
            for field in ("name", "award", "winning", "work", "part", "use", "topic"):
                self.assertTrue(r[field].strip())
            self.assertNotEqual(r["work_url"], r["interview_url"])
            for field in ("award_url", "work_url"):
                url = urlparse(r[field])
                self.assertEqual(url.scheme, "https")
                self.assertTrue(url.netloc)
            self.assertIn(r["format"], ("print", "broadcast"))
            interviews.append(r)
            if "extra" in r:
                interviews.append(r["extra"])
        self.assertEqual(sum(r["format"] == "broadcast" for r in self.rows), 12)
        self.assertEqual(len(interviews), 35)
        self.assertEqual(len({r["interview_url"] for r in interviews}), 35)
        for r in interviews:
            for field in ("interview", "prompt", "contrast", "medium"):
                self.assertTrue(r[field].strip())
            self.assertFalse({"speech", "text", "interview_ref", "work_ref"} & r.keys())
            url = urlparse(r["interview_url"])
            self.assertEqual(url.scheme, "https")
            self.assertTrue(url.netloc)

    def test_independent_practice(self):
        exercises = load("practice.json")
        self.assertEqual(set(exercises), self.ids)
        for item in exercises.values():
            self.assertEqual(set(item), {"title", "context", "draft", "option", "reason"})
            self.assertTrue(all(v.strip() for v in item.values()))
            self.assertNotEqual(item["draft"], item["option"])
        for name in ("README.md", "candidate.md"):
            self.assertTrue((ROOT / name).is_file())
