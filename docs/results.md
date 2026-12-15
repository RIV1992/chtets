# Reusing results across runs

Use this format for new comparisons where several runs share the same answer or a reader rates the same message twice. Keep published records in their original format. Store the protocol, model conditions and grading criteria alongside the study.

Start with an array of cases. Give each case one ID and each generation or reassessment a distinct slot. Keep everything the reviewer actually saw, including whitespace. This synthetic example has two judgments of the same text.

```json
[
  {
    "id": "c1",
    "source": "The lab ran the trials.",
    "results": {
      "initial": {"text": "The lab ran them.", "reader": "A", "clear": true},
      "reread": {"text": "The lab ran them.", "reader": "B", "clear": false}
    }
  }
]
```

Run from the root with separate input and output paths. Shell redirection overwrites existing files.

```sh
python3 scripts/results.py pack cases.json > study.results.json
python3 scripts/results.py check study.results.json
python3 scripts/results.py expand study.results.json > restored.json
```

Commit only the compact study and its protocol. Keep scratch copies outside public source directories. The [tool](../scripts/results.py) stores each exact text once in `messages`. Each `assessments` entry points to a message through `text` and preserves all other result fields. Equal assessments share an ID. The `runs` table maps every case and slot to its assessment. Preserve provenance in each slot name or result, including whether a reader or output was reused. Repeated slots alone cannot prove independent generations.

IDs are local to one export. Expansion preserves JSON values, case order and slots. Object key order and indentation can change. Validation checks structure and references. It cannot verify the judgments or consent to share material.
