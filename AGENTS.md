Agent Guide --- Starisian Technologies Coding Standards
=====================================================

This repository is policy infrastructure. Its output is enforceable standards, tool configs, and reusable workflows that all product repositories implement.

**The one rule above all others:** the only repository that may be named in this repo is **`sparxstar-code-conformance` — itself**. Zero other product names, repo names, concept names, or anything trademarkable. If a rule only makes sense with another product's name attached, it belongs in that product's repo, not here. See `docs/standards-catalog.md`. **Exception: see OQ-007 in `QUESTIONS.md`** for the carve-out's exact scope and the locations it applies to.

Scope of work (owner instruction, 2026-11-25)
---------------------------------------------

Work only in this repository. If a task seems to need any other
repository, stop and ask the owner first. Bundle related changes
into as few PRs and CI runs as possible.

Do not push to a pull request just to re-run a check that is blocked by
something outside the code (budget, permissions, a missing review). Report
what blocks it and wait. (CI cost rules, owner instruction 2026-11-26; see
`REUSABLE-WORKFLOWS.md`.)

Pins (owner instruction 2026-11-28; `REUSABLE-WORKFLOWS.md` "Pin an exact
release tag"): our own reusable workflows are pinned to an immutable release
`@vX.Y.Z`, looked up, never written from memory. Third-party action SHAs and
their `# vX.Y.Z` comments change only through Dependabot's `github-actions`
updates; never look up, resolve or edit a SHA by hand.

Upgrading a product repository
------------------------------

If you were sent here from a product repository to move it to a new release,
follow `REUSABLE-WORKFLOWS.md`, "Upgrading a product repository to v4". Make the changes in
that repository, not here.

Repository role
---------------

This is the **HOW** for the organization: language-agnostic principles, per-language implementation rules, enforcement configs, reusable workflows, and the enforcement matrix.

The **WHY / WHAT** (architecture decisions, product specs) lives elsewhere --- in the ADR registry and the product-specs repo. This repo cites them by number, never restates.

Canonical documents
-------------------

-   `docs/standards-catalog.md` --- master catalog, read this first
-   `docs/standards-handbook.md` --- global principles
-   `docs/*-standard.md` --- per-language standards
-   `docs/enforcement-matrix.md` --- detailed enforcement mapping
-   `CI-Enforcement-Matrix.md` --- summary matrix
-   `.github/workflows/` --- reusable enforcement workflows

What you may do
---------------

-   Draft new standards citing ADR sources
-   Draft reusable workflows enforcing existing standards
-   Update tool configs to match updated standards
-   Update the enforcement matrix for new workflows
-   Update the catalog when standards are added
-   Fix inconsistencies between prose and configs

What you must NOT do
--------------------

-   **Invent standards without an ADR source.** No ADR = no standard. Request an architecture decision before proceeding.
-   **Name any repository other than this one.** Not in filenames, not in prose, not in code comments, not in examples. Naming `sparxstar-code-conformance` itself is always permitted. *Exception for other repos' identifiers: see OQ-007 in `QUESTIONS.md`.*
-   **Edit governance snapshot files** under `.github/instructions/governance/`. Auto-synced, read-only.
-   **Mark a matrix row ENFORCED without a workflow.** Honesty rule: if no workflow checks it, the status is SPECIFIED.
-   **Create decision records.** This repo has no ADRs. Decisions live in the ADR registry.

ADR cross-reference discipline
------------------------------

Cite ADR-NNN, INV-NNN, OQ-NNN by number in standards text and commit messages. Never paraphrase.

Before editing standards text:

1.  Contradicts an INV? → Block, cite number.
2.  Assumes an OPEN OQ is resolved? → Block, cite OQ.
3.  Duplicates an ADR/INV statement? → Replace with citation.
4.  Names a product? → Replace with generic concept.

If the ADR registry is inaccessible, do not fabricate numbers. Ask.

Enforcement-first authoring
---------------------------

For each new or changed rule, maintain:

1.  Rule statement
2.  Enforcement status (ENFORCED / SPECIFIED / WARN)
3.  Tooling path (lint / static analysis / test / build gate)
4.  CI stage placement

If enforcement is not yet automated, mark SPECIFIED. Do not weaken the requirement language.

Content quality rules
---------------------

-   Standards are measurable and enforceable
-   Global principles are language-agnostic
-   Stack-specific constraints only where justified
-   Normative language: MUST, MUST NOT, REQUIRED, FORBIDDEN
-   Separate rules from examples
-   Security and privacy constraints are explicit

Coverage domains
----------------

Maintain explicit standards for: PHP, WordPress, JavaScript, React, Node, CSS, SQL, PostgreSQL, Neo4j, XML, JSON, Laravel, Vite.

When a stack lacks a dedicated standard, update the handbook and matrices to capture rules and enforcement status.

Governance reference
--------------------

Read `.github/instructions/governance/` for current decisions and invariants. These are the rules your standards enforce. Do not assume rules not in the governance reference.
