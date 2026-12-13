# Research Skills Suite

Traceable literature evidence, scientific arguments, reproducible computation, independent multi-reviewer challenge and coordinated research revisions across disciplines.

For researchers who need traceable literature evidence, evidence-calibrated scientific arguments, reproducible computation, a pre-submission stress test by independent reviewers, or coordinated revisions across linked research outputs. Select a specialist for an ordinary single task; use lifecycle coordination when several artifacts must move together.

Suite version: `1.2.0`.

## Project history and current groups

The former all-in-one [v0.6.0 release](https://github.com/Ynzuses/research-skills-suite/releases/tag/v0.6.0) is an earlier version of this project in this same repository's history. Its eight Skills now have four successor groups; the wider family also includes additional writing, Office, Git and resume methods.

| Group | Use it for | Skills | Current release |
| --- | --- | ---: | --- |
| [Research](https://github.com/Ynzuses/research-skills-suite) | Literature evidence, scientific writing, reproducible computation, independent review and research coordination | 5 | [v1.2.0](https://github.com/Ynzuses/research-skills-suite/releases/tag/v1.2.0) |
| [Genomics](https://github.com/Ynzuses/genomics-skills-suite) | Genomics study design and genotype-imputation benchmarking | 2 | [v1.0.2](https://github.com/Ynzuses/genomics-skills-suite/releases/tag/v1.0.2) |
| [Workspace and Git](https://github.com/Ynzuses/workspace-skills-suite) | Project memory, authority, handoffs and consent-based Git closeout | 2 | [v1.1.1](https://github.com/Ynzuses/workspace-skills-suite/releases/tag/v1.1.1) |
| [Documents and Office](https://github.com/Ynzuses/office-authoring-suite) | Word, PowerPoint, Excel and preservation-sensitive document delivery | 4 | [v1.0.2](https://github.com/Ynzuses/office-authoring-suite/releases/tag/v1.0.2) |
| [Voice-preserving writing](https://github.com/Ynzuses/voice-preserving-writing) | Drafting, revision and translation grounded in the writer's own material, and a final cleanup of AI-associated phrasing | 2 | [v1.1.0](https://github.com/Ynzuses/voice-preserving-writing/releases/tag/v1.1.0) |
| [Resumes and CVs](https://github.com/Ynzuses/targeted-resume) | Evidence-based company applications and academic CVs | 1 | [v1.0.2](https://github.com/Ynzuses/targeted-resume/releases/tag/v1.0.2) |

Choose groups by task. This repository installs the five Research members below; the table is navigation across the family, not a combined installation. See [MIGRATION.md](MIGRATION.md) for every former v0.6.0 member's current home, pinned installation links and the additional groups. The legacy tag and downloadable source remain available for reproducibility.

## Included Skills

| Skill | Purpose |
| --- | --- |
| [evidence-traceable-literature-review](evidence-traceable-literature-review/SKILL.md) | Reproducible search and screening, primary-source verification, contrary evidence, claim-level citation closure and a registry check that every reference exists. |
| [scientific-writing-and-revision](scientific-writing-and-revision/SKILL.md) | Scientific reasoning, evidence-calibrated claims, feedback adjudication and consistency across long and short forms. |
| [reproducible-computational-research](reproducible-computational-research/SKILL.md) | Local/HPC provenance, environments, checkpoints, reruns and explicit missing, failed and verified-zero states. |
| [research-review-panel](research-review-panel/SKILL.md) | Challenge a manuscript, review, analysis plan, method decision, scientific code or figure with independent, differing reviewers, then settle each finding against the evidence rather than by vote. New in 1.1.0. |
| [rigorous-research-workflow](rigorous-research-workflow/SKILL.md) | Coordinate upstream invalidation and lifecycle transitions across linked research artifacts; ordinary single tasks use their specialists. |

## Install with skills.sh

Run this from the project where you want to use the group:

```sh
npx skills@1.7.4 add https://github.com/Ynzuses/research-skills-suite/tree/v1.2.0 --skill "*" --agent codex
npx skills@1.7.4 add https://github.com/Ynzuses/research-skills-suite/tree/v1.2.0 --skill "*" --agent claude-code
```

Each line selects every member for one agent (Codex or Claude Code) and defaults to the current project. Add `--list` to inspect available members or `--global` for user-wide installation. Use `--skill <skill-name>` to select one member, or choose another supported target such as `--agent claude-code`. Keep the first installation interactive so you can review its destination. Use `--copy` if symbolic links are unavailable.

See **[INSTALL.md](INSTALL.md)** for prerequisites, pinned versions, individual installation, discovery paths, dependencies, updates, and removal. Verify discovery and an actual invocation in the target agent after installing the files.

## Example requests

> Use $evidence-traceable-literature-review to build a reproducible search, screening record, and claim-to-source matrix for my research question, including contrary evidence.

> Use $reproducible-computational-research to audit this workflow's environment, input provenance, checkpoints, and missing or failed results.

> Use $research-review-panel to stress-test this analysis plan with independent reviewers before we lock the data split, and settle each finding against the plan and the data.

These are requests to an agent. Codex supports explicit `$skill-name` invocation; Claude Code invokes a Skill by name through its Skill tool or `/skill-name`; other agents use their own invocation interface.

## Requirements and scope

Bundled validators use Python 3.10+ and the standard library. The reference check (`check_citations.py`) is the only bundled tool that contacts a network service: when run, it sends a DOI, or a title with its year, to Crossref and optionally OpenAlex, and nothing for entries marked private. Live search, full-text access, statistical computation, HPC scheduling, and document rendering require separately available tools. Loading these workflows does not require installing another group.

Contract checks do not establish scientific validity, evidence strength, or successful reproduction. Verify each research result against its actual inputs and final artifacts.

Whichever members you use, consider also installing `manage-workspace-memory` from the [Workspace and Git group](https://github.com/Ynzuses/workspace-skills-suite). It keeps project state across sessions and has the agent open each final report with what is still open, such as missing files, skipped checks and decisions you need to make. It is optional; this group's Skills work without it. To get the same reporting in every task, see [the reporting rule in INSTALL.md](INSTALL.md#optional-a-reporting-rule-for-every-task).

## Versions, support, and license

`1.0.0` is this group's first stable contract. Read [MIGRATION.md](MIGRATION.md) before replacing an older installation and [RELEASE_NOTES.md](RELEASE_NOTES.md) for this release. Compatibility and verification limits are documented in [STABILITY.md](STABILITY.md) and [VALIDATION.md](VALIDATION.md).

The family navigation above links each group's maintained repository and release. When reporting a problem, include agent/CLI versions, reproducible steps, errors, and a synthetic example. Remove credentials, personal data, and unpublished material.

Copyright 2026 Ynzuses. [Apache-2.0](LICENSE). See [NOTICE](NOTICE) and [PROVENANCE.md](PROVENANCE.md) for attribution and retained component terms.

For proposed changes and reproducible reports, see [CONTRIBUTING.md](CONTRIBUTING.md).
