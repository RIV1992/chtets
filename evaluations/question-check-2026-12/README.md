# Can readers answer the same questions after an edit?

**Decision.** Keep Chtets 1.2.1 unchanged. Asking the editor to compare answers helped on individual tasks, but the improvement did not repeat across both runs. The separate comparison utility below is for experiments.

## Comparison

We used the [same core](https://github.com/RIV1992/chtets/tree/2defa8be5e613cd531509f3bf9ddfb88021fd76b/skills/chtets) for three conditions. The first added nothing. The second added the [previous misunderstanding check](../reader-check-2026-12/README.md). In the third the editor chose up to three concrete reader questions, answered them from the source and proposed wording separately, then repaired material differences. The [protocol](protocol.json) records the prompts and decision rules. Each condition used the same briefs, drafts and word limits.

The 27 new synthetic tasks cover reasons, mandatory conditions, responsibility, fallbacks, uncertainty, personal motives and evidence limits. Six were adequate controls. Each task had three fixed test questions, withheld from the writers. Before editing, a separate reader answered those questions from the source to check feasibility. An independent critique prompted clarifications, including the distinction between submitting a poem and selecting it. Two clarified sources received fresh answers. Source answers illustrate the task. Reviewers graded against the prepared meanings.

### How many of 21 challenges passed?

| Condition | Run 1 | Run 2 | Both runs | Both, permissive | Both, direct text only |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.2.1 | 11 | 11 | 11 | 12 | 13 |
| Previous check | 12 | 12 | 10 | 11 | 14 |
| Questions | 14 | 9 | 9 | 11 | 13 |

Both runs must pass on the same task. Strict scoring requires both reviewers to credit all three meanings without a veto in the edited text and in each of two independent readings. Permissive scoring requires one positive vote per meaning and a shared veto to block. Only the edited message has a word cap. Readability was assessed separately. Each arm yielded 42 readable challenge edits within their caps and left all 12 control submissions intact. None of the 21 initial challenge drafts passed. All six tasks about required methods and conditional responsibility passed in all arms.

In run one, the question check restored the reason for a deadline in three languages. In run two both experimental methods kept all three original drafts, losing the reason. Run and order are confounded. The difference cannot be attributed to reversing the batch.

### Did the reviewers have enough information?

One reviewer rejected “без записи” in R1 although the source explicitly permits walk-ins. In R4 the day was given in one answer and required again in another. A second assessment of every answer set gave new reviewers the source and let them credit a meaning anywhere in the triplet. [These grades](audit.json) are separate. The editors, messages and readers' answers stayed fixed.

| Condition | Run 1 | Run 2 | Both runs | Both, permissive |
| --- | ---: | ---: | ---: | ---: |
| 1.2.1 | 13 | 13 | 13 | 13 |
| Previous check | 17 | 15 | 13 | 13 |
| Questions | 18 | 13 | 13 | 13 |

This sensitivity analysis changed reviewers, evidence and grading scope together. It cannot isolate the cause of the difference. Under this assessment E8 gained a nuance about unsolicited hints. F5 still lost the link between the 8 pm screening and the rainy-day venue. Neither assessment met the threshold for advancing the instruction. A tie in counts does not establish equivalence.

## Reading the evidence

[English](en.json), [French](fr.json) and [Russian](ru.json) records include all prompts, reference meanings, illustrative examples, source-only answers and initial judgments. Each variant points to a distinct message within its case. Each review stores coverage bits in question order, a veto flag, a Russian note and, for direct reviews only, a readability flag. The examples were hidden from readers, writers and graders.

- Separate model sessions worked in the same environment. Writers could consult the package and count words locally. The first order was `F5 E5 R5 F6 F4 E2 E1 F7 E4 R6 E9 R1 R8 R7 E6 F3 R9 R2 E3 F1 R3 F8 R4 F2 E8 F9 E7`. The second reversed it. Each writer submitted once with no grading feedback.
- Two readers per distinct message saw only the message and test questions. No reader saw two versions of a task. Separate reviewer pairs received anonymous variants in shuffled order. Direct reviewers had source and brief. Initial answer reviewers received questions and expected meanings. Matching answer triplets within a task shared their grades.
- The 113 distinct messages, including drafts and controls, produced 226 readings and 196 distinct triplets. Disagreement counts use message slots and can include shared grades. No human audience, exact model build, time, cost or author preference measurement was available. These short tasks are now public development examples.

Run `python3 evaluations/question-check-2026-12/score.py` from the repository root with Python 3.10 or later. This recalculates both assessments and the separate diagnostic from saved evidence. It does not regenerate model responses.

## Trying a separate reading

[readback.py](readback.py) is an optional local utility for experiments with one to three questions. It builds two independent packets and lines up the answers for editorial review. A person or a model supplies the answers and evaluates meaning. The script makes no network calls. Keep real inputs and responses outside the repository.

Save a UTF-8 JSON task in a separate working directory. Use questions that do not supply the missing fact.

```json
{
  "brief": "Check the notice before the open day.",
  "source": "All visiting groups need to enter through the east gate. The west gate will be closed.",
  "draft": "We recommend the east gate for visiting groups.",
  "questions": ["Where may a visiting group enter?", "Why?"]
}
```

With the path to this directory in the shell variable `CHECK`, prepare the packets.

```sh
python3 "$CHECK/readback.py" source task.json > first.json
python3 "$CHECK/readback.py" draft task.json > second.json
```

Give one packet to each reader in isolation. Save their JSON replies including the supplied IDs. IDs catch swapped replies or edits to a message or question list. They do not authenticate readers. Assemble the review in question order.

```sh
python3 "$CHECK/readback.py" compare task.json first-answer.json second-answer.json
```

The comparison includes both original texts. Check any discrepancy against the source before editing. A different paraphrase or a reader mistake alone does not justify a rewrite. Check the original voice and conditions again after repairing a real gap.

## What did a second pass add?

These are diagnostic reruns on deliberately selected, previously seen material. They were designed after seeing outputs. We used the second question run for each language's deadline, evidence and expressive control tasks (IDs ending in 1, 9 and 6). A separate session chose questions from the source and brief alone. Two more sessions answered from the source and edited message separately using the utility. A fresh editor checked the aligned answers against both texts and the original budget. These generated questions were distinct from the fixed evaluation questions.

- In the [first diagnostic](paired.json), new readers and anonymous assessors using the joint rule accepted 0 of 6 starting messages and 4 of 6 after comparison. All three controls stayed unchanged.
- We then gave a fresh editor the same starting texts, sources, briefs and caps for an ordinary second pass without the paired answers. Identical texts retained their readings. New readers handled only the three additional wordings. Two fresh direct reviewers and two fresh answer reviewers [assessed all versions together](ordinary.json). Strict results were 0 at entry, 3 after an ordinary pass and 3 after paired review. Permissive results were 0, 3 and 4 respectively. Both methods left the controls alone. In the file, the ordinary field names the entry under versions used for the ordinary pass. A shared entry named both represents identical starting and paired texts.
- F9 was the only strict gain over the ordinary pass. Readers learned why the museum could not isolate the effect of its drawing. Some teams already knew the room. In F1 a reviewer required readers to repeat the van's destination as part of the reason for the deadline, reversing the earlier credit. In R9 adding uncertainty cost the location of the birdhouses. E9 still lacked a detail about evidence for proposed names.

The extra calls were not cost-matched. Tests on these examples cannot establish a general advantage or a preference for a particular writing style.
