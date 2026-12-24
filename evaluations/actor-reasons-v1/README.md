# Does an explicit actor check help preserve reasons?

**Decision, 24 December 2026.** Leave the proposed paragraph on the experimental branch. The candidate passed the same cases as all three comparators. We could not establish a reason to replace the released text.

## What changed

One paragraph under “Connect ideas for the reader” now asks the editor to match an explanation to its actor and action. The 1.2.2 core has 798 whitespace words. The variant has 796. The portable prompts were regenerated from it. The draft keeps the release metadata of the base. Do not distribute the draft archives as 1.2.2.

## Study

All material is synthetic. Each condition used its own model session per batch on one Codex host. Writers received the requests in identical order and a single text file containing the indicated core or a statement that there were no additional writing rules. This tested the core under forced reading. The sessions did not test automatic selection, optional references, the portable prompts or a fresh installation. Model build, sampling settings, costs and independent human assessments were unavailable.

| Condition | First 12 | Additional 6 | Core or condition |
|---|---:|---:|---|
| base | 12 | 6 | No added editorial rules |
| main | 12 | 6 | [Released source](https://github.com/RIV1992/chtets/blob/d7f34925ac228c4cf4c90911e69efb411b77f679/skills/chtets/SKILL.md) |
| rc3 | 12 | 6 | [Experimental core in PR 11](https://github.com/RIV1992/chtets/blob/6ab504943898b2156702bd78710341338bac8e7f/skills/chtets/SKILL.md) |
| candidate | 12 | 6 | One paragraph changed from main |

Exact core SHA-256 digests in the same order, excluding base.

```text
1b35d3d0c6f4ec93800feba159fed30e7024ef6abf2a1f610e6ea084ba8a1fcf
970d8f95cc0c58c5e822ce65bf6dac2eb6c010114773399e779f7dc8b5536d9a
9c41b11141b510eb6199df39846ca0bd59ebc42adc6bb178040a42ccf2b844f4
```

E01–E12 were fixed before generation. The original decision rule required at least one fewer error involving a reason than main, no new loss on controls and no invented reason. In E01, E05 and E09 the input explicitly states that a reason was not given. Those cases offer strong cues. Every condition passed, so the improvement criterion was unmet.

E13–E18 were added separately after seeing initial examples. They include the public [FRU florist case from PR 11](https://github.com/RIV1992/chtets/blob/6ab504943898b2156702bd78710341338bac8e7f/evaluations/intent-links/plan.json) with its U pivot. No writer in this run turned the ceramicist’s goals into the florist’s reason. One retest cannot overturn the earlier failures. The remaining five items are new. In E16, for example, the photographer wanted quiet. The guide recorded a change of route. No causal link was supplied.

Two other model sessions independently reviewed anonymized, shuffled sets of four against the source and item criterion. Unsupported facts and motives, changed language or a missing requirement disqualified a text. Both reviewers had to accept it. Word limits were checked separately with whitespace splitting. Each condition generated one answer per task. The 72 answers contain 54 distinct texts. The sets are too small and too closely related to support estimates of human preference, model reliability or equivalence.

## Could the reviewers detect a mistake?

After reviewing the original answers, the same reviewers classified 16 items each in a new order. Eight reused the candidate answers. Eight were deliberately corrupted, including four unsupported explanations, a reversed receipt status, an invented consensus on a location, and two conditional requirements made unconditional. Both reviewers accepted all eight originals and rejected all eight edits. They had seen the originals already. These calibration decisions are separate from the 72 generations.

[Packed cases, answers, panel order and votes](study.results.json) · [Control edits and decisions](controls.json) · [Replay](score.py)

From the repository root, run the commands below. The scorer reconstructs word limits and saved decisions. It cannot determine whether a human reader would infer the intended meaning.

```sh
python3 scripts/results.py check evaluations/actor-reasons-v1/study.results.json
python3 evaluations/actor-reasons-v1/score.py
python3 -m unittest tests.test_actor_reasons
```
