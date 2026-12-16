# Chtets — Clear writing, faithful meaning

Chtets is a portable writing and editing skill for AI agents. It guides the agent to preserve the author's meaning and voice, make the reasoning clear, and trace important claims to their sources. When a fact or requirement changes, it helps identify which passages, tables, and conclusions need another look.

Use it for everyday correspondence, articles, technical reports, translation, and creative prose. The instructions are written in English and include guidance for English, French, and Russian.

Draft source · **Current version: [1.2.3-rc.3](https://github.com/RIV1992/chtets/releases/tag/v1.2.3-rc.3)** · [Install](docs/installation.md) · [Use in a chat](docs/portable-prompt.md) · [Examples](examples/tasks.md)

## Start with your text

With Node.js and npm available, install through the [Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add RIV1992/chtets --skill chtets
```

Choose your agent and installation scope, then provide the task and source material:

```text
Use Chtets to edit the draft below for its intended reader.
Preserve the facts, conditions, uncertainty, and author position.
Make the reasoning easy to follow. Return the finished text first.

[Draft and supporting material]
```

You can also [copy the skill folder](docs/installation.md#option-2-copy-the-skill-folder). For a published version, use the [latest release](https://github.com/RIV1992/chtets/releases/latest). After publication, the [1.2.3-rc.3 archive](https://github.com/RIV1992/chtets/releases/download/v1.2.3-rc.3/chtets-v1.2.3-rc.3.zip) includes all references. Keep the folder intact.

**Chtets is Markdown guidance. Using it requires no Python, server, or executable code from this repository.** Its host agent supplies the model and any tools needed for your task.

## What changes in the writing process

| Task | What Chtets asks the agent to do |
| --- | --- |
| Draft from notes | Find the point, organize the material, and supply the context a reader needs |
| Edit or shorten | Improve flow and economy while preserving facts, conditions, and commitments |
| Write from sources | Match material claims to supporting passages, editions, units, and limits |
| Revise a complex report | Follow changed premises through dependent sections, tables, and summaries |
| Adapt an author's voice | Use supplied samples and scoped preferences without inventing experience |
| Translate | Preserve intent, register, uncertainty, and the strength of a request or promise |
| Proofread a record | Respect the permitted corrections and preserve verbatim wording when required |
| Write creatively | Support viewpoint, rhythm, and deliberate ambiguity |

The final review separates **meaning and evidence** from **reader and language**. A fluent sentence can still change a promise; a list of correct facts can still leave a gap in the argument.

## From a sentence to a whole report

These examples use synthetic facts.

| Source material | Faithful result |
| --- | --- |
| Approval is expected by Thursday; launch depends on it | “We expect approval by Thursday and plan to launch once it comes through.” |
| A correction changes a pilot from 18 reports among 24 participants to 18 among 36 | Update 75% to 50%, “a majority” to “half,” and any dependent headline, table, or conclusion. Keep the self-report and pilot limitations. |

For interdependent work, the optional [meaning map](docs/meaning-map.md) records claims, grounds, conditions, and affected passages. In a report built from standards, it keeps the exact requirement and its applicability separate from evidence that the project satisfies it. An edition change or exception can alter the conclusion; a planned test does not establish compliance.

The map is a working interpretation that must be checked against the material. For a completeness audit, also look for source requirements absent from the draft and record unread or unavailable material. Reuse one working table for evidence and dependencies. Routine messages use the core directly. See the [worked example](examples/meaning-map.md) and [editing practice pairs](examples/practice-pairs.md).

## Use it across agents and chats

The package follows the `SKILL.md` folder structure. The [installation guide](docs/installation.md) covers documented paths for Codex, Claude Code, Gemini CLI, OpenCode, and GitHub Copilot. Those routes have not all been tested end to end; discovery and tool access depend on the host.

For a chat without native skill support, attach the self-contained [compact prompt](docs/portable-prompt.md). The [extended prompt](docs/portable-prompt-extended.md) includes all six operational guides. These are manual prompts; attaching one does not install a persistent skill.

The core contains **799 whitespace words**, and the compact prompt **846**. Optional references are read for specific difficulties. The extended prompt contains **3,666 words**, all supplied when pasted. These are file word counts, not model tokens or measured per-task context. [Size report](docs/context-size.json).

To personalize it, provide a style guide or writing samples. Keep completed profiles private and apply preferences within their scope. [Author-profile example](examples/author-profile.example.md) · [Customization](docs/customization.md).

## Evidence and limits

The [intent comparison](evaluations/intent-links/README.md) tests edits where the action stays the same and only the reason changes. The 1.2.3-rc.3 draft adds a reader check. It still sometimes attributes a client's goal to the writer.

The [compact trial](evaluations/compact-rc/README.md) compares 1.2.3-rc.2 with the previous candidate. Both passed 11 of 12 new edits. One reader in each group missed a different connection. The museum results varied across runs.

The [1.2.3-rc.1 trial](evaluations/shortening-v1/README.md) checks whether short instructions identify every item the recipient must hand over. A known museum case improved on direct review. One reader still added an approval step. Both versions performed equally on six new tasks in the final comparison.

The [evaluation record](docs/evaluation.md) preserves tasks, outputs, judgments, and limitations. The v1.2.0 check compared eight synthetic requests with v1.1.1: the model reviewer reported no critical failures in either version, seven ties, and one slight preference for the new version. This does not establish a general improvement or performance on full-length reports with real standards.

Version 1.2.1 adds three separate functional checks of routine restraint, dependent edits, and requirement coverage. Their saved outputs support those individual observations; there is no baseline comparison or measured context saving.

Chtets guides the agent's work. Accuracy still depends on source access, interpretation, and review. It cannot supply missing evidence or guarantee an author's voice. The [research guide](docs/research.md) explains which findings inform the instructions; research and evaluation archives remain outside the installed skill.

## Repository guide

Start with the [maintainer guide](AGENTS.md). Use the [instruction map](docs/development.md#instruction-ownership) to find a rule, a related check and the limits of the evidence.

| Location | Purpose |
| --- | --- |
| [skills/chtets](skills/chtets/) | Installable core, operational references, and agent metadata |
| [docs](docs/) and [examples](examples/) | Installation, manual prompts, explanations, and sample requests |
| [research](research/README.md) and [evaluations](evaluations/README.md) | Research provenance and preserved evaluation evidence |
| [scripts](scripts/) and [tests](tests/) | Python tools for maintainers: validation, packaging, and regression checks |

To contribute, bring a concrete writing failure and the smallest useful correction. [Contribution guide](CONTRIBUTING.md) · [Development and releases](docs/development.md) · [Changelog](CHANGELOG.md).

[MIT license](LICENSE). Copyright © 2026 RIV1992. External sources retain their own terms.
