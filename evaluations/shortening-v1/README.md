# Shortening operational instructions

**Keep 1.2.3-rc.1 under review.** On a known museum task, the revised instructions helped writers specify both items to upload. One recipient still added an approval step. Both versions passed every fresh case. The trial shows a repair on a single development example and leaves the benefit on unfamiliar work open.

## Why revisit the museum note?

In [the earlier comparison](https://github.com/RIV1992/chtets/pull/10), asking about the photograph could miss an error in the handover. The 70-word note must tell an archivist what to do when someone orders one photograph from an album page holding four. The archivist must copy the entire front and upload a list of finished copies alongside the image. Several lists appear in the [original RF source](https://github.com/RIV1992/chtets/blob/c00b8f9028c009537a9332477cecb7c8f275c605/evaluations/semantic-comparison-v1/cases.jsonl).

The new check keeps five earlier requirements and distinguishes two failures. The list can disappear entirely or remain impossible to identify. Paragraph 25 says to upload the list. Paragraph 23 identifies it. Paragraphs 4 and 14 explain why “the list” alone is risky. A reader who follows the draft alone can miss the obligation altogether.

For example, two actual RF0 edits in the second round say “Загрузите копию и перечень в папку заказа на сервере музея” (S2) and “Загрузите файл и перечень готовых копий в папку заказа на сервере музея” (X1). Two words identify which list to use. The rubric also accepts a description by its fields.

## How to read the records

[Round one](plan.json) and [round two](confirmation.json) each specify six new synthetic tasks, source anchors, questions and instructions. S uses 1.2.2. X uses the first proposal in round one and the third in round two. RF0 and RF1 change the location of the exception within one source. Each version has two attempts per order and per fresh task.

Each round used 32 separate writer sessions. Two model reviewers per language saw anonymous edits in opposing orders. A pass requires both reviewers to accept and the word limit to hold. A split remains unresolved. Eight model readers each saw one museum note and three unrelated notes, with only the situation and the finished text. Readers handed over the task and recorded uncertainties before seeing the questions. Two further reviewers judged the anonymous responses. An uncertainty can coexist with a correct answer. The two reading stages share readers.

| Round and material | Direct passes S / X | Correct free handovers S / X | Correct prompted answers S / X |
| --- | --- | --- | --- |
| First, museum | 0/4 · 3/4 | 0/4 · 4/4 | 0/4 · 4/4 |
| First, six fresh tasks | 12/12 · 12/12 | 12/12 · 12/12 | 12/12 · 12/12 |
| Second, museum | 0/4 · 4/4 | 0/4 · 3/4 | 0/4 · 3/4 |
| Second, six other fresh tasks | 12/12 · 12/12 | 12/12 · 12/12 | 12/12 · 12/12 |

In both rounds two S museum notes omitted the list and two left it ambiguous. All S museum responses were partial. Each fresh set paired an obligation with a separate case where another person's task or another channel should stay out, in Russian, French and English. In round two these covered plant labels, collecting a clock, festival recordings, a game pickup, a station notice and a dance booking. Both attempts passed on each plot. These tasks left little room to distinguish versions.

## Why the instruction changed twice

One first-round edit split reviewers over the location of a photograph. All four X readers also wondered where to find the access expiry date. The upload question alone missed this. Paragraph 26 supplies the answer in the access settings.

The second proposal made scope explicit. The third asked writers to check where a reader could find required values. Two reviewers screened twelve museum notes with an extra check on the source of the expiry date when included. S passed 0/4, the second proposal (Y) 1/4 and the third (X) 4/4. The eight S and X notes in that screen were reused with new reviewers and readers for round two. Count those generations once. The museum results informed selection. Only the six additional plots in round two tested the third proposal on fresh material.

## What still went wrong

All four final X readers named both items. In RF0 X2 one made permission for the other photographs a prerequisite (a40 and a38). In RF1 X1 another raised the same concern tentatively (a56) and answered correctly when asked. Both original votes stand. Two of four free handovers raised the issue. Another reader wanted the list format. One reviewer flagged compressed phrasing in three of the four X notes. The checks cover selected decisions, leaving other details such as testing the download outside the pass count.

A separate probe gave eight new readers just RF0 X2 or a version spelling out the exception in one sentence. Both notes used 70 words. Four of four readers per version identified both items and none added an approval. The setting changed from four tasks to one. The probe failed to reproduce the error and gives no reason to adopt the extra wording.

## Replay and limits

Run from the repository root with Python 3.10 or later.

```sh
python3 evaluations/shortening-v1/score.py
python3 -m unittest tests.test_shortening
python3 scripts/results.py expand evaluations/shortening-v1/confirmation.results.json
```

[First results](study.results.json) and [second results](confirmation.results.json) preserve the texts and votes. The latter includes the separate probe and one ungraded RF0 sample per package format under `cases.RF0`. All three samples identify the list by name or fields and give the source of the expiry date. Replay checks structure and totals without regenerating or judging prose. For source review, use the pinned RF file above and its SHA-256 in each plan.

All participants were model sessions on one host. Human acceptance, independent model behavior and token costs remain unknown. Guide use was self-reported. No writer reported opening the review guide, so the trial cannot establish its effect. The core and meaning map exceed their [size targets](../../docs/development.md#measure-the-material-actually-used). Test a leaner version on fresh, harder sources before treating the extra length as justified for general use.
