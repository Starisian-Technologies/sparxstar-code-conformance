# Governance initialization checklist

Start here on first use of a new repository, before any other work. For an
existing repository, begin installation only when the owner assigned it.
Follow the [Definition of Completeness][completeness] for applicable requirements
and report incomplete steps, evidence gaps and unresolved governing conflicts.

1. **Identify scope and authority.** Record the repository purpose, type,
   owner and applicable integrations in `AGENTS.md`. Keep the bootstrap and
   freshness instructions. Resolve applicable ADRs and invariants in the
   [Architecture Governance Registry][governance]; link them from
   `.github/instructions/invariants.md` or an approved equivalent.
   Use the [Infrastructure Contract Specification][sics] where applicable.
2. **Verify App scope before running integrations.** Follow [cross-repo access
   and installation][access] for permissions and provisioning. Confirm
   `composer-resolver` can read every approved read target and `contract-sync`
   can write to each approved destination. Confirm pull request write
   permission where the workflow opens a PR, and that branch policy admits
   the supported write. Check repository-specific installation scope and
   workflow sharing; an organization installation alone is insufficient.
   Use only the existing authorized access mechanisms.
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
5. **Install applicable callers.** Select maintained [caller templates][callers]
   for the actual repository type, including applicable standards, credential,
   dependency, review and release integrations. Follow [workflow adoption][workflow]
   for exact published tags, matching inputs and required checks. Follow the
   current review route in the [review rules][review] and access guide.
   Add only applicable callers; verify current protections through the
   normal PR process.
6. **Record installation evidence.** Record each applicable step, the relevant
   default-branch revisions, repository-specific App access evidence and
   current required-check results, including applicable review and contract
   tests. Explain exclusions. A skipped job, inaccessible registry or
   unresolved applicable item leaves that step pending. Report distribution,
   freshness and conformance separately from installation.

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
