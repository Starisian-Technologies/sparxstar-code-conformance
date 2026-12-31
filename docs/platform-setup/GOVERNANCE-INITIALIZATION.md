# Governance initialization checklist

Start here on first use of a new repository, before any other work. For an
existing repository, begin installation only when the owner assigned it.
Follow the [Definition of Completeness][completeness] for applicable requirements
and report incomplete steps, evidence gaps and unresolved governing conflicts.

Work through the steps in order: each depends on the one before it. A blocked
step blocks only the work that depends on it. In a documentation-only
repository, such as a specification or contract registry, every step applies
except where it says otherwise.

1. **Identify scope and authority.** Record the repository purpose, type,
   owner and applicable integrations in `AGENTS.md`. Keep the bootstrap and
   freshness instructions. Resolve applicable ADRs and invariants in the
   [Architecture Governance Registry][governance]; link them from
   `.github/instructions/invariants.md` or an approved equivalent.
   Use the [Infrastructure Contract Specification][sics] where applicable.
2. **Verify App scope before running integrations.** Follow [cross-repo access
   and installation][access] for permissions and provisioning. Confirm
   `composer-resolver` can read every approved read target. Where a write
   integration applies, [verify the App installation and requested permissions
   without writing][write-access], including pull request write permission
   where needed. Inspect applicable branch rules and workflow sharing; an
   organization installation alone is insufficient. Leave write execution
   pending until the first authorized run succeeds at its destination.
   Use only the existing authorized access mechanisms. Install the
   [registry access caller][registry-access] where the repository reads a
   registry, and confirm its first run on the default branch succeeded.
3. **Verify snapshot distribution.** For a repository requiring snapshots,
   check eligibility using the [Governance Registry interface][gov-setup]
   and the approved distribution App installation. Report pending or blocked
   eligibility through the [access failure procedure][access-failures]. Do not
   change an existing repository's installation
   or topic without authorization. Use the existing [Governance Snapshot Sync][sync]
   and inspect the repository's delivery result. On its default branch confirm the
   `SNAPSHOT` marker and all five compiled Markdown files listed in the
   [Governance Registry interface][gov-setup]. Do not edit generated files.
4. **Register and verify specifications and contracts where applicable.**
   Locate the approved specifications in the [Product registry][product]
   and the versioned interfaces and vectors in the [Contracts registry][contracts].
   Record actual IDs and revisions in applicable declarations or manifests.
   Producers use the existing registry registration or propose-back process.
   Consumers use the supported fetch or read mechanisms and verify resolved
   content, versions and applicable conformance. Follow each registry's setup
   interface, including its maintained fetch and propose examples and private
   workflow-sharing constraints. Never invent
   IDs or consider a compiled snapshot a substitute for registration.
5. **Install applicable CI callers, as the repository becomes ready.** Select
   maintained [caller templates][callers] for the actual repository type.
   Follow [workflow adoption][workflow] for exact published tags, matching
   inputs and required checks, and the current review route in the
   [review rules][review] and access guide. Add checks in this order:

   | When the repository has | Add |
   | --- | --- |
   | Documents only | [`standards-docs.yml`][docs-caller]: change detection, Markdown lint, credential policy, version check. No language, build, database or browser job. |
   | A committed package manifest and lockfile | The template for its type, with only the jobs whose files exist, each in advisory mode |
   | Application source and a test command that passes locally | The type, lint, build and test jobs for that code |
   | A committed database schema or migrations | The database tests, gated on those paths |
   | A clean advisory run of a check | Gate mode for that check ([when to switch][advisory]) |

   Do not install a job for code that does not exist yet, and do not add
   placeholder code or a skipped test to make one pass. Make a check required
   only after it has succeeded on the default branch. Verify current
   protections through the normal PR process.
6. **Confirm the credential policy.** Every repository runs the shared
   credential check, through its `credentials` job or the
   [standalone caller][credential-caller]. Declare any deploy secrets it needs.
   Use only names listed in the [access guide][access].
7. **Set up dependency maintenance and releases.** Copy the
   [Dependabot template][dependabot-caller] and keep only the ecosystems the
   repository uses; a documentation-only repository keeps `github-actions`.
   Add the [release caller][release-caller] only where the repository publishes
   releases. Installing it does not authorize a release.
8. **Record installation evidence and blockers.** Record each applicable step,
   the relevant default-branch revisions, repository-specific App access
   evidence and current required-check results, including applicable review and
   contract tests. Explain exclusions. Give each integration one state:

   | State | Requires |
   | --- | --- |
   | Verified | A successful run of that integration, in this repository |
   | Pending | Installed or planned, with no successful run yet. Includes skipped and cancelled runs. |
   | Blocked | A failed run or missing access, escalated |
   | Not applicable | The reason |

   A registry read has two results: access, and the record of the commit that
   was read. Keep the second pending until it is in an approved record
   ([how][registry-access]).
   Do not call an integration operational unless it is verified (ADR-073
   Decision 2). Report authentication, distribution, freshness and conformance
   separately from installation. Keep restricted details in the approved
   record, as the [access failure procedure][access-failures] requires.

## At the beginning of every subsequent assignment

Check which governance requirements apply and whether the default branch's
snapshot is current. Compare `registry_sha` in
`.github/instructions/governance/SNAPSHOT` with Governance Registry `main`;
use the existing [snapshot freshness check][freshness] where installed.
Respect its configured delivery grace and record pending delivery during
that window. For repositories outside snapshot distribution, verify their
applicable governing references directly against current authority and record
why snapshot distribution does not apply. Also verify applicable spec,
contract and caller revisions. Report missing or stale evidence before
proceeding with dependent work.

## Escalation

For incomplete installations, missing credentials, permission failures and
unresolved access conflicts, follow the canonical
[access failure reporting and escalation procedure][access-failures].
Pause dependent work until access is verified. Do not copy diagnostic text
or redefine the reporting fields, access roles or escalation procedure here.

[completeness]: https://github.com/Starisian-Technologies/sparxstar-architecture-governance-registry/blob/main/standards/definition-of-completeness.md
[governance]: https://github.com/Starisian-Technologies/sparxstar-architecture-governance-registry
[gov-setup]: https://github.com/Starisian-Technologies/sparxstar-architecture-governance-registry/blob/main/SETUP.md
[sync]: https://github.com/Starisian-Technologies/sparxstar-architecture-governance-registry/actions/workflows/governance-sync.yml
[freshness]: https://github.com/Starisian-Technologies/sparxstar-architecture-governance-registry/blob/main/.github/workflows/check-governance-snapshot.yml
[product]: https://github.com/Starisian-Technologies/sparxstar-product-specification-registry/blob/main/SETUP.md
[contracts]: https://github.com/Starisian-Technologies/sparxstar-contracts-registry/blob/main/SETUP.md
[sics]: https://github.com/Starisian-Technologies/sparxstar-infrastructure-contract-specification
[review]: https://github.com/Starisian-Technologies/sparxstar-architecture-governance-registry/blob/main/standards/review-rules.md
[callers]: ../../caller-templates/
[workflow]: SETUP.md
[access]: ../../cross-repo/cross-repo-access-and-installation.md
[access-failures]: ../../cross-repo/cross-repo-access-and-installation.md#access-failure-reporting-and-escalation
[registry-access]: ../../cross-repo/cross-repo-access-and-installation.md#verify-registry-access
[write-access]: ../../cross-repo/cross-repo-access-and-installation.md#verify-write-access-without-writing
[docs-caller]: ../../caller-templates/standards-docs.yml
[credential-caller]: ../../caller-templates/credential-policy.yml
[dependabot-caller]: ../../caller-templates/dependabot.yml
[release-caller]: ../../caller-templates/release.yml
[advisory]: ../../REUSABLE-WORKFLOWS.md#advisory-first-gate-when-clean
