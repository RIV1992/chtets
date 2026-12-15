# Working on Chtets

Chtets helps writers edit prose while preserving meaning and voice.

- **Writing task** — Start with [SKILL.md](skills/chtets/SKILL.md). Follow its links only for the difficulty at hand.
- **Behavior change** — Find the affected rule and a check in the [ownership map](docs/development.md#instruction-ownership). Search `skills/chtets/` first. Reproduce the failure, edit the source rule and try a fresh example with the same risk.
- **Evidence** — Use the [evaluation index](evaluations/README.md) for recorded outcomes and the [research index](research/README.md) for background. Keep candidate rules and old results separate from current instructions. Use synthetic examples or material cleared for sharing.
- **Packaging** — Check the [installable ZIP manifest](scripts/manifest.json) and [build instructions](docs/development.md#maintainer-tools). Keep personal profiles and drafts outside the public source.

## Before submitting

In a Git checkout, stage new public source files before building. Run these checks from the root with Python 3.10+.

```sh
python3 scripts/validate.py
python3 -m unittest discover
python3 scripts/package.py
```

The builder regenerates `docs/portable-prompt*.md` and `docs/context-size.json`. Review the diff and commit any generated updates with their source. Report writing observations separately from automated checks of files and packaging.
