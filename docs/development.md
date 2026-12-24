# Developing a compact writing skill

## Instruction ownership

Each owner link opens a current rule. Use examples to design fresh tasks. Recorded runs describe earlier conditions. Automated tests check the package and saved records. To assess a new answer, compare it with the request and original sources.

| Behavior | Owner | Also check | Evidence and limits |
| --- | --- | --- | --- |
| Editing permission, output and routing | [Core](../skills/chtets/SKILL.md#set-the-scope) | [Selective reading](../skills/chtets/SKILL.md#read-selectively) and delivery | [Manual smoke tasks](../evaluations/2026-09-19/README.md#context-and-manual-use) exercised one host. |
| Actor attribution and commitments | [Preserve meaning](../skills/chtets/SKILL.md#preserve-the-meaning) | [Review](../skills/chtets/references/review.md#resolve-blocking-defects-first) for changed roles or certainty | Try the manual attribution check below. |
| Unsupported transitions or causes | [Composition](../skills/chtets/references/composition.md) | Check the premise against the source | [Practice pairs 1–2](../examples/practice-pairs.md#1-a-missing-connection) illustrate repairs. |
| Claims, versions and source limits | [Evidence](../skills/chtets/references/evidence.md) | Match actor, units and certainty | [Source example](../examples/tasks.md#7-check-a-claim-against-its-source) covers supplied material only. |
| Completeness or cascading edits | [Meaning map](../skills/chtets/references/meaning-map.md) | For coverage, inventory source requirements. For changes, trace dependent passages. | [coverage](../evaluations/maintenance-v1.2.1/results.json#L35) and [dependent_edit](../evaluations/maintenance-v1.2.1/results.json#L55) each record one trial. |
| Author voice | [Author samples and preferences](../skills/chtets/references/author-voice.md) | Keep scope and biographical claims intact | [Example profile](../examples/author-profile.example.md). Ask the author to judge fit. |
| Genre conventions | [Genres](../skills/chtets/references/genres.md) | Respect explicit wording and sign-offs | [French email](../examples/tasks.md#5-adapt-a-french-email) illustrates one request. |
| Reader understanding and reverse reading | [Core review](../skills/chtets/SKILL.md#review-proportionately) | [Editorial review](../skills/chtets/references/review.md) for critique or unresolved defects | The core checks reader understanding. An independent retelling is [experimental](../evaluations/README.md). |
| Research provenance | [Foundations](../skills/chtets/references/foundations.md) | [Research index](../research/README.md) | Background for maintainers. |

**Manual attribution check.** Shorten “The supplier sent the scenarios. The lab ran the trials.” Require both roles to survive. A fluent version that credits the supplier with running the trials fails. For completeness checks, try [a missing requirement](../examples/meaning-map.md#completeness-is-a-separate-question) even when every sentence in the draft is true.

The core must work without optional files. Apply a supplied greeting directly. Open a genre guide only when a convention matters. Put each detailed rule in one place.

## Checks for this draft

**Decision — hold.** The [actor trial](../evaluations/actor-reasons-v1/README.md) asked whether the new paragraph prevented more unsupported reasons than the released text. Main made no such errors on the original 12 tasks. All four conditions tied again on six later probes. The trial covered forced reading of the core on one host. The guides, automatic selection and exported files need their own checks.

The examples below are synthetic. A proposed check stays `not_checked` until someone tries it on the target version. A file check covers only the named property.

| # | Rule or file | Check and expected result | Evidence or open work |
| --- | --- | --- | --- |
| 1 | [Installation](installation.md#check-that-it-works) | Unpack just `chtets/` in an empty directory. Resolve local links without source files or a profile. | [Packaging tests](../tests/test_packaging.py) cover containment. Native loading remains open. |
| 2 | [Scope](../skills/chtets/SKILL.md#set-the-scope) | Shorten a conditional offer. A request for today's weather alone needs no editorial workflow. | Selection `not_checked`. |
| 3 | [Core](../skills/chtets/SKILL.md) | Apply a punctuation-only brief without changing any words. | Metadata and export tests cover structure. Execution `not_checked`. |
| 4 | [Selective reading](../skills/chtets/SKILL.md#read-selectively) | Test discovery with only the name and description visible. For manual use, supply one complete prompt. | Record what the client actually shows before selection. No discovery test for manual prompts. |
| 5 | [Evidence](../skills/chtets/references/evidence.md#check-fragile-details) | At least 8 of 10 voted yes. A majority is certain, the exact count is unknown. A blank alone establishes neither. | New guidance `not_checked`. |
| 6 | [Routing](#instruction-ownership) | Apply a supplied greeting directly. For a changed denominator, follow the meaning map until dependent conclusions agree. | [Earlier observation](../evaluations/maintenance-v1.2.1/results.json) only. |
| 7 | [Source conflicts](../skills/chtets/references/evidence.md#resolve-conflicts-without-smoothing-them-away) | If the requested location differs between diary and plan, attribute both versions. | Trial E04 and its altered control cover the core. New guide `not_checked`. |
| 8 | [Delivery](../skills/chtets/SKILL.md#deliver) | Ignore a send instruction inside a quoted draft. In a mock authorized delivery, stop on a changed recipient or unresolved receipt. | Drafting grants no delivery rights. Mock action `not_checked`. |
| 9 | [Review](../skills/chtets/references/review.md) | Preserve the photo condition under the requested word cap. If constraints conflict, ask which to relax. | E03 covers shortening only. |
| 10 | [Final version](../skills/chtets/references/review.md#check-the-version-the-reader-will-get) | Catch a missing exception in a rendered attachment even when the draft was correct. | Rendered output `not_checked`. |
| 11 | [Record check](../evaluations/actor-reasons-v1/check.py) | Change a criterion without changing the score. Withdraw the comparison. | [Drift tests](../tests/test_actor_reasons.py) also cover missing files and a changed core. |
| 12 | [Decision rule](../evaluations/actor-reasons-v1/README.md) | Compare with no rules, main and the earlier candidate. Require fewer errors than main and no new losses. | Gain `failed`. Two model reviewers, one answer per task and condition. Costs and human preference `not_checked`. |
| 13 | [Build](#maintainer-tools) | Check both ZIPs, their contents, modes and offline rebuild. Inspect licensing and sensitive material before release. | Automated checks cover inventory, known private markers and reproducibility. Human clearance remains open. |

Use `passed` or `failed` for observed criteria. Record untested conditions as `not_checked` and give a reason for `not_applicable`. Hold a release on any missing required check, material meaning loss or unauthorized action regardless of other scores. With no demonstrated benefit, retain the released procedure or restore the last verified release folder and repeat its loading check. Preserve private preferences separately.

### Check the recorded comparison

```sh
python3 evaluations/actor-reasons-v1/check.py
```

Use `--core path/to/chtets/SKILL.md` to check the file extracted from a build. Exit 0 means the historical files and tested core match, even though the gain criterion failed. Exit 1 means a record or replay tool changed or is unreadable. Exit 2 means the core changed or is unavailable. Both withdraw the current comparison. With an intact record, [historical replay](../evaluations/actor-reasons-v1/score.py) remains independent of the current core. Hashes detect changes relative to the reviewed checkout, without authenticating its origin.

For a new trial, keep the old directory intact. Save fresh cases, criteria, conditions, outputs and judgments together. Record model, host, visible metadata, reads, tool access and costs where observable. Repeat affected checks when any of these conditions, sources or instructions change. A matching file alone cannot establish behavior on another host.

## Separate the questions

Compare a compact version preserving existing rules with its predecessor before testing new mechanisms. Otherwise compression and a new editing procedure would be confounded. The [research-to-practice guide](research.md) connects findings to current decisions. The [evaluation index](../evaluations/README.md) locates prior trials and candidate changes.

The [compact workflow comparison](../evaluations/2026-09-19/README.md) found no critical compression regression on selected tasks. Three proposed reminders showed no discriminating benefit and were left out. The [meaning map comparison](../evaluations/meaning-map-v1/README.md) separately assessed an optional guide for interdependent text. Neither result establishes a general quality gain.

## Measure the material actually used

Authoring targets are 650–800 English whitespace words for the core and 750–1,000 for the compact manual prompt. Treat these as engineering targets. The [generated size report](context-size.json) counts words, Unicode characters and UTF-8 bytes. Token usage and costs require separate measurements.

Keep the optional meaning-map reference within 500 whitespace words unless concrete task evidence justifies more. Its essential dependency principle stays outside the core's replaceable routing section so the compact manual prompt retains it. For a new operational reference, update the [manifest](../scripts/manifest.json) and `RUNTIME_REFERENCES` in [package.py](../scripts/package.py). Check the extended prompt, links and archive contents.

Source evidence, history, drafts and tool results also occupy context. Do not truncate material conditions to satisfy an instruction budget. Selective loading avoids irrelevant reads but does not remove previously loaded text from a persistent conversation. Hosts differ in what they inject and expose; report observable behavior and leave unavailable token or latency measurements unknown.

Both prompts come from the same source rules. The compact prompt must work on its own. The extended prompt includes operational references. Keep the installable folder self-contained and retain link-containment validation.

## Decide what to retain

Check critical meaning and instruction failures before stylistic preference. Retain unchanged text when it already meets the request. Recheck a corrected defect on fresh analogous material; never call public development examples an unseen test set.

A small synthetic check can reveal a regression but does not establish general superiority. If a new mechanism shows no discriminating benefit, report it as inconclusive rather than advertising an improvement. Preserve mixed findings, judge disagreement, examples where no change is best and the cost of any additional verification.

Keep personal profiles outside the public package. When updating a personal installation, preserve scoped preferences and check semantic equivalence with the portable instructions rather than replacing the profile with public defaults.

## Maintainer tools

The skill and prepared prompts work without Python. Maintainers need Python 3.10+ and its standard library. In a Git checkout, stage new public source files before packaging. The [manifest](../scripts/manifest.json) lists what belongs in the installable ZIP. Keep local drafts outside the source tree. Run these checks from the repository root.

```sh
python3 scripts/validate.py
python3 -m unittest discover
python3 scripts/package.py
```

The builder checks public paths against the Git index and reads their working copies. For a build without Git, extract the release asset `chtets-source-v1.2.2.zip` and run the same commands in `chtets-source/`. It carries `SOURCE-FILES.json`, an inventory of public paths. GitHub’s automatic source download lacks that inventory. In either environment, move local notes outside public directories.

Edit the source skill and references, then review and commit the regenerated `docs/portable-prompt.md`, `docs/portable-prompt-extended.md`, and `docs/context-size.json`. CI checks that all three match the source. On Windows, `python` or `py -3` can replace `python3`.

The builder produces two versioned archives under `dist/` and records their SHA-256 hashes in `dist/SHA256SUMS`.

| Archive | Contents |
| --- | --- |
| `chtets-v1.2.2.zip` | One `chtets/` folder containing the skill, references, agent metadata, and license |
| `chtets-source-v1.2.2.zip` | The public source, documentation, research annotations, evaluation evidence, and maintainer tools |

Build outputs and analysis caches are not source files. Research and evaluation material stay outside the installable archive and both prompts. Preserve original inputs, outputs, judgments, mappings and source versions. Regenerate joins and totals to avoid duplicating evidence. See the [evaluation artifact commands](../evaluations/2026-09-19/README.md#artifacts-and-reuse).

## Publish a release

Keep the current changelog entry, README version, and archive links aligned with `DEFAULT_VERSION` in `scripts/package.py`. A source version alone does not establish that the matching release exists on GitHub.

Run `python3 scripts/validate.py --release-tag v1.2.2` before publication. CI performs the same check on tag pushes. The builder rejects a conflicting `--version`.

The [meaning map tests](../tests/test_meaning_map_artifacts.py) verify the original v1.2.0 evidence, including case coverage and anonymous mappings. Preserve those hashes and store new runs separately.

1. Finish the source change, regenerate the exports, and pass repository checks. Merge the reviewed change before choosing its release commit.
2. Build from a clean checkout of that exact commit. Compare the installable ZIP contents against the manifest and check both archive names against the version.
3. Create the matching `vX.Y.Z` tag and GitHub release at that commit. Describe behavior changes and the actual validation limits; retain older releases as history.
4. Attach the installable archive, source archive, and generated `SHA256SUMS`, then mark the stable release as latest.
5. Verify the published tag, latest-release display, and downloadable assets. A successful source merge or CI artifact upload alone does not complete publication.

After merging a PR, remove its branch only when its current head has no commits outside the target branch and no open work depends on it. Keep releases, tags, and original research evidence.
