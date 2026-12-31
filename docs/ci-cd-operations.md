# CI/CD Operations

## Workflow categories

- **Reusable enforcement workflows** for consuming repositories (`.github/workflows/*-enforcement.yml`).
- **Repository self-check workflows** for this standards repository (`formatting.yml`, `markdownlint.yml`, standards checks).
- **Security governance workflows** (`dependency-review.yml`).

## CI expectations

- Workflows must be deterministic and fail-closed for required gates.
- Every `ENFORCED` matrix row must have a real workflow/tool implementation.
- Workflow credentials follow the allowlist in ADR-056 and the custody rules in ADR-057.
- Workflow changes follow the review and merge rules (ADR-037). CODEOWNERS sets responsibility; it does not add a
  mandatory human approval gate (Definition of Completeness §13).

## Operational checks

Before a release pull request merges, follow Definition of Completeness §28. For this repository, also:

1. Verify lint/test pipelines pass.
2. Verify security workflows report no blocking findings.
3. Confirm matrix status aligns with actual enforcement state.
