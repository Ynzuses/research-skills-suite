# v1.2.1 — Research Skills Suite

This patch revises how `scientific-writing-and-revision` drafts and checks research explanations, especially literature shares and explainers for new group members. It changes instructions and references only. Every script, template, schema and CLI is unchanged.

## What changed

- **A second reading while drafting.** For a key count, selection, decision or causal step, the writer tries one plausible second reading, using only what the reader has seen so far. When that reading would count different cases or explain the outcome differently, the draft states the missing fact at first use: which list a count starts from, the unit, and the order of selecting and checking. A new table in the language reference lists the question to try for counts, selections, causes, comparisons and conclusions. It warns that familiar words such as "original" or "remaining" often hide the list being counted.
- **Literature shares for a research group.** A new document type keeps the paper as the subject: its data and design, the results that matter with their conditions, the points the group can use directly, and a short part on further implications marked for later discussion. Changes to the group's own design belong in a separate discussion.
- **How far a paper is from your study.** Before writing what a paper means for the reader's own study, the writer checks where the paper's mechanism occurs in that study's workflow, how many steps the writer must supply, and what would change. A result whose mechanism the study does not use becomes one sentence of side evidence.
- **Explainers for a new reader.** A new section covers choosing what this round must explain, naming compared methods by what they observe rather than by color, and making every percentage recomputable from the text.
- **Concessions in one sentence.** A concession and its rebuttal are written as one sentence, not stitched together across several with "however" and "that is."
- **After compressing or deleting.** When prose becomes a table or short answer, the converted text must still answer the question the prose answered. After a paragraph is deleted, the writer checks enumerations, definitions and back-references. When the user reverts an edit, the same change is not proposed again.
- **Triggering.** The member description now names literature shares and method explainers for a research group. Two golden prompts cover them.
- **Navigation.** The family tables link [Voice-Preserving Writing v1.1.1](https://github.com/Ynzuses/voice-preserving-writing/releases/tag/v1.1.1).

The other four members change only their version line.

## Install or update

```sh
npx skills@1.7.4 add https://github.com/Ynzuses/research-skills-suite/tree/v1.2.1 --skill "*" --agent codex
npx skills@1.7.4 add https://github.com/Ynzuses/research-skills-suite/tree/v1.2.1 --skill "*" --agent claude-code
```

Project scope is the default. Choose a member with `--skill <name>`, add `--global` for user scope, or add `--copy` if links are unavailable. See [INSTALL.md](INSTALL.md) for prerequisites, destinations, dependencies, updates and removal. Replace complete member directories when updating; existing review bundles and revision-state files validate as before.

## Compatibility and validation

This is a compatible patch. The regression suite and official Skill validation were re-run on the source and on an independent candidate copy. The revised member was tried once on each of two synthetic tasks, a literature share and a newcomer explainer, and scored against criteria written before the runs. It met 9 of 10 criteria. The miss, which concerned saying what a tested method had already seen, and one minor issue led to two added sentences, which were not re-run. There was no comparison with v1.2.0, so these runs do not show that the new version is better. [VALIDATION.md](VALIDATION.md) gives the details and limits. See also [STABILITY.md](STABILITY.md) and [CHANGELOG.md](CHANGELOG.md).

## Downloads and support

Assets: `research-skills-suite-1.2.1.zip` and `research-skills-suite-1.2.1.zip.sha256`. Verify the ZIP's SHA-256 before extraction; it includes `SHA256SUMS` and `RELEASE_MANIFEST.json`. GitHub's automatic Source code archives have different packaging bytes.

Copyright 2026 Ynzuses. [Apache-2.0](LICENSE); retained terms in [NOTICE](NOTICE). See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) for reproducible feedback and private security reporting.
