# Privacy Policy

Last updated: 2026-12-13

## Scope

This policy covers Research Skills Suite as distributed from its official repository and any separately published derived package. The suite contains agent instructions, templates, and local standard-library validation tools. It does not operate an account service, hosted API, analytics endpoint, advertising system, or telemetry collector.

## Data Handling

The suite itself does not intentionally transmit prompts, files, research data, credentials, or validation results to the maintainer. Its bundled Python tools operate on paths selected by the user or host agent and validate or transform local project artifacts within the permissions granted by the host environment.

One bundled tool contacts network services. When the user or agent runs `evidence-traceable-literature-review/scripts/check_citations.py`, it sends each reference's DOI, or its title with the year as a filter, to the Crossref REST API and, if selected, to the OpenAlex API. It sends no authors, journals, notes, abstracts or full text; those details are compared on the local machine. It adds a contact address only when one is supplied with `--mailto`. Neither service requires an account or payment for this use. Entries marked private and BibTeX `@unpublished` entries are skipped and never sent. `--dry-run` lists the exact requests without sending them, and `--request-log` records every request made. Crossref and OpenAlex process those requests under their own terms.

The agent host (for example Codex or Claude Code), an installed connector, an external search or database tool, a cloud storage service, a model from another provider used as an independent reviewer, or another capability composed with these Skills may process data under its own privacy terms. `research-review-panel` applies the workspace's privacy rule before any part of an artifact is sent to an external reviewer and records what was sent and to which service. Research Skills Suite does not control those services. Users should review the active tool set, permissions, and project rules before providing sensitive, confidential, unpublished, personal, or regulated material.

The Skills instruct agents to keep secrets and reversible individual-level data out of prose memory and public examples, to preserve private/public boundaries, and to require explicit authority for publication, cloud synchronization, background monitoring, or writes outside the current scope. These instructions reduce risk but do not replace the host product's sandbox, approval controls, or the user's access-control obligations.

## Public Reports

Support requests and public issue reports are visible to others. Do not include private research data, unpublished documents, credentials, personal paths, proprietary full texts, or identifiable participant records. Use a synthetic reproducer where possible. Report suspected security or privacy vulnerabilities through the private channel described in [SECURITY.md](SECURITY.md).

## Changes and Contact

Material policy changes will be recorded in the repository history and release notes. Use the support route identified in [SUPPORT.md](SUPPORT.md) for privacy questions that do not contain sensitive information.
