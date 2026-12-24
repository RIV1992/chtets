"""Replay a historical trial independently of later edits to the live core."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

EVAL = Path(__file__).resolve().parents[1] / "evaluations/actor-reasons-v1"
SCORER = runpy.run_path(str(EVAL / "score.py"))
CHECK = runpy.run_path(str(EVAL / "check.py"))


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

    def test_frozen_records_and_scope_of_the_result(self):
        report = CHECK["check"]()
        self.assertEqual(report["changed_or_missing"], [])
        self.assertEqual(report["record"], "passed")
        self.assertEqual(report["decision"], "hold")
        self.assertEqual(report["installed_behavior"], "not_checked")
        self.assertEqual(report["historical_totals"], SCORER["totals"]())
        self.assertIn(CHECK["CANDIDATE"], (EVAL / "README.md").read_text(encoding="utf-8"))
        # Later editorial changes must be possible without rewriting the trial.
        current = CHECK["digest"](CHECK["CORE"]) == CHECK["CANDIDATE"]
        self.assertEqual(report["current_core_gain"], "failed" if current else "not_checked")

    def test_core_drift_preserves_history_but_withdraws_the_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            core = Path(tmp) / "SKILL.md"
            for data in (None, b"Another revision", b"\xff"):
                if data is not None:
                    core.write_bytes(data)
                result = subprocess.run([sys.executable, str(EVAL / "check.py"), "--core", str(core)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["current_core_gain"], "not_checked")
                self.assertEqual(report["historical_totals"], SCORER["totals"]())

    def test_record_edits_fail_even_when_the_totals_would_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            study = Path(tmp) / "evaluations" / EVAL.name
            for name in CHECK["RECORD"]:
                path = study / name
                path.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(EVAL / name, path)
            cases = study / "study.results.json"
            original = cases.read_text(encoding="utf-8").encode("utf-8")
            cases.write_bytes(original.replace(b"\n", b"\r\n"))
            self.assertEqual(CHECK["check"](study=study)["record"], "passed")

            def reject(name):
                report = CHECK["check"](study=study)
                self.assertEqual(report["record"], "failed")
                self.assertEqual(report["changed_or_missing"], [name])
                self.assertEqual(report["current_core_gain"], "not_checked")
                self.assertNotIn("historical_totals", report)

            for field in ("source", "criterion", "cap"):
                with self.subTest(field=field):
                    data = json.loads(original)
                    data["cases"]["E01"][field] += 1 if field == "cap" else " changed"
                    cases.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    self.assertEqual(runpy.run_path(str(study / "score.py"))["totals"](),
                                     SCORER["totals"]())
                    reject(cases.name)
            cases.write_bytes(original)
            controls = study / "controls.json"
            edited = json.loads(controls.read_bytes())
            edited["E01"]["edited"] += " changed"
            controls.write_text(json.dumps(edited), encoding="utf-8")
            self.assertEqual(runpy.run_path(str(study / "score.py"))["totals"](), SCORER["totals"]())
            reject(controls.name)
            shutil.copyfile(EVAL / controls.name, controls)
            for name in CHECK["RECORD"]:
                with self.subTest(name=name):
                    path = study / name
                    path.unlink()
                    reject(name)
                    shutil.copyfile(EVAL / name, path)
