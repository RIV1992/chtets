#!/usr/bin/env python3
"""Check a portable Chtets source tree using only Python's standard library."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL_REL = Path("skills/chtets")
SKILL_EXTENSIONS = {".md", ".yaml", ".yml", ".json", ".txt"}
MANIFEST = "scripts/manifest.json"
SOURCE_INVENTORY = "SOURCE-FILES.json"
REQUIRED_FILES = (
    MANIFEST,
    "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md",
    "skills/chtets/SKILL.md", "skills/chtets/agents/openai.yaml",
    "scripts/validate.py", "scripts/package.py", ".github/workflows/check.yml",
    ".gitignore",
)
SOURCE_TOP_LEVEL = (
    "AGENTS.md",
    "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", ".gitignore",
    "NOTICE", "CITATION.cff", "SECURITY.md", "CODE_OF_CONDUCT.md",
)
# Pin the published record, never the current writing instructions.
# Hash LF-normalized UTF-8 so source archives and CRLF checkouts agree.
FROZEN_RECORDS = {
    "evaluations/merge-check-2026-11/cases.json":
        "20026ca95c4da4229882bccbd332b632ebf3bbe26c1bca63de179daca2843245",
    "evaluations/merge-check-2026-11/candidate.json":
        "276703f3865f9007bbd8a7864162f9763295887d2b6b69c54f6813d7ba9c959b",
    "evaluations/reader-check-2026-12/cases.json":
        "615db1260d6c05847ff028346dea653d5ec5925d91e9684b0672fe521b606bd4",
    "evaluations/reader-check-2026-12/followup-protocol.json":
        "042b064dfa1fd67a7bd38e876590b48dc65c4aad685f970bc9441cbb99af09b5",
    "evaluations/reader-check-2026-12/followup.json":
        "b5ddcf73f32bd0eb701be2a42ce469f983cfe2c7d4d3a2ddca546ffb7ddba5dd",
    "evaluations/reader-check-2026-12/protocol.json":
        "dd40bbae6f02e65784c3c9fbdcb5f44e47e99f9fd7c6f118b913cfdcf5662ef5",
    "evaluations/reader-check-2026-12/reread.json":
        "3c6371da2184c89e6f99c51091f0ce8734f5c5476547fdbc436894c23f2c8995",
    "evaluations/question-check-2026-12/audit.json":
        "c16ff7c47f39b4c077230a4fdc68b3a4909e9e6c02da341f927a3ee0cecf9b60",
    "evaluations/question-check-2026-12/en.json":
        "fed7e9f2f3960c03b758b6f4dcbdc48ab11d742580307c47d311c262b07bed34",
    "evaluations/question-check-2026-12/fr.json":
        "40f3c8e3dfbe6179bdb17bf6bc001c7368210d3028427cfc842dcfcfdaa61153",
    "evaluations/question-check-2026-12/ordinary.json":
        "7889bd87bdfe1553ccbd9890a8e88b2f11a9bc730255f20e6e7e5288f0947303",
    "evaluations/question-check-2026-12/paired.json":
        "e1b524245a862e2e1c817e9218c19b93df791afe1897532cf0014a990f34712b",
    "evaluations/question-check-2026-12/protocol.json":
        "60c74eb31eeb96e614a57fc00eaef02b31b1ac5ade05745f8d19174cd6b67ca6",
    "evaluations/question-check-2026-12/ru.json":
        "6cf7e33d23e7f552158fc0206a2c94c2fe036c833bc847627d08806dc636dc09",
    "evaluations/voice-2026-12/brief.json":
        "8b39e500910f3357cc51e2a5d0fe7750c5d5137c7beb35a82627cce62b0fd27b",
    "evaluations/voice-2026-12/en.json":
        "80ade516fdc347e72f19ebb4e7b26cb58e2f0fbea1bab9147c7895f6a6728bf2",
    "evaluations/voice-2026-12/fr.json":
        "b70c53746d269334b7e2cd49f6e6eb1b7c9e89dfb8f668f6f4ac88617554fd52",
    "evaluations/voice-2026-12/protocol.json":
        "5c9f9dc086c48422acf7b4db5b5c9c21ce7b4452372aad05c0553e5493609ae0",
    "evaluations/voice-2026-12/repair.json":
        "4f4542bd26728641c579573c8407870380f81183c39f755c7e22caf913c43a54",
    "evaluations/voice-2026-12/ru.json":
        "4eae93f2f0224945c8979785b75ef1d3304719c5e2b47610e4130cb3a72819d9",
    "evaluations/voice-2026-12/spoken.json":
        "e3803b4caa9b6a791e6836b0c8b0677a4827a42ed571732b2ba82c14644493d6",
}
PUBLIC_EXTENSIONS = {".md", ".py", ".yaml", ".yml", ".json", ".txt", ".cff"}
SOURCE_DIRECTORIES = {
    directory: PUBLIC_EXTENSIONS
    for directory in ("skills", "docs", "examples", "scripts", ".github/workflows")
}
# Research and evaluations belong to the source distribution, not the installed
# skill. Keep this allowlist separate from scratch downloads and raw datasets.
SOURCE_DIRECTORIES.update({
    "research": {".md", ".json", ".jsonl"},
    "evaluations": {".md", ".json", ".jsonl", ".py"},
    "tests": {".py"},
})
GENERATED_PROMPTS = ("docs/portable-prompt.md", "docs/portable-prompt-extended.md")
LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^)\n]+)\s*\)")
DEFINITION_RE = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*(<[^>\n]+>|\S+)", re.MULTILINE)
PRIVATE_PATTERNS = (
    (r"sandbox:/", "local sandbox link"),
    (r"/(?:workspace|Users)/", "private absolute path"),
    (r"/root/\.codex/", "private installation path"),
    (r"libfile_[0-9a-f]+", "private file identifier"),
    (r"skill-[0-9a-f]{24,}", "private skill identifier"),
    (r"<OWNER>|YOUR_GITHUB_USERNAME", "unresolved repository owner"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
    (r"\b(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}", "access token"),
)


def is_public(path: Path) -> bool:
    """Apply the same directory and file type policy to the index and the disk."""
    if path.as_posix() in SOURCE_TOP_LEVEL:
        return True
    for directory, extensions in SOURCE_DIRECTORIES.items():
        if path.is_relative_to(directory):
            return path.suffix in extensions and not any(
                part.startswith(".") or part == "__pycache__"
                for part in path.relative_to(directory).parts
            )
    return False


def source_files(root: Path) -> list[Path]:
    files = [root / name for name in SOURCE_TOP_LEVEL if (root / name).is_file()]
    for directory in SOURCE_DIRECTORIES:
        files.extend(p for p in (root / directory).rglob("*")
                     if p.is_file() and is_public(p.relative_to(root)))
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())


def read_inventory(path: Path) -> set[str]:
    """Inventory strings are compared with observed paths, never opened directly."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or unsafe inventory: {path.name}")
    names = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(names, list) or not names
            or not all(isinstance(n, str) and n and "\\" not in n and ":" not in n
                       and not {"", ".", ".."}.intersection(n.split("/")) for n in names)
            or len(names) != len(set(names))):
        raise ValueError(f"{path.name} must list unique relative file names")
    return set(names)


def public_inventory(root: Path) -> set[str]:
    if not (root / ".git").exists():
        # The source ZIP carries its own inventory for repeat builds without Git.
        return read_inventory(root / SOURCE_INVENTORY)
    result = subprocess.run(["git", "ls-files", "--cached", "-z"], cwd=root,
                            capture_output=True, check=True)
    names = result.stdout.decode("utf-8").split("\0")
    return {name for name in names if name and is_public(Path(name))}


def check_inventories(root: Path, files: list[Path], require_prompt: bool) -> list[str]:
    errors = []
    skill = root / SKILL_REL
    actual = {"LICENSE"} | {p.relative_to(skill).as_posix() for p in files if p.is_relative_to(skill)}
    try:
        expected = read_inventory(root / MANIFEST)
        errors.extend(f"unexpected installed file: {name}" for name in actual - expected)
        errors.extend(f"missing installed file: {name}" for name in expected - actual)
    except (OSError, ValueError) as exc:
        errors.append(f"{MANIFEST}: {exc}")

    try:
        public = public_inventory(root)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        errors.append(f"cannot check public sources: {exc}. Use a Git checkout or the source ZIP.")
        return errors
    found = {p.relative_to(root).as_posix() for p in files}
    missing = public - found
    if not require_prompt:
        missing.difference_update((*GENERATED_PROMPTS, "docs/context-size.json"))
    errors.extend(f"missing public file: {name}" for name in missing)
    errors.extend(f"unlisted public file: {name}" for name in found - public)
    return errors


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Read the simple scalar YAML fields used by the skill; no YAML dependency."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise ValueError("SKILL.md has unclosed YAML frontmatter") from exc
    fields: dict[str, str] = {}
    index = 1
    while index < end:
        line = lines[index]
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if match:
            key, value = match.groups()
            if key in fields:
                raise ValueError(f"duplicate frontmatter field: {key}")
            if value in {">", "|", ">-", "|-", ">+", "|+"}:
                parts = []
                index += 1
                while index < end and (not lines[index].strip() or lines[index].startswith((" ", "\t"))):
                    parts.append(lines[index].strip())
                    index += 1
                value = " ".join(parts)
                index -= 1
            elif len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            fields[key] = value.strip()
        index += 1
    return fields, "\n".join(lines[end + 1:]).lstrip("\n") + "\n"


def without_fenced_code(text: str) -> str:
    lines = []
    fence_char = ""
    fence_length = 0
    for line in text.splitlines():
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if not fence_char:
                fence_char, fence_length = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_length:
                fence_char = ""
            lines.append("")
        else:
            lines.append("" if fence_char else line)
    return "\n".join(lines)


def link_target(raw: str) -> str:
    value = raw.strip()
    if value.startswith("<"):
        return value[1:value.find(">")]
    return re.split(r"\s+[\"']", value, maxsplit=1)[0].strip()


def local_target(source: Path, raw: str) -> Path | None:
    target = link_target(raw)
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    return (source.parent / unquote(parsed.path)).resolve()


def validate_release_metadata(root: Path, release_tag: str | None = None) -> list[str]:
    """Check the current release without importing or executing the build script."""
    paths = [root / name for name in ("scripts/package.py", "README.md", "CHANGELOG.md")]
    if not all(path.is_file() for path in paths):
        return []  # Required-file validation reports the missing prerequisite.
    try:
        tree = ast.parse(paths[0].read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeError):
        return ["release metadata: cannot read the package version"]
    versions = [node.value.value for node in tree.body
                if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "DEFAULT_VERSION"
                        for target in node.targets)
                and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)]
    if len(versions) != 1 or not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", versions[0]):
        return ["release metadata: package.py must declare one literal DEFAULT_VERSION"]
    version = versions[0]
    errors = []
    try:
        readme = paths[1].read_text(encoding="utf-8")
        changelog = paths[2].read_text(encoding="utf-8")
    except UnicodeError:
        return ["release metadata: README and CHANGELOG must be UTF-8 text"]
    releases = "https://github.com/RIV1992/chtets/releases"
    current = re.findall(r"\*\*Current version: \[([^\]]+)\]\(([^)\n]+)\)\*\*", readme)
    if current != [(version, f"{releases}/tag/v{version}")]:
        errors.append(f"release metadata: README current version and tag link must match {version}")
    downloads = re.findall(re.escape(releases) + r"/download/[^)\s]+", readme)
    install = f"{releases}/download/v{version}/chtets-v{version}.zip"
    allowed = {install, f"{releases}/download/v{version}/chtets-source-v{version}.zip"}
    if install not in downloads or any(url not in allowed for url in downloads):
        errors.append(f"release metadata: README archive links must match {version}")
    heading = re.search(r"^##\s+(\S+)", changelog, re.MULTILINE)
    if not heading or heading.group(1) != version:
        errors.append(f"release metadata: first CHANGELOG entry must be {version}")
    if release_tag is not None and release_tag != f"v{version}":
        errors.append(f"release metadata: release tag must be v{version}, got {release_tag}")
    return errors


def validate(root: Path, require_prompt: bool = False, release_tag: str | None = None,
             *, collect: list[Path] | None = None) -> list[str]:
    """Collect only the paths that passed all checks for use by the builder."""
    root = root.resolve()
    errors: list[str] = []
    for name in REQUIRED_FILES:
        if not (root / name).is_file():
            errors.append(f"missing required file: {name}")
    errors.extend(validate_release_metadata(root, release_tag))
    for directory in ("docs", "examples", "skills/chtets/references"):
        if not any((root / directory).glob("*.md")):
            errors.append(f"{directory}/ must contain at least one Markdown file")
    for name in (*GENERATED_PROMPTS, "docs/context-size.json"):
        if (root / name).is_symlink() or (root / "docs").is_symlink():
            errors.append(f"unsafe generated path: {name}")
        elif require_prompt and not (root / name).is_file():
            errors.append(f"missing generated {name}")

    skill = root / SKILL_REL
    entrypoint = skill / "SKILL.md"
    if entrypoint.is_file():
        try:
            fields, body = parse_frontmatter(entrypoint.read_text(encoding="utf-8"))
            if fields.get("name") != "chtets":
                errors.append("SKILL.md frontmatter name must be chtets")
            if not fields.get("description", "").strip():
                errors.append("SKILL.md needs a nonempty description")
            if not re.search(r"[A-Za-z]{3,}", fields.get("description", "")):
                errors.append("SKILL.md needs an English description")
            if not body.strip():
                errors.append("SKILL.md has no instructions")
        except (ValueError, UnicodeError) as exc:
            errors.append(str(exc))

    files = source_files(root)
    included = {p.relative_to(root).as_posix() for p in files}
    for name in FROZEN_RECORDS:
        if ((root / name).parent.is_dir() or "docs/evaluation.md" in included) and name not in included:
            errors.append(f"missing published record: {name}")
    for path in files:
        relative = path.relative_to(root).as_posix()
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            errors.append(f"source files must not be symlinks or escape the repository: {relative}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeError:
            errors.append(f"public source must be UTF-8 text: {relative}")
            continue
        if relative in FROZEN_RECORDS:
            if hashlib.sha256(text.encode("utf-8")).hexdigest() != FROZEN_RECORDS[relative]:
                errors.append(f"{relative}: published record changed, store new trials separately")
        if path.suffix in {".md", ".yaml", ".yml", ".json", ".jsonl", ".txt", ".cff"} or path.name == "LICENSE":
            for pattern, description in PRIVATE_PATTERNS:
                if re.search(pattern, text, flags=re.IGNORECASE):
                    errors.append(f"{relative}: {description}")
        if path.suffix == ".md":
            visible = without_fenced_code(text)
            targets = [match.group(1) for match in LINK_RE.finditer(visible)]
            targets.extend(match.group(1) for match in DEFINITION_RE.finditer(visible))
            if path.is_relative_to(skill):
                targets.extend(re.findall(r"`((?:\.?\.?/)*references/[^`\n]+\.md)`", visible))
            for raw in targets:
                target = local_target(path, raw)
                if target is None:
                    continue
                if require_prompt and relative in GENERATED_PROMPTS:
                    errors.append(f"{relative}: standalone prompt depends on a local file: {link_target(raw)}")
                elif not target.is_relative_to(root):
                    errors.append(f"{relative}: link escapes repository: {link_target(raw)}")
                elif path.is_relative_to(skill) and not target.is_relative_to(skill):
                    errors.append(f"{relative}: skill link is not self-contained: {link_target(raw)}")
                elif not target.exists():
                    # The generated prompt is intentionally optional before the first build.
                    if target not in {root / name for name in (*GENERATED_PROMPTS, "docs/context-size.json")} or require_prompt:
                        errors.append(f"{relative}: broken local link: {link_target(raw)}")
            if require_prompt and relative in GENERATED_PROMPTS:
                for raw in re.findall(r"`((?:\.?\.?/)*references/[^`\n]+\.md)`", visible):
                    errors.append(f"{relative}: standalone prompt names an unavailable file: {raw}")
        if path.suffix in {".json", ".jsonl"}:
            try:
                if path.suffix == ".json":
                    json.loads(text)
                else:
                    for number, line in enumerate(text.splitlines(), 1):
                        if line.strip():
                            try:
                                json.loads(line)
                            except json.JSONDecodeError as exc:
                                raise ValueError(f"line {number}: {exc}") from exc
            except (json.JSONDecodeError, ValueError) as exc:
                errors.append(f"{relative}: invalid JSON: {exc}")
        if path.suffix == ".py":
            try:
                tree = ast.parse(text, filename=relative)
            except SyntaxError as exc:
                errors.append(f"{relative}: {exc}")
                continue
            for node in ast.walk(tree):
                modules = []
                if isinstance(node, ast.Import):
                    modules = [alias.name.split(".")[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    modules = [node.module.split(".")[0]]
                for module in modules:
                    if module not in sys.stdlib_module_names and module not in {"package", "validate"}:
                        errors.append(f"{relative}: non-stdlib import: {module}")
    errors.extend(check_inventories(root, files, require_prompt))
    if skill.exists():
        if (root / "skills").is_symlink() or skill.is_symlink():
            errors.append("skill root must not be a symlink")
        listed = set(files)
        for path in skill.rglob("*"):
            if path.is_symlink():
                errors.append(f"skill must not contain symlinks: {path.relative_to(root)}")
            elif path.is_file() and (path not in listed or path.suffix not in SKILL_EXTENSIONS):
                errors.append(f"unexpected runtime or binary file in static skill: {path.relative_to(root)}")
    if collect is not None and not errors:
        collect.extend(files)
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    parser.add_argument("--require-prompt", action="store_true", help="also require both standalone prompts and their size report")
    parser.add_argument("--release-tag", help="also require this tag to match the source package version")
    args = parser.parse_args()
    files: list[Path] = []
    errors = validate(args.root, require_prompt=args.require_prompt, release_tag=args.release_tag, collect=files)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    references = list((args.root / SKILL_REL / "references").rglob("*.md"))
    print(f"Validated {len(files)} public source files and {len(references)} skill references.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
