# Deployment, Upgrade, and Rollback

## Deployment model

This repository publishes immutable releases, prepared by release-please under ADR-053, whose tags other repositories
consume for reusable workflows and tooling.

## Upgrade guidance for consumers

For v4, follow ["Upgrading a product repository to v4"](../REUSABLE-WORKFLOWS.md#upgrading-a-product-repository-to-v4). For any release:

1. Move workflow references to the new tag.
2. Run consumer CI in advisory mode if the release introduces new gates.
3. Promote to fail-closed mode after remediation of warnings.

## Backward compatibility expectations

- Breaking enforcement changes MUST be marked in the commit with Conventional Commits `!` or a `BREAKING CHANGE` footer;
  release-please writes `CHANGELOG.md` from them, and nobody edits a release entry by hand (ADR-053).
- Versions MUST follow semantic versioning (ADR-053).

## Rollback procedure

1. Re-pin consumers to the previous known-good tag.
2. Re-run consumer CI to verify restored behavior.
3. Open a follow-up issue in this repository with failure details and impacted workflows.
