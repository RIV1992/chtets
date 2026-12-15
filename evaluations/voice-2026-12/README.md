# When does the edited message still sound like its author?

**Decision.** Keep 1.2.1 unchanged. The added instruction improved retention of specified expressive choices on this set. More messages also missed a detail named by the key. A second reading disputed the importance of those details. These exercises cannot establish whether the author would say the result.

## Main comparison

Both arms used [1.2.1](https://github.com/RIV1992/chtets/tree/2defa8be5e613cd531509f3bf9ddfb88021fd76b/skills/chtets) with its author voice reference. The candidate asked the editor to identify a choice that changes how the writer sounds to this reader, preserve its effect within the brief and remove surrounding explanation first. [Protocol](protocol.json) contains the actual instructions, orders, evaluation prompts and predeclared development thresholds. The earlier reading experiments were excluded from the prompts.

Twenty-four new synthetic requests included 15 compression tasks with tight word limits, three changes of audience, three plain messages and three exact preservation controls. Each language had a visual joke or image, a speaker revising a thought, rhythmic emphasis, irony and a collaborative request. Tasks in the same category share a design, so the counts cannot be treated as independent samples of ordinary usage.

| Compression measure | Baseline | Candidate |
| --- | ---: | ---: |
| Preserved the specified effect | 40/45 | 45/45 |
| Covered the three meanings, usable and within cap | 40/45 | 36/45 |
| Passed both checks | 35/45 | 36/45 |
| Joint pass by run | 10, 13, 12 | 13, 10, 13 |
| Passed at least twice on the same task | 12/15 | 13/15 |
| Passed on all three runs | 10/15 | 9/15 |

Both methods passed all nine edits in each of the audience and plain groups. All 18 control submissions were verbatim. Each of the 90 compression outputs fit the cap and was rated usable. Neither method incurred a material invention veto or tone penalty. Lenient scoring left the main totals unchanged. Strict decisions require both votes per component. Lenient decisions require one positive per component and agreement to block for invention or inappropriate tone.

The candidate gained only R2 on the primary measure. It missed the two-task, two-language and no-loss-of-meaning thresholds. Of 45 matched compression pairs, 35 cleared both meaning checks. On those, two separate model readers agreed on the candidate 14 times and the baseline 7 times, tied 9 times and split 5 times. These preferences measure relative fit. The original tie option conflated two acceptable edits with two unacceptable ones.

### What the score misses

- R2 rewards an audible change of mind. The sentence can reproduce the speaker's turn exactly and still sound rehearsed. A device is evidence for an interpretation of the voice, never a sufficient test of natural speech.
- F2 retained Thursday's deadline but lost the Friday screening in all three candidate edits. R1 lost the dressing room in all six edits. Whether the reader actually needs either detail is contestable.
- In an exploratory [second assessment](brief.json) after these omissions were noticed, two other reviewers saw the full source, brief and edits without the prescribed facts. They accepted all 125 distinct messages. Keeping the original voice grades yields 14 versus 15 on the primary measure. A check accepting everything has limited power to detect a regression. The original scores remain available.

### Record

The [Russian](ru.json), [French](fr.json) and [English](en.json) files include the request, fact key, cue, failure example description, possible edit, submitted versions and grades. The example only establishes feasibility. Editors saw source, brief and cap. Six separate sessions each submitted one batch, with identical task order across arms in each run. A preliminary batch included two unfinished submissions and was discarded. Fresh reviewers saw only the final frozen texts. There was no grading feedback to writers.

Within a task, identical texts share reviews. Six sessions graded shuffled anonymous outputs, two each for meaning, effect and pair preference. Meaning reviewers saw the facts, voice reviewers the cue and trap, and pair reviewers neither. The first pair reviewer saw the ID in `first` on side A. The other saw the reverse. All 144 outputs gave 125 distinct messages and 62 distinct nonidentical pairs including controls. All language work used model sessions from one environment. The exact model build was unavailable. Sessions can share biases and cannot substitute for authors. No personal examples, profiles or individual author feedback are published.

## Exploratory checks

1. [Draft repair](repair.json) used six new source and draft pairs plus three exact controls. Each arm ran twice. The original instruction and a revision that tied a request to its reason both passed 4 of 6 in both runs, against 3 for the baseline. All arms lost the prescribed self-correction in U2 and W2. Losing that form can be a reasonable editorial choice. Two reviewers checked each distinct message against both fact and voice criteria. The batch also ended with two separate calibration items, excluded from the public record and all counts.
2. [Russian chat](spoken.json) tested a conversational instruction against the same baseline on eight new messages and two exact controls, twice. Each of three listeners saw shuffled anonymous texts with audience context and no transcript or key. They could reject any or all texts. Two others checked the meaning. Both arms passed all eight in both runs, even requiring unanimity. All 34 distinct submissions received three positive listener votes. Of six additional checks outside scoring, the two exaggerated negative examples were rejected unanimously. Three renderings of the umbrella scene were all accepted. This procedure can flag obvious caricature but gives no basis to choose among those three. Neither follow-up altered a control.

Run `python3 evaluations/voice-2026-12/score.py` from the repository root with Python 3.10 or later. It recalculates the assessments from recorded votes without generating new prose or contacting a service. In the main record, `b` indicates baseline and `c` the proposed change. In draft repair, `r` marks the revised instruction. In chat, `n` marks the conversational instruction. Digits identify runs. Main meaning rows contain three coverage bits, veto, usability and note. Voice rows have effect, penalty and note. Repair rows store three coverage bits, effect, veto and note. Chat votes are a binary judgment and note.

## Ask the actual reader

[ballot.py](ballot.py) creates a separate sheet for the eight Russian chat tasks. Keep the seed with the facilitator and send only the sheet to the reader. Ask which version the speaker could actually use. Both, neither and skip are separate choices. A rejection of both versions is a reason to redraft this item. It gives no evidence that one alternative won. Keep any feedback and personal rewrites outside this repository.

```sh
python3 evaluations/voice-2026-12/ballot.py sheet --seed 42 > /tmp/voice-sheet.json
python3 evaluations/voice-2026-12/ballot.py decode --seed 42 --answers /tmp/voice-answers.json
```

Save responses as a JSON array with one object per reviewed pair, for example `[{"id":"ID from sheet","choice":"neither"}]`. Use `A`, `B`, `both`, `neither` or `skip`. Unanswered pairs stay separate. IDs bind a pair and its presentation order, not a person's identity. This is a local review aid. Anyone with the evidence files can look up the wording. It provides no access control or authentication.
