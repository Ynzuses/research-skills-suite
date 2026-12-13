# v1.2.0 — Research Skills Suite

This minor release adds a reference existence check to the literature-review member, plus guidance for assigning review stages to cheaper models and recording what each stage costs. The review-bundle schema, the validator and every existing CLI are unchanged.

## What changed

- **Reference existence check.** `evidence-traceable-literature-review` ships `scripts/check_citations.py`, which uses only the Python standard library. It checks each entry of a reference table or BibTeX file against Crossref, and optionally OpenAlex: by DOI when there is one, otherwise by title with a year filter. It reports whether the DOI resolves to a record whose title and year agree. It also finds the record by title when the DOI is wrong or missing, and flags a DOI that belongs to a different work, a year that disagrees, or a cited preprint that has a published version. A new Skill step runs the check before a bibliography circulates. An entry that is not found is reported as "not found in" the registries queried, never as nonexistent or fabricated. Without a network, every entry is reported as unverified rather than judged from memory.
- **What the check sends.** Only a DOI, or a title with its year, leaves the machine. Entries marked private and BibTeX `@unpublished` entries are skipped. A contact address is added only when you supply one with `--mailto`. `--dry-run` lists the exact requests first, and `--request-log` keeps a record of every request.
- **Details compared locally.** When a reference gives its first author, journal, volume or pages, the script compares them on your machine with the record that came back, so they are never sent. It accepts abbreviated journal names and either name order. Any disagreement is listed with both values, and a record that otherwise matches is reported as `metadata_mismatch`.
- **What the check does not cover.** A `verified` status means the record exists and the compared details agree. It does not mean the source supports the sentence that cites it.
- **No account or payment.** Crossref needs no sign-up or key. OpenAlex is optional and is used without a key, within its free daily allowance for keyless use.
- **Stage delegation and cost records.** Execution work such as screening and extraction can go to a lower model tier after a small calibration sample is checked against the session model. Judgment, adjudication and final wording stay with the session model, and deterministic steps use scripts. A new `stage-usage.tsv` template records each stage's executor, model, item count, tokens and time.
- **Final prose cleanup.** `scientific-writing-and-revision` can hand finished prose to `prose-humanizer`, a member of [Voice-Preserving Writing v1.1.0](https://github.com/Ynzuses/voice-preserving-writing/releases/tag/v1.1.0), for a last pass on AI-associated phrasing. That route is optional and needs that group installed.
- **Navigation.** The family tables in README.md and MIGRATION.md now link each group's current release.
- **Reports that open with gaps.** The README recommends also installing `manage-workspace-memory` from the [Workspace and Git group](https://github.com/Ynzuses/workspace-skills-suite), whichever members you use; it has the agent open each final report with missing files, skipped checks and decisions you need to make. The [installation guide](INSTALL.md#optional-a-reporting-rule-for-every-task) shows how to add the same rule to your agent's user-level instructions.

## Install or update

```sh
npx skills@1.7.4 add https://github.com/Ynzuses/research-skills-suite/tree/v1.2.0 --skill "*" --agent codex
npx skills@1.7.4 add https://github.com/Ynzuses/research-skills-suite/tree/v1.2.0 --skill "*" --agent claude-code
```

Project scope is the default. Choose a member with `--skill <name>`, add `--global` for user scope, or add `--copy` if links are unavailable. See [INSTALL.md](INSTALL.md) for prerequisites, destinations, dependencies, updates and removal. Replace complete member directories when updating; existing review bundles validate as before.

## Compatibility and validation

The change is a compatible addition. The regression suite now has 90 tests, 16 of them for the new script against a simulated registry. Before release, the new literature-review member was compared blind with v1.1.0 on six small synthetic cases. Neither version made a false accusation or leaked a private entry, and both found every planted error. The new plans met all six fixed requirements against four for v1.1.0. The new version used about 14% fewer tokens on the reference-checking cases. These were single runs on one host and one model; [VALIDATION.md](VALIDATION.md) gives the setup and its limits. See also [STABILITY.md](STABILITY.md), [PRIVACY.md](PRIVACY.md) and [CHANGELOG.md](CHANGELOG.md).

## Downloads and support

Assets: `research-skills-suite-1.2.0.zip` and `research-skills-suite-1.2.0.zip.sha256`. Verify the ZIP's SHA-256 before extraction; it includes `SHA256SUMS` and `RELEASE_MANIFEST.json`. GitHub's automatic Source code archives have different packaging bytes.

Copyright 2026 Ynzuses. [Apache-2.0](LICENSE); retained terms in [NOTICE](NOTICE). See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) for reproducible feedback and private security reporting.
