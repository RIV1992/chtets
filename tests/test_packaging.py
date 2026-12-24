"""Regression checks for portable prompts and public archive boundaries."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "scripts"))

from package import DEFAULT_VERSION, RUNTIME_REFERENCES, portable_prompt, verify_zip, write_zip  # noqa: E402
from validate import GENERATED_PROMPTS, LINK_RE, SOURCE_INVENTORY, local_target, source_files, validate  # noqa: E402


class PackagingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.skill = self.root / "skills/chtets"
        self.write("README.md", "# Fixture\n\n"
                   f"**Current version: [{DEFAULT_VERSION}](https://github.com/RIV1992/chtets/releases/tag/v{DEFAULT_VERSION})**\n"
                   f"[Archive](https://github.com/RIV1992/chtets/releases/download/v{DEFAULT_VERSION}/chtets-v{DEFAULT_VERSION}.zip)\n"
                   "[Compact](docs/portable-prompt.md)\n"
                   "[Extended](docs/portable-prompt-extended.md)\n[Sizes](docs/context-size.json)\n")
        for name in ("LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", ".gitignore"):
            self.write(name, "Fixture public text\n")
        self.write("CHANGELOG.md", f"# Changelog\n\n## {DEFAULT_VERSION} — 2026-09-20\n\nFixture release.\n")
        self.write(".github/workflows/check.yml", "name: Fixture\n")
        self.write("skills/chtets/agents/openai.yaml", "interface:\n  display_name: Chtets\n")
        self.write("docs/reference.md", "# Documentation\n")
        self.write("examples/example.md", "# Example\n")
        for name in ("package.py", "validate.py", "manifest.json"):
            destination = self.root / "scripts" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / "scripts" / name, destination)
        for name in RUNTIME_REFERENCES:
            self.write(f"skills/chtets/references/{name}", f"# {name}\n\nRuntime guidance {name}.\n")
        self.write("skills/chtets/references/foundations.md", "# Foundations\n\nOFFLINE_RESEARCH_SENTINEL\n")
        self.write("skills/chtets/SKILL.md", "---\nname: chtets\ndescription: Write accurate prose.\n---\n"
                   "# Chtets\n\nPreserve facts and commitments.\n\n## Read selectively\n\n"
                   "[Composition](references/composition.md)\n[Research](references/foundations.md)\n\n"
                   "## Deliver\n\nDo not claim verification you did not perform.\n")

        self.record_source_paths()

    def record_source_paths(self) -> None:
        # Simulate the inventory shipped in an unpacked source ZIP without Git.
        paths = {p.relative_to(self.root).as_posix() for p in source_files(self.root)}
        paths.update((*GENERATED_PROMPTS, "docs/context-size.json"))
        self.write(SOURCE_INVENTORY, json.dumps(sorted(paths)))

    def write(self, relative: str, content: str) -> None:
        destination = self.root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")

    def build(self) -> None:
        result = subprocess.run(
            [sys.executable, str(self.root / "scripts/package.py"), "--root", str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_rejected(self, reason: str) -> None:
        report = self.root / "docs/context-size.json"
        before = report.read_bytes() if report.exists() else None
        result = subprocess.run([sys.executable, str(self.root / "scripts/package.py")],
                                text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)
        self.assertFalse((self.root / "dist").exists())
        self.assertEqual(before, report.read_bytes() if report.exists() else None)

    def test_description_limit_counts_characters(self) -> None:
        path = self.skill / "SKILL.md"
        source = path.read_text(encoding="utf-8")
        for size in (1024, 1025):
            description = "Edit " + "é" * (size - 5)
            path.write_text(source.replace("Write accurate prose.", description), encoding="utf-8")
            errors = validate(self.root)
            self.assertEqual(errors, [] if size == 1024 else ["SKILL.md description exceeds 1024 characters"])

    def test_reopen_written_archive_before_recording_a_checksum(self) -> None:
        path = self.root / "install.zip"
        entries = {"chtets/SKILL.md": b"Reviewed"}
        write_zip(path, entries)
        verify_zip(path, entries)
        for actual in ({"chtets/SKILL.md": b"Changed"}, {**entries, "scratch.md": b"Draft"}):
            write_zip(path, actual)
            with self.assertRaises(ValueError):
                verify_zip(path, entries)
        with zipfile.ZipFile(path, "w") as archive:
            member = zipfile.ZipInfo("chtets/SKILL.md")
            member.external_attr = 0o100755 << 16
            archive.writestr(member, b"Reviewed")
        with self.assertRaisesRegex(ValueError, "permissions"):
            verify_zip(path, entries)

    def test_even_a_listed_public_draft_cannot_join_the_skill(self) -> None:
        self.write("skills/chtets/references/local-draft.md", "Scratch")
        self.record_source_paths()
        self.assert_rejected("unexpected installed file: references/local-draft.md")

    def test_hidden_and_missing_files(self) -> None:
        self.write("skills/chtets/.draft.md", "Scratch")
        self.assert_rejected(".draft.md")
        (self.skill / ".draft.md").unlink()
        (self.skill / "references/foundations.md").unlink()
        self.assert_rejected("missing installed file: references/foundations.md")

    def test_duplicate_and_invalid_manifest_entries(self) -> None:
        for bad in (["LICENSE", "LICENSE"], ["../private.md"], {}, [False], [""]):
            with self.subTest(bad=bad):
                self.write("scripts/manifest.json", json.dumps(bad))
                self.assert_rejected("manifest.json")

    def test_generated_prompt_cannot_write_through_a_dangling_link(self) -> None:
        outside = self.root / "scratch.md"
        try:
            (self.root / GENERATED_PROMPTS[0]).symlink_to(outside)
        except OSError as exc:
            self.skipTest(f"cannot create symbolic links here: {exc}")
        self.assert_rejected("unsafe generated path")
        self.assertFalse(outside.exists())

    def test_offline_build_rejects_unlisted_notes_or_missing_inventory(self) -> None:
        self.write("docs/local-notes.txt", "Scratch")
        self.assert_rejected("unlisted public file: docs/local-notes.txt")
        (self.root / SOURCE_INVENTORY).unlink()
        self.assert_rejected("cannot check public sources")

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_git_index_and_offline_archive_have_the_same_boundaries(self) -> None:
        # A caller such as a Git hook may have exported its own repository paths.
        context = patch.dict(os.environ, {k: v for k, v in os.environ.items()
                                         if not k.startswith("GIT_")}, clear=True)
        context.start()
        self.addCleanup(context.stop)
        (self.root / SOURCE_INVENTORY).unlink()
        for path in (*GENERATED_PROMPTS, "docs/context-size.json"):
            self.write(path, "{}")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        self.write("docs/local-notes.txt", "Scratch")
        self.record_source_paths()  # A local inventory cannot override the Git index.
        self.assert_rejected("unlisted public file: docs/local-notes.txt")
        (self.root / "docs/local-notes.txt").unlink()
        self.build()
        with zipfile.ZipFile(self.root / f"dist/chtets-source-v{DEFAULT_VERSION}.zip") as archive:
            archive.extractall(self.root / "unpacked")
        unpacked = self.root / "unpacked/chtets-source"
        self.assertFalse((unpacked / ".git").exists())
        subprocess.run([sys.executable, str(unpacked / "scripts/package.py")],
                       capture_output=True, check=True)
        for artifact in (self.root / "dist").iterdir():
            self.assertEqual(artifact.read_bytes(), (unpacked / "dist" / artifact.name).read_bytes())

    def test_compact_keeps_core_without_local_reference_dependencies(self) -> None:
        prompt = portable_prompt(self.root)
        self.assertIn("Preserve facts and commitments.", prompt)
        self.assertIn("Do not claim verification you did not perform.", prompt)
        self.assertNotIn("references/", prompt)
        self.assertNotIn("OFFLINE_RESEARCH_SENTINEL", prompt)
        self.assertFalse(any(local_target(self.root / "docs/portable-prompt.md", match.group(1))
                             for match in LINK_RE.finditer(prompt)))

    def test_inconsistent_release_metadata_is_rejected(self) -> None:
        cases = (
            ("README.md", f"[{DEFAULT_VERSION}]", "[9.9.9]"),
            ("README.md", f"/tag/v{DEFAULT_VERSION}", "/tag/v9.9.9"),
            ("README.md", f"chtets-v{DEFAULT_VERSION}.zip", "chtets-v9.9.9.zip"),
            ("CHANGELOG.md", f"## {DEFAULT_VERSION}", "## 9.9.9"),
        )
        self.assertEqual(validate(self.root), [])
        for name, old, new in cases:
            path = self.root / name
            original = path.read_text(encoding="utf-8")
            with self.subTest(file=name, change=old):
                path.write_text(original.replace(old, new), encoding="utf-8")
                self.assertTrue(any("release metadata" in error for error in validate(self.root)))
            path.write_text(original, encoding="utf-8")

    def test_release_tag_matches_source(self) -> None:
        self.assertEqual(validate(self.root, release_tag=f"v{DEFAULT_VERSION}"), [])
        self.assertTrue(any("release tag" in error for error in validate(self.root, release_tag="v9.9.9")))

    def test_archive_version_override_cannot_mislabel_source(self) -> None:
        result = subprocess.run(
            [sys.executable, str(self.root / "scripts/package.py"), "--root", str(self.root), "--version", "9.9.9"],
            capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("release tag must be", result.stderr)
        self.assertFalse((self.root / "dist").exists())

    def test_legacy_routing_preserves_task_modes(self) -> None:
        self.write("skills/chtets/SKILL.md", "---\nname: chtets\ndescription: Write accurate prose.\n---\n"
                   "# Chtets\n\n## Match the work to the request\n\n"
                   "**Proofread:** preserve the speaker's words and sequence.\n\n"
                   "Load only the references needed:\n\n| Situation | Reference |\n| --- | --- |\n"
                   "| Flow | [Composition](references/composition.md) |\n\n"
                   "Apply the final checks regardless.\n\n## Deliver\n\nPreserve conditions.\n")
        prompt = portable_prompt(self.root)
        self.assertIn("preserve the speaker's words and sequence", prompt)
        self.assertIn("Apply the final checks regardless.", prompt)
        self.assertIn("Preserve conditions.", prompt)
        self.assertNotIn("references/", prompt)

    def test_extended_resolves_runtime_links_and_excludes_offline_research(self) -> None:
        self.write("skills/chtets/references/review.md", "# Review\n\n"
                   "Use [composition](composition.md) for a broken connection.\n"
                   "Follow [dependencies](meaning-map.md) for distant changes.\n"
                   "```text\n# Preserve this example heading\n```\n")
        prompt = portable_prompt(self.root, extended=True)
        for name in RUNTIME_REFERENCES:
            self.assertIn(f"## Reference: references/{name}", prompt)
        self.assertIn('composition (see "Reference: references/composition.md")', prompt)
        self.assertIn('dependencies (see "Reference: references/meaning-map.md")', prompt)
        self.assertNotIn("OFFLINE_RESEARCH_SENTINEL", prompt)
        self.assertIn("```text\n# Preserve this example heading\n```", prompt)
        self.assertFalse(any(local_target(self.root / "docs/portable-prompt-extended.md", match.group(1))
                             for match in LINK_RE.finditer(prompt)))

    def test_unhandled_core_dependency_fails_instead_of_losing_instructions(self) -> None:
        path = self.skill / "SKILL.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nRead [extra](references/review.md).\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unavailable local reference"):
            portable_prompt(self.root)

    def test_archives_separate_research_and_are_reproducible(self) -> None:
        self.write("research/corpus.jsonl", '{"id":"source-1"}\n')
        self.write("research/methodology.md", "# Original research notes\n")
        self.write("evaluations/cases.jsonl", '{"id":"case-1"}\n')
        self.record_source_paths()
        self.write("research/downloaded.pdf", "Excluded downloaded paper")
        self.write("research/scratch.csv", "Excluded scratch table")
        self.write("scratch/private.json", '{"private":true}\n')
        self.build()
        install = self.root / f"dist/chtets-v{DEFAULT_VERSION}.zip"
        source = self.root / f"dist/chtets-source-v{DEFAULT_VERSION}.zip"
        with zipfile.ZipFile(install) as archive:
            names = set(archive.namelist())
            manifest = json.loads((self.root / "scripts/manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(sorted(archive.namelist()), sorted("chtets/" + name for name in manifest))
            self.assertIn("chtets/SKILL.md", names)
            self.assertIn("chtets/LICENSE", names)
            self.assertIn("chtets/references/meaning-map.md", names)
            self.assertFalse(any("research/" in name or "evaluations/" in name or "docs/" in name for name in names))
        with zipfile.ZipFile(source) as archive:
            names = set(archive.namelist())
            self.assertIn("chtets-source/research/corpus.jsonl", names)
            self.assertIn("chtets-source/evaluations/cases.jsonl", names)
            self.assertIn("chtets-source/docs/portable-prompt-extended.md", names)
            self.assertFalse(any(name.endswith((".pdf", ".csv")) or "/scratch/" in name for name in names))
        before = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (install, source)}
        # Checkout line endings must not affect release bytes either.
        for path in self.skill.rglob("*.md"):
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.build()
        after = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (install, source)}
        self.assertEqual(before, after)
        self.assertEqual(validate(self.root, require_prompt=True), [])

    def test_skill_link_outside_installation_still_fails(self) -> None:
        self.write("skills/chtets/references/review.md", "# Review\n\n[Local docs](../../../docs/reference.md)\n")
        errors = validate(self.root)
        self.assertTrue(any("skill link is not self-contained" in error for error in errors), errors)

    def test_generated_prompt_local_dependency_is_rejected(self) -> None:
        self.build()
        prompt = self.root / "docs/portable-prompt.md"
        prompt.write_text(prompt.read_text(encoding="utf-8") + "\n[Read more](reference.md)\n", encoding="utf-8")
        self.assertTrue(any("standalone prompt depends on a local file" in error
                            for error in validate(self.root, require_prompt=True)))


if __name__ == "__main__":
    unittest.main()
