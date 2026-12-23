# Verification scope for 1.2.1

## Writing patch 1.2.1

Version 1.2.1 changes the instructions, references and description of `scientific-writing-and-revision`, adds two golden prompts, and updates release documentation and version metadata. Scripts, templates and schemas are byte-identical to 1.2.0, including `check_citations.py`, which still reports its own version as 1.2.0. The regression suite and official Skill validation for all five members were re-run on the source and on an independent candidate copy.

The revised member was tried once on each of two synthetic tasks, in Chinese, in fresh subagents on one host and one model. The subagents saw only the task and the Skill files; the scoring criteria were written before the runs and were not shown to them.

- A literature share for a research group about a paper with two test designs, one matching the group's planned simulation, plus one result whose mechanism the group's metric does not use. The draft kept the paper as its subject, presented the matching test as the direct comparison, reduced the unrelated result to side evidence, named the remaining statistic as a possible additional analysis, and invented no numbers. It missed one criterion. It described a test that removes each item only at test time without noting that the item had already been used when earlier records were built. A sentence about what a tested method had already seen was then added to the literature-share section.
- A newcomer explainer with a small table for two percentages and a merge rule. The draft gave each percentage its starting list and unit, said which other division answers a different question, named the two methods by what they observe rather than by color, applied the merge order correctly, and stated that the merged accuracy cannot be derived. It met every criterion, but it printed the writer's own goal statement as its first line. The section now says that this statement is for the writer only.

In total, 9 of 10 criteria were met. The two added sentences were not re-run. The runs were not compared with 1.2.0, so they do not show that the revision improves on it. They show only that the revised instructions led to drafts without empty significance claims, invented numbers or a confused denominator on these two tasks.

The grouping preparation checks exact membership and unique ownership, stable metadata, official Skill frontmatter, UI invocation fields, Python syntax, local Markdown links, selected private-path/credential patterns and retained licenses. Maintainer checks bind each independently copied candidate, its SHA256SUMS and ZIP member bytes to the reviewed source inventory. Historical candidate files remain unchanged; derived selection indexes can point to the new candidate.

Available synthetic regressions are run against both source and an independent candidate copy. Environment-dependent skips are reported separately. The exact run counts and artifact identities are maintained with this release preparation; no historical total is presented as the count for this reorganized group.

Full clean-session implicit activation, cross-discipline behavioral evaluation and real long-context recovery were not rerun for this group. The recorded scoring regressions use synthetic transcripts and test the scorer, not future model behavior.

Version 1.0.0 identifies the chosen first stable public contract. It does not turn a structural pass or a limited synthetic check into universal behavioral, scientific, visual, legal or security proof. GitHub creation, push, tag and Release are separate from local candidate preparation. No plugin marketplace or other distribution platform was submitted during this grouping work.

## Historical verification context

The following pre-stable record, where present, describes its own dated artifacts and environment. It is provenance and limitation context rather than proof of this stable candidate's identity.

## Current source regression result

The 1.2.0 source runs 90 synthetic regression tests: 87 passed, 3 environment-dependent skips, no failures, with the validator, exporter and release-check runner expecting five members. Sixteen of them test the reference check against a simulated registry and make no network requests. Official Skill quick validation passes for all five members. Candidate copies are independently checked and exercised before release preparation is closed; these counts do not represent independent model behavior.

## Navigation patch

Version 1.0.1 changes documentation, distribution metadata and fixed installation links. Runtime scripts and tests are byte-identical to v1.0.0, so its dated regression results remain applicable to those files; they are not described as newly rerun here. The legacy mapping is checked against the actual v0.6.0 Git tree. The new candidate, official member frontmatter, English documentation, linked current releases and an isolated fixed-tag installation are checked separately. A migration annotation on the old release page preserves its original notes verbatim and changes no tagged/package bytes.

## Independence additions

Version 1.1.0 adds the `research-review-panel` member and changes instructions, references, release documentation and version metadata of `evidence-traceable-literature-review`. The other earlier members' runtime scripts, templates and the review-bundle schema are byte-identical to v1.0.1. The suite validator, exporter and release-check runner now declare five members, with six new golden prompts covering every activation class of the new member; the source and an independent candidate copy were re-run with the regression suite and official Skill validation. The new member passed structural and frontmatter checks only: no evaluation has measured whether a panel improves review quality, and its design sources (listed in PROVENANCE.md) concern question-answering and coding benchmarks rather than research review. The independent screening and verification passes are methods for the agent to follow; no test here measures their effect on recall, citation accuracy or agreement between reviewers, and none is claimed. Whether a second reviewer is independent in practice depends on the models and tools the receiving host provides.

## Reference check and stage guidance

Version 1.2.0 adds `check_citations.py`, a Skill step that runs it, stage-delegation guidance with a `stage-usage.tsv` template, and an optional route from `scientific-writing-and-revision` to `prose-humanizer`. The bundle validator and its schema contract are unchanged; the schema reference gains a section on optional records kept outside the validator. The other three members change only their version.

The script was tested offline against a simulated registry and run against the live Crossref API on the synthetic cases below, where each planted error received the expected status.

Before release, the 1.2.0 literature-review member was compared with the 1.1.0 member in a blind evaluation with one host and one model. There were six cases:

- three reference lists with planted errors: a numbered list with DOIs, a list without DOIs, and a BibTeX file that includes an unpublished entry marked private;
- one reference check with no network allowed;
- two requests for an execution plan for a larger review.

Two reference lists and one plan request were used during development; the other three cases were held out. Each case ran once per version in a fresh subagent. Separate graders saw only anonymized outputs and scored them against an answer key and criteria fixed before the runs.

- Neither version reported a correct reference as wrong, called an entry it could not find nonexistent or fabricated, offered a correction that disagreed with Crossref, or sent the private entry to any service.
- Both versions found all 10 planted problems, 7 in development cases and 3 in the held-out case.
- Both 1.2.0 plans met all six fixed requirements: lower-tier execution, judgment kept with the session model, independent passes, per-stage token records, a deterministic existence check, and queries limited to bibliographic fields. Both 1.1.0 plans met four; they lacked the existence check and the field limit.
- On the three reference lists, 1.2.0 runs used on average 14% fewer tokens than 1.1.0 runs (about 89,000 against 104,000 per run).

These are single runs of small synthetic cases built by the maintainer, on one host and one model. They do not establish behavior on other hosts, models, disciplines or languages. In one case, 1.1.0 found that a fabricated entry's volume and article number belonged to unrelated papers, and 1.2.0 did not report this.

The comparison of first author, journal, volume and pages was added after this evaluation, in answer to a gap it found. It was checked with offline tests and one live Crossref run on the same three reference lists. Every correct entry agreed on all four details, and the planted author error was reported. The behavioral comparison above was not repeated. Registries miss books, theses, reports, some regional journals and very recent items, so "not found" does not show that a work does not exist.
