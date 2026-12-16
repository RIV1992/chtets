# Shorter instructions and what readers recover

**Keep C as the 1.2.3-rc.2 draft.** It brings the core and meaning map back within their targets. Correctness still varied on repeat attempts. The strongest reason to reject the later wording (D) is a case where both style judges preferred two edits that left the recipient guessing which list to upload.

| Whitespace words | B, rc.1 | C, rc.2 |
| --- | ---: | ---: |
| Core | 860 | 798 |
| Meaning map | 596 | 475 |
| Compact manual prompt | 904 | 845 |
| Extended manual prompt | 3,845 | 3,665 |

C retains B’s paragraph on shortening instructions verbatim. It shortens other guidance, asks whether the author would say this to this reader, and keeps the optional map focused on definitions, dependencies and the handoff. The installable package still contains ten files. Sizes come from the files. Actual token use and latency are unknown.

## First comparison

[Plan and source anchors](plan.json) · [Outputs and votes](study.results.json) · [Baseline source](https://github.com/RIV1992/chtets/tree/a6b873098b0c9a632638faff1826798e12fc80dd) · [Museum source, record RF](https://github.com/RIV1992/chtets/blob/c00b8f9028c009537a9332477cecb7c8f275c605/evaluations/semantic-comparison-v1/cases.jsonl)

| Material | Direct passes B · C | Correct reader answers B · C | Agreed voice preference B · C | Split |
| --- | --- | --- | --- | ---: |
| One museum task, two paragraph orders | 1/4 · 3/4 | 1/4 · 3/4 | 2 · 2 | 0 |
| Six new tasks in Russian, French and English | 11/12 · 11/12 | 11/12 · 11/12 | 2 · 4 | 6 |

The identical totals on fresh tasks hide different judgments.

- **English rental handover.** Each version once explained that a billing label did not prove collection. The test required explaining whether it authorised release. Both editors flagged the gap. The source basis is an inference from the handover and billing rules. All readers answered the separate first-load question correctly.
- **Russian illustration feedback.** In B one reader could describe where to draw the steam but missed why. Both readers of C understood.
- **French weaving shift.** In C one reader could restate the departure rule but could not tell whether a required strip was already in the pouch. Both readers of B understood. The direct check allowed the absence to be implicit. The loss on this case warrants caution even though the group total held.

Both voice reviewers marked some stiff wording in 4 of B’s 12 fresh texts and 1 of C’s. They could flag different passages in the same text. In the museum notes they marked 2/4 in each arm. Preferences and factual passes measure different things.

## What a local edit can repair

The [diagnostics](diagnostics.json) separate word-level interventions from model-generated edits. Eight new readers each saw one version of four messages, with two edited and two intact. Each cell below represents four readers answering a targeted question.

| Message | Intact, correct | Edited, correct | Observation |
| --- | ---: | ---: | --- |
| Mouse behind the sugar bowl | 0 | 4 | “Пар пусти к форточке, а то он сразу её выдаёт” connects the direction to the delayed discovery. |
| Archive upload | 0 | 4 | “Перечень готовых копий” distinguishes the handover list from other lists. |
| Weaving shift | 3 | 4 | Judges split on the fourth intact answer. Several clauses changed, including the missing strip. |
| Rental counter | 4 | 4 | A new question asked directly about permission. Readers inferred the limit even before the edit. |

These selected repairs stayed within the original word limits. They cannot establish that the skill will produce the repairs unaided.

Four separate single-task sessions on the museum source passed direct review twice per arm. The batched failures still count. Neither result isolates the effect of working in batches. The two manual prompts each produced three ungraded samples. On RF0 the compact sample left the list unnamed. The extended one gave the fields but located the picture on a spread, a potential scope error. Neither format has demonstrated parity with the native skill.

## Test of a further wording change

[Second plan and exact replacement](followup.json) · [Second outputs and votes](followup.results.json)

D used 800 core words. It replaced “Use the shortest unambiguous source names” with “Distinguish items by purpose. Keep reasons with actions.” Only the race and puzzle magazine tasks were new. Earlier tasks now served as controls.

| Material | Direct passes C · D | Correct reader answers C · D | Agreed voice preference C · D | Ties · splits |
| --- | --- | --- | --- | --- |
| Museum | 3/4 · 1/4 | 3/4 · 1/4 | 1 · 3 | 0 · 0 |
| Six reused tasks | 10/12 · 10/12 | 11/12 · 11/12 | 3 · 4 | 2 · 3 |
| Two new tasks | 4/4 · 4/4 | 4/4 · 4/4 | 0 · 2 | 0 · 2 |

D failed the predeclared museum check. In RF0 both judges preferred D twice, yet both D notes gave only a generic list. Both C notes identified it.

On repeat, all four orchestra messages ended at pickup. The rubric also required saying that Lyosha would handle distribution on stage alone. That requirement may exceed what the recipient needed for pickup. The frozen score stands. All four readers answered a different question about folders correctly. In the illustration task one reader per arm again missed the reason for the steam's direction.

One RF1 C2 review packet captured 67 words before the writer added “Вырезку не делайте.” All initial panels saw the same text. The final 70-word revision and separate reassessment appear under `cases.RF1.late`. The item remained ambiguous and the answer partial. The additional style panel split where the original panel preferred C. Count this generation once.

## How to inspect the evidence

Each round used eight writer sessions on one host. Each matched pair had the same task order. Each task had two attempts per version. Eight other readers per round saw one text per family and no alternate version. Round one collected free retellings before the questions. Round two used questions only. Two anonymous-source reviewers assessed each edit and two separate reviewers assessed answers. Both must accept for a clean pass. Two further reviewers judged style in matched pairs with sides reversed for the second reviewer. A split includes a preference against a tie.

All participants were model sessions. The synthetic sources, small sample and shared model limit generalisation. Guide use was self-reported. No human author approved a voice. The replay validates assignments, quotes and totals from recorded votes. It cannot verify the prose judgments.

```sh
python3 evaluations/compact-rc/score.py
python3 -m unittest tests.test_compact_rc
python3 scripts/results.py expand evaluations/compact-rc/followup.results.json
```
