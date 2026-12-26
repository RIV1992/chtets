<picture>
  <source media="(max-width: 680px)" srcset="https://raw.githubusercontent.com/RIV1992/chtets/main/docs/chtets/en/cover-mobile.jpg">
  <img src="https://raw.githubusercontent.com/RIV1992/chtets/main/docs/chtets/en/cover.jpg" width="1800" alt="A red pencil on a manuscript in the shade of an olive branch.">
</picture>

I wrote **Chtets** to help me edit and translate. Here’s the sort of thing I want it to catch.

[Install](docs/installation.md) · [Use in a chat](docs/portable-prompt.md) · [Examples](examples/tasks.md) · [Source version 1.2.2](CHANGELOG.md)

Suppose I’ve written “Most participants said they found it easier to get started.” In the table, 18 out of 24 said so. Then someone checks the head count. There were **36 participants**. The same 18 said it was easier.

<details>
<summary>Can the headline still say “most”?</summary>

A search for “24” won’t find “most” in the headline. I’d change 75% to 50% in the table and “most” to “half” in the headline.

> Half of the pilot participants said they found it easier to get started.

I’d keep “said.” We know what people told us. We don’t know what made the difference.

</details>

## Try it on an email

For a single chat, attach the [short prompt](docs/portable-prompt.md). Paste a draft and say who will read it. An earlier email can help Chtets match your voice.

```text
Use Chtets to shorten this email for the people taking part in the pilot.
Keep the dates and the conditions attached to them. Give me the email first.

[Paste the draft and any source material here.]
```

Read the edit as the person receiving it. Which date would you put in your calendar?

[More requests](examples/tasks.md) · [Editing exercises](examples/practice-pairs.md)

## Install Chtets

With Node.js, npm and Git available, run the [Skills CLI](https://github.com/vercel-labs/skills) from your project folder.

```bash
npx skills add RIV1992/chtets --skill chtets
```

Choose your assistant and where to install the skill. You can also [copy the folder yourself](docs/installation.md#option-2-copy-the-skill-folder). Keep its references alongside `SKILL.md`.

For a packaged copy, open the [latest published release](https://github.com/RIV1992/chtets/releases/latest) and check the version before downloading. To use the 1.2.2 source directly, copy [skills/chtets](skills/chtets/) from this repository.

Chtets consists of Markdown files. Your assistant supplies the model and any tools it needs. You can use the skill without Python or a server.

## What to look for in a draft

The instructions are in English and cover writing in English, French and Russian.

| What you’re doing | A question to ask as you read |
| --- | --- |
| Drafting from notes | Will the reader know why I’m writing? |
| Cutting a paragraph | Did a condition disappear along with the extra words? |
| Writing from sources | Does the passage you cited support this figure, in these units, for this period? |
| Correcting a report | Which tables, headlines and conclusions relied on the old number? |
| Working from a writing sample | Would the author say this? Did the draft invent a memory? |
| Translating a request | Did “could you” turn into an order? |
| Proofreading a record | Which words have to stay exactly as they were spoken? |
| Writing fiction | Is the ambiguity deliberate? Whose point of view are we in? |

## Which date goes in the calendar?

Suppose the team wants comments by Thursday and expects approval on Friday. “We’ll launch on Friday” puts a date on the wrong event.

> Please send comments by Thursday. We expect approval on Friday and plan to launch once it comes through.

If the email goes into a project report, check the timeline too. Which event does it show on Friday?

Use a [meaning map](docs/meaning-map.md) to track the claim, its source, its conditions and every passage that depends on it. Check the map against the original. For a completeness check, include requirements missing from the draft and sources you couldn’t read.

For standards, record the edition and any exceptions. Put the requirement in one column and the project’s evidence in another. A test date in the calendar still leaves the result column empty.

[See the pilot report example](examples/meaning-map.md)

## Using a chat

For a single chat, attach the [compact prompt](docs/portable-prompt.md) or the [extended prompt](docs/portable-prompt-extended.md) with all six guides. Ask the assistant to apply it to your draft.

The [installation guide](docs/installation.md) covers Codex, Claude Code, Gemini CLI, OpenCode and GitHub Copilot. Some paths still need end-to-end testing.

Say when your writing sample or style guide applies. Keep completed profiles private. See the [example profile](examples/author-profile.example.md) and [customization guide](docs/customization.md).

<details>
<summary>How much text does the assistant receive?</summary>

The core instructions run to 798 words. The assistant can open individual guides as needed. The compact prompt has 842. Pasting the extended prompt adds all 3,624 words at once. The [size report](docs/context-size.json) splits words on whitespace. Token counts and per-task context use weren’t measured.

</details>

## Working on Chtets

To report a bad edit, share the original sentence, the revision and the smallest fix. Remove private details first.

| Location | What you’ll find |
| --- | --- |
| [skills/chtets](skills/chtets/) | The installable skill, reference guides and agent settings |
| [docs](docs/) and [examples](examples/) | Setup, prompts and worked examples |
| [research](research/README.md) and [evaluations](evaluations/README.md) | Sources and saved tests |
| [scripts](scripts/) and [tests](tests/) | Python tools for validation, packaging and regression tests |

[Maintainer guide](AGENTS.md) · [Where each rule lives](docs/development.md#instruction-ownership) · [Contributing](CONTRIBUTING.md) · [Development and releases](docs/development.md) · [Changelog](CHANGELOG.md)

The [research notes](docs/research.md) explain where the instructions came from. The [evaluation guide](docs/evaluation.md) lists the checks and their limits.

<details>
<summary>For maintainers · release links for 1.2.2</summary>

Use these links once the tag and ZIP have been published. Check both against the [release list](https://github.com/RIV1992/chtets/releases) first.

```markdown
**Current version: [1.2.2](https://github.com/RIV1992/chtets/releases/tag/v1.2.2)**
[Download the skill](https://github.com/RIV1992/chtets/releases/download/v1.2.2/chtets-v1.2.2.zip)
```

</details>

[MIT license](LICENSE). Copyright © 2026 RIV1992. External sources retain their own terms.
