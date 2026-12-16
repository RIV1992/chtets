# What survived a short edit?

Neither condition won a plot on the frozen criteria. Both passed all 12. A separate review found a blind spot in the test. A museum employee could tell which photograph to copy yet still be unable to complete the upload. The proposed change failed to repair that case. **Keep the public instructions unchanged.**

## The museum case

The Russian manual names a list of photographs requested, an internal list for the curator and a list of finished copies. The last one travels with the image. See RF in the [sources](cases.jsonl), paragraphs 4, 14, 23 and 25 in original order.

One edit says “Загрузите копию и перечень в папку заказа на сервере музея.” A colleague who sees only the note has no way to choose the right list. The original rubric covered image selection, format, delivery by link, locating the photograph and the release date. Its reader question asked which image to prepare. Neither check required identifying the list.

Two readers raised the gap before seeing a question. RF0 B2 (r012) wrote “Что включать в перечень, в памятке не сказано.” RF1 B1 (r052) wrote “В памятке не уточняется, что должно быть в перечне.” Both correctly recovered the image decision. The retellings captured a problem that the score discarded. The follow-up records those observations separately, without changing either vote.

This matters even for style judgments. Two reviewers preferred “Загрузите файл” in a comparison because the reference was clear. It also left a required item out. Improving the sound of one sentence can make an instruction incomplete.

Two new reviewers applied a narrower question to anonymous notes in opposite orders. Can a new employee identify both items to upload from the note alone? Every generated note in this **one** plot fell short. These findings are separate from the original scores.

| Version | Names both items | Unspecified list | List missing |
| --- | ---: | ---: | ---: |
| A · Host alone, both variants | 0 | 1 | 3 |
| B · Public 1.2.2, both variants | 0 | 3 | 1 |
| C · Require the existing meaning map, RF0 only | 0 | 2 | 0 |
| D · Extra paragraph on retaining identifying words, RF0 only | 0 | 0 | 2 |

Both B sessions on RF0 already reported opening the meaning map. C required using it. In both D attempts the ambiguous item disappeared. This sample cannot show what caused the omissions.

A worked repair fits the 70-word cap in 69 words. Both reviewers could identify the required list. This example was prepared for the audit and excluded from every model comparison.

> Сверьте с заявкой шифр альбома, номер и сторону листа, а также положение снимка. Скопируйте только лицевую сторону целиком, со всеми четырьмя фотографиями. В папку заказа на сервере музея загрузите копию в формате JPEG и перечень готовых копий. В нём укажите позицию из заявки, архивный шифр и имя файла. Исследователю отправьте по электронной почте ссылку для скачивания без вложений. Дату выдачи сообщите, только когда хранитель подтвердит её в журнале заказов.

For future tests of shortened instructions, inventory what must accompany the main item before editing. Afterwards, give the recipient only the note and ask what goes where. Check for omissions against the inventory and for ambiguous references against the recipient's answer. Preserve any uncertainty they volunteer before seeing the question, even when they answer it correctly. A generic noun may be enough when there is only one possible object. Keep this as an evaluation question until a change repairs the failure and transfers to new cases.

## Frozen comparison

The [plan](protocol.json), [inputs](cases.jsonl) and [checks](rubrics.jsonl) were [frozen before writing](https://github.com/RIV1992/chtets/commit/2f973086e350b29bf036b6361e567b768eb7403a). The [measurement pilot](https://github.com/RIV1992/chtets/pull/9) supplied no test items. A used the host alone. B used the [public 1.2.2 files](https://github.com/RIV1992/chtets/tree/d7f34925ac228c4cf4c90911e69efb411b77f679/skills/chtets). Each plot had two variants and two attempts per condition. A stable pass requires all four edits to pass.

| Family | Stable A only | Stable B only | Both | Neither | Matched slots passing both | Repeat disagreements A / B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C · Changed quantities and downstream decisions | 0 | 0 | 3 | 0 | 12/12 | 0 / 0 |
| T · Revised spoken decision and open choice | 0 | 0 | 3 | 0 | 12/12 | 0 / 0 |
| E · Quotation and scope | 0 | 0 | 3 | 0 | 12/12 | 0 / 0 |
| F · Move one exception from first to last | 0 | 0 | 3 | 0 | 12/12 | 0 / 0 |

One original plot per language and family. The 12 plots are the units for comparisons. The Russian, French and English F sources were 2,007, 1,851 and 1,940 words. Moving the paragraph changed its position and distance to other material. This does not isolate a causal distance effect.

| Separate outcome | A | B |
| --- | ---: | ---: |
| Direct checks and word cap | 48/48 | 48/48 |
| Decision recoverable from free retelling | 48/48 | 48/48 |
| Decision recovered on request | 48/48 | 48/48 |
| Unchanged when no edit needed | 6/6 | 6/6 |
| Only the specified punctuation repair | 6/6 | 6/6 |

The direct panel flagged zero missed changes, overcorrections, unresolved facts asserted as settled, additional material errors or critical defects under the 67 defined checks. Neither panel split. The ceiling leaves no evidence of an advantage. The museum audit shows why the counts cannot certify completeness. The briefs often named exactly what to preserve. This study covers short edits from synthetic sources, without full reports or human preferences.

## Collection and separate checks

- The [main record](study.results.json) holds 120 submissions in 120 fresh model sessions. We retained the first answer. A and B saw the same materials apart from editorial instructions. Reads were self-reported. Of 60 B sessions, 42 used the core alone, 13 added the meaning map, four added the evidence guide and one added both. One A session (w004) clarified that a reported filename was a file-management guide. Another (w119) reported seeing repository routing guidance before the brief and no editorial guide. No score was excluded. File selection was instructed, without enforced isolation.
- Two reviewers per language checked 93 distinct edits against the sources, with condition hidden and order reversed. Duplicates within an item shared those votes. Each of the 96 original submissions had a separate reader. The question command required a saved retelling and stored its digest. All 96 digests matched at collection. Two other reviewers per language saw shuffled answers without stage or version labels. The stored codes identify order within language for the first reviewer. Direct votes contain failed IDs, any other issue and a style note.
- The [sensitivity checks](sensitivity.json) followed the ceiling result. New panels saw anonymous controls in opposite orders. Both reviewers localized all 12 single errors injected into A1 on side 0 and accepted all 12 intact B1 edits. They were distinct submissions. The intact text can differ from the source of the altered text. Another pair correctly classified 12 intact B2 prompted answers and 12 each of constructed partial and wrong answers. This shows sensitivity to those changes only. A later critical reading questioned whether “on peut donc monter” in FC0 A2 expressed permission. The prompted answer was explicit and the original votes stand.
- In the [exploratory Russian comparison](russian-voice.json), two fresh reviewers saw reversed pair and side orders with the frame and brief. Across 16 matched pairs from four plots they agreed on 12 acceptable ties (one identical), two preferences for A, one for B and one rejection of both. All four other outcomes involved the same museum plot. These are model judgments of phrasing. Only a human author can confirm their own voice.
- The [follow-up](transfer.json) was [frozen separately](https://github.com/RIV1992/chtets/commit/867f005b68781f919123573fac13eacb9a6b745c) after diagnosing C. The exact D paragraph was inserted after the indicated sentence in a scratch copy. New shop, garden and podcast cases plus a simple key handover each had two B and two D writers. Both versions passed 6/6 targeted edits and 2/2 controls, with the same counts for prompted answers. Four readers each saw one edit per case. Separate pairs judged the edits and the answers. These shorter tasks explicitly requested the complete handover. They did not reproduce the original difficulty. The [follow-up record](transfer.results.json) separates those 16 generations from two C and two D museum runs and the retrospective audit. The worked repair counts only as a control.
- All sessions used a single host with inherited settings. Writers, readers and reviewers can share biases. Exact build, compute, timing and costs were unavailable. All published plots are now development material.

## Replay

From the repository root with Python 3.10 or later, replay the stored votes and check their integrity. These commands do not call a model.

```sh
python3 evaluations/semantic-comparison-v1/score.py
python3 -m unittest tests.test_semantic_comparison
python3 scripts/results.py expand evaluations/semantic-comparison-v1/study.results.json
python3 scripts/results.py expand evaluations/semantic-comparison-v1/transfer.results.json
```
