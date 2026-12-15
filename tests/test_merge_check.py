"""Protect the November trial independently of later edits to the skill."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "evaluations/merge-check-2026-11"
sys.path.insert(0, str(ROOT / "scripts"))
from validate import FROZEN_RECORDS, validate  # noqa: E402


def sha(data):
    return hashlib.sha256(data).hexdigest()


class MergeCheckTests(unittest.TestCase):
    def test_published_data(self):
        for name in ("cases.json", "candidate.json"):
            with self.subTest(name=name):
                path = RECORD / name
                data = path.read_text(encoding="utf-8").encode("utf-8")
                self.assertEqual(sha(data), FROZEN_RECORDS[path.relative_to(ROOT).as_posix()])

    def test_validator_detects_tampering_and_missing_file(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            folder = root / RECORD.relative_to(ROOT)
            shutil.copytree(RECORD, folder)
            cases = folder / "cases.json"
            cases.write_text("{}\n", encoding="utf-8")
            (folder / "candidate.json").unlink()
            # This minimal fixture has no unrelated documentation or package files.
            errors = validate(root)
            self.assertTrue(any("cases.json: published record changed" in e for e in errors))
            self.assertIn("missing published record: evaluations/merge-check-2026-11/candidate.json", errors)

    def test_both_answers_and_criteria(self):
        cases = json.loads((RECORD / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(set(cases), {"merge", "letter"})
        for name, count in (("merge", 6), ("letter", 3)):
            with self.subTest(name=name):
                case = cases[name]
                self.assertTrue(case["brief"].strip())
                self.assertEqual(len(case["criteria"]), count)
                self.assertTrue(all(c.strip() for c in case["criteria"]))
                answers = case["first_outputs"]
                self.assertEqual(set(answers), {"published", "candidate"})
                self.assertTrue(all(a.strip() for a in answers.values()))

    def test_reconstruct_historical_candidate(self):
        # The digest test still protects both records in source-only distributions.
        if not shutil.which("git"):
            self.skipTest("git apply unavailable")
        data = (RECORD / "candidate.json").read_text(encoding="utf-8").encode("utf-8")
        self.assertEqual(sha(data), FROZEN_RECORDS["evaluations/merge-check-2026-11/candidate.json"])
        spec = json.loads(data)
        self.assertEqual(spec["status"], "evaluation only")
        self.assertEqual(spec["baseline_commit"], "e39e993b1116a0d7f8d08622b05bffa989005964")
        self.assertEqual([x["path"] for x in spec["files"]], [
            "skills/chtets/SKILL.md", "skills/chtets/references/meaning-map.md",
        ])
        for item in spec["files"]:
            with self.subTest(path=item["path"]), tempfile.TemporaryDirectory() as work:
                name = item["path"]
                current = ROOT / name
                original = current.read_text(encoding="utf-8").encode() if current.is_file() else b""
                if sha(original) != item["published_sha256"]:
                    # A future release may have different text. Use only a local historical blob.
                    obj = spec["baseline_commit"] + ":" + name
                    if not (ROOT / ".git").exists():
                        self.skipTest("source archive without historical blobs")
                    result = subprocess.run(["git", "show", obj], cwd=ROOT, capture_output=True,
                                            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
                    if result.returncode:
                        self.skipTest("historical source unavailable in this checkout")
                    original = result.stdout
                self.assertEqual(sha(original), item["published_sha256"])
                path = Path(work) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(original)
                subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=work,
                               input=item["unified_diff"].encode(), check=True)
                self.assertEqual(sha(path.read_text(encoding="utf-8").encode()), item["candidate_sha256"])


if __name__ == "__main__":
    unittest.main()
