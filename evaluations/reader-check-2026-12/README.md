# Can a reader recover the intended decision?

**Keep 1.2.1 unchanged.** A short check for plausible misunderstandings cleared a first screen. It fell short on a second set of new tasks. Both sets are now public development material. Neither estimates performance in everyday use.

## Intervention

The writer tries a single plausible reading that would change what someone does or how they understand the author's reason, position or commitment. If the source rules out that reading, the writer looks for wording in the draft that rules it out too. Where needed, the writer makes a small supported repair and checks the other conditions. A genuinely open question stays open.

The [first protocol](protocol.json) contains the exact addition and common prompt. The [follow-up protocol](followup-protocol.json) reused the same wording. A fresh reader saw only the final message and handed it over in their own words. This handover was a measurement step. The writer received no feedback.

## Results

A case counts only if **both edits** satisfy all four meanings, stay within the word cap and survive handover without a veto. Each cell below shows 1.2.1 followed by the candidate. Strict scoring requires agreement on every positive item and accepts either reviewer's veto. Permissive scoring needs one positive per item and a shared veto to block.

| Synthetic set | Run 1 | Run 2 | Both runs, strict | Both runs, permissive |
| --- | --- | --- | --- | --- |
| First, 12 challenges | 6 → 10 | 6 → 9 | 6 → 8 | 8 → 9 |
| Follow-up, 9 challenges | 7 → 7 | 6 → 7 | 6 → 7 | 7 → 7 |

- All 21 unedited challenge drafts failed at least one meaning check. All were rated readable. The three adequate controls per series stayed verbatim in every run.
- Before handover, edits passed strict content checks in 17 → 21 of 24 slots and 14 → 16 of 18. Readability was 24 → 24 and 17 → 17. All edits fit. There were no new direct vetoes relative to the corresponding baseline. A disputed veto in F2 applies to the same output reused in three slots.
- Consistent gains in the first set were E1 and E3. One reviewer distinguished “booking email” from “booking confirmation” in the baseline handovers for E1. Under permissive scoring only E3 remains. The editor specified why restoring a chuckle matters to the impression of the speaker's affection for the ferry. Both baseline edits had already identified the right sound.
- The second set targeted reasons, constraints and scope after the first set's gains were confined to English. U1 gained the first rented apartment detail alongside the author's thanks. In V3 a reader turned stable traffic into an exact match. The edited phrase “autant de voitures” itself invites that inference, despite passing both direct reviews. Under permissive scoring V3 offsets U1.
- The first screen required two additional consistent passes, gains in both runs and under permissive scoring, no new direct veto, no aggregate readability decline and unchanged controls. The follow-up also required a gain beyond English. It met that last condition but missed the first three. We keep the series separate.

## Sensitivity to a new reader

After scoring both series we held all edits and direct grades fixed. Fresh readers and fresh reviewers repeated the handover step for all 62 distinct challenge edits. The [additional readings](reread.json) are a sensitivity check, excluded from the adoption decision. In one batch the reader revised four paraphrases after the review packets had been prepared. The saved texts are the exact versions the reviewers received, verified by the original batch digest.

The strict handover result changed for eight distinct messages. Consistent passes went from 8 to 8 in the first set and from 5 to 6 in the follow-up. E3 and U1 remained gains. E1 disappeared as a gain and R5 became a loss. A changed handover score can reflect the reader, the assessment or both. In R5 the phrase “в каталоге” can indicate where to submit the change or which caption is being changed. Naming the button removes that ambiguity. In U3 one reviewer objected to “schoolchildren”, a detail already present in the draft and absent from the source notes.

## Recalculate

Run `python3 evaluations/reader-check-2026-12/score.py` from the repository root with Python 3.10 or later. This recomputes the scores offline. It cannot regenerate the prose or certify independent model sessions.

- [First set](cases.json) includes English E, French F and Russian R. [Follow-up](followup.json) includes Russian U, French V and English W. IDs ending in 4 are controls. Each record includes the source, brief, draft, cap, four checks, possible misconception and an illustrative wording. The latter was withheld from writers and judges and is not an answer key. In E5 even that illustration can omit the distinction between completing and submitting a log.
- The package was 1.2.1 at `2defa8be5e613cd531509f3bf9ddfb88021fd76b`. Separate sessions of the same host model handled the writing, reading and assessment. Writers could consult the package and count words locally. Each writer saw one batch with source, brief, draft and cap. First orders were `R4 R2 E1 F2 E3 E2 F1 R1 R5 R3 F4 E4 F5 F3 E5` and `U2 U1 W3 V3 U4 V1 V4 W4 W1 V2 U3 W2`. Both arms reversed their order for run two. No retries were requested.
- The results map names the original draft and the two pairs of edits (`base1`, `test1`, `base2`, `test2`). Within a task identical messages shared an opaque ID, handover and judgments. This left 53 and 36 unique messages including drafts and controls. A reader saw at most one variant per task.
- Separate reviewer pairs saw anonymous variants in varied order with the source, brief, requirements and risk. Each direct rating contains four coverage bits in criterion order, a veto flag, a Russian note and a readability flag. Handover ratings omit readability. A missing element fails coverage. A material misstatement can veto a message even when all four items are present. Disputes over vetoes and coverage are counted separately. The cap counts whitespace-separated strings containing at least one alphanumeric character.
- Inputs and decision rules were recorded locally before each series. The second series followed the first result. This was a small, synthetic, model-only study in one environment. Reviews can share biases and batches can affect behavior. There was no external preregistration, exact model build or compute measurement, and no human voice or field test.
