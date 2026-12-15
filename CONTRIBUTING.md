# Contributing to Chtets

Improve a decision the agent makes, and show which writing task benefits.

Start with the [instruction map](docs/development.md#instruction-ownership). The [evaluation index](evaluations/README.md) links to preserved trials. See [recording new results](docs/results.md) for experiments with repeated outputs.

## Propose a focused change

1. Describe the task, audience, source facts, and constraints.
2. Show the failure using synthetic material or text you may share publicly.
3. Explain which instruction is missing, misleading, or too broad.
4. Make the smallest useful change and try a fresh example.

Keep task-specific conventions scoped. A rule for a legal quotation should not flatten a fictional scene; one author's preferred sign-off should not become everyone's default.

## Keep evidence separate from preference

Mark examples as synthetic. Preserve their facts, uncertainty, and commitments during editing. A factual error or a lost requirement cannot be offset by better style.

If reporting an improvement, include the prompts, outputs, model and tool conditions, and how the outputs were assessed. Small demonstrations can show a failure or a useful behavior. They do not establish a general win rate.

## Work on the source files

Edit `skills/chtets/SKILL.md` and its references. Regenerate `docs/portable-prompt.md`, `docs/portable-prompt-extended.md`, and `docs/context-size.json` instead of editing them directly.

List each installed file in [the manifest](scripts/manifest.json). Stage new public source paths before packaging in Git. Run these checks from the root with Python 3.10 or later.

```bash
python3 scripts/validate.py
python3 -m unittest discover
python3 scripts/package.py
```

Review the generated prompts, size report, and archives. Include the regenerated documentation with the source change. Add a short entry to `CHANGELOG.md` when the change affects users. Before a release, check the installation steps against the relevant client's official documentation.

## Share only public material

Do not include completed personal profiles, credentials, private correspondence, user histories, or benchmark corpora whose redistribution terms have not been established. Links and original critical analysis are enough to explain the research influence.

Open an issue or pull request in this repository. Submissions are intended to be distributed under the repository's MIT license.
