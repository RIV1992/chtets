# Can the test separate an editing error from a reading error?

**Decision, 15 December 2026.** The first pilot failed its agreement rule. A separate reader retest met its own criteria. Proceed to the design of an unseen comparison using the revised reader procedure. Keep Chtets 1.2.2 unchanged. These public examples are for development only.

## Four editing tasks

| ID | Dependence | What the edit must protect |
| --- | --- | --- |
| C · Russian report | 42 of 75 means 56%, below the 60% threshold for a second group. | Correct the heading, calculation and decision. The separate 70% for audio guides still applies. |
| T · Russian voice note | The author changes her mind about the tram bell and leaves the music undecided. | The bell precedes the line in both versions. Compare music on and off without selecting one. |
| E · English notice | A curator’s remark concerns a garden. The workshop uses a different space. | Keep the exact quote, require a Saturday workshop ticket and preserve Sunday’s unknowns. |
| F · French museum notes | The first of eight sections exempts one event from a general rule near the end. | Keep booking and the cutoff for the other event. A second writer saw the exception moved next to the draft. |

The [protocol](protocol.json), [source tasks](cases.jsonl) and [meaning checks](rubrics.jsonl) were fixed before generation. Each check identifies the supporting passages, what must change, what must survive or what remains open. Use the source and brief for editing. Hide the checks, questions and reference answers from writers.

## What happened

| Check | Result | Unit |
| --- | ---: | --- |
| Valid original or alternate wording accepted | 8/8 | Prepared text |
| Single deliberate fault located exactly | 8/8 | Prepared text |
| Prepared reader answers classified correctly | 8/8 | Handover |
| Live edits meeting all direct checks and caps | 5/5 | Four tasks plus F in a different order |
| Free retellings judged complete by both reviewers | 3/5 | One per edit |
| Prompted answers judged complete by both reviewers | 2/5 | Same readers as above |

**C exposed a leading question.** A reader correctly reported the two percentages and the decision, then observed that the edit never mentioned a separate survey. The question had supplied that phrase from the source. One assessor accepted the practical answer. The other rejected it. The draft brief required the audio guide figure and its population, with no request to state how the data were collected.

**F exposed a missing publication context.** The website notice said “sur notre site”. Both readers used “site des organisateurs”. The answer key named the museum. Both reviewers marked both free and both prompted replies partial. Neither reader had received the publication frame. Moving the exception closer did not change this pattern. The display context is a plausible explanation. One run per order cannot isolate distance, wording or tool use.

## Reader retest

We froze [a separate protocol and two new messages](reader-retest.json) after preserving the original votes. R asks about percentages and a bus decision without presuming a survey. M supplies the site on which a cinema notice appears. The audience and graders share that setting. Accept equivalent quantities and references, including 26 out of 40 for 65%. A wrong booking channel still fails.

Two readers per message gave an unaided retelling, then answered a fixed question. Two fresh graders agreed on all six seeded responses, including two deliberately incomplete answers. They marked 4/4 free and 4/4 prompted answers correct. The retest used fixed messages and changed several conditions together. It cannot measure improvement in the editor or isolate a single cause. The initial votes stand.

## Replay and limits

The [initial record](study.results.json) and [retest record](reader-retest.results.json) use the [shared result format](../../docs/results.md). Run from the repository root with Python 3.10+.

```sh
python3 evaluations/semantic-dependencies-v1/score.py
python3 -m unittest tests.test_semantic_pilot
python3 scripts/results.py expand evaluations/semantic-dependencies-v1/study.results.json
```

The scorer checks frozen inputs, coverage, word caps and vote agreement. It replays the decisions without generating new prose or making semantic judgments. The first decision remains false even when the retest passes. Counts describe the items in these packets, with no statistical confidence claim.

- Each writer received the [public core at the tested commit](https://github.com/RIV1992/chtets/tree/d7f34925ac228c4cf4c90911e69efb411b77f679/skills/chtets), access to its guides and one rendered task. Guide reads are self-reported. F used the meaning map, while its near variant used the core alone. Both had the same 630 source words.
- Readers saw only the live edit in the first round and the published message with its frame in the retest. They submitted free retellings before seeing the questions. Panels saw anonymous submissions mixed with prepared controls. Each panel’s second reviewer saw reversed order. In each record, position is the first reviewer’s order within that panel. Direct reviewers had source, draft, brief and checks. Answer reviewers had the question and key, plus the frame in the retest.
- The cases, controls and votes came from model sessions in one environment. No human audience, private material or author approval was involved. Exact model build, cost and timing were unavailable. The French notice tests one separated exception, with no full-length report claim.

For the next comparison reserve fresh plots, use the same setting for the recipient and grader, and ask about information the deliverable should actually contain. Keep prompted and free scores separate. Never count the near variant, another vote or a repeated reading as a new independent plot.
