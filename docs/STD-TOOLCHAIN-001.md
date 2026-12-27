# Platform Standard — Toolchain & Quality Enforcement

> **Authority:** ADR-069 (Accepted) governs technology-specific Code Conformance standards and
> toolchains; implementing them needs no individual ADR. This standard implements the toolchain
> proposal in ADR-019, which is still **Proposed**. A rule is ENFORCED only once its mechanism is
> implemented and verified (ADR-069); see `CI-Enforcement-Matrix.md` for status.
>
> | Source | Section | Authority |
> |-------|---------|-----------|
> | ⚠️ ADR-069 names npm unless an alternative is approved | §7 Package Manager (pnpm) | Enforced by `pnpm-enforcement.yml`; approval for pnpm is an open question on this repository's tracking issue. The gate predates that question and keeps running unchanged until it is resolved |
> | ADR-069 (exceptions), Definition of Completeness §43, ADR-019 decision 10 (Proposed) | §8 Exception Process | Normative |
> | ADR-019 (Proposed), under ADR-069 | §3 Three-Axis Versioning | Normative under ADR-069 |
> | ADR-019 (Proposed), under ADR-069 | §4 Self-Test Fixtures | Normative under ADR-069 |
> | ADR-019 (Proposed), under ADR-069 | §5 Governed-Action Gate | Normative under ADR-069 |
> | ADR-019 (Proposed), under ADR-069 | §9 Profiles | Normative under ADR-069 |
> | ADR-019 (Proposed), under ADR-069 | §10 Bucket Classification | Normative under ADR-069 |

Standard ID: STD-TOOLCHAIN-001
Version: 1.3
Status: Draft
Last Updated: 2026-06-21
Owners: Platform Engineering

---

## 1. Purpose

This standard defines the mandatory toolchain, dependency contracts, and CI enforcement gates for all repositories on this platform. It governs which linters, static analyzers, test frameworks, and package managers are authoritative per repository profile. Consuming repos adopt this standard by referencing the reusable workflows from `this standards repository`.

---

## 2. Scope

Applies to all repositories under the Starisian Technologies GitHub organization that ship production code, including:
- WordPress plugins and modules (`wp-plugin`, `wp-module`)
- Standalone React applications (`standalone-react`)
- Standalone Node.js / server-side TypeScript services (`standalone-node`)
- Python microservices (`python-service`)

---

## 3. Three-Axis Versioning Model

Each consuming repo's `standards.yml` caller has three independent version axes:

| Axis | Where Set | What It Controls |
|------|-----------|-----------------|
| Workflow ref (`@vX.Y.Z`) | `uses:` line | The executable — bugfixes only |
| `profile_version` (e.g. `v1`) | `with:` input | Dependency/config contract |
| `enforcement_mode` | `with:` input | `gate` (fail-closed) or `advisory` |

**Pin strategy:**

| Pin | When to use |
|-----|-------------|
| `@vX.Y.Z` | Always — the latest exact release tag, looked up (`REUSABLE-WORKFLOWS.md`, "Pin an exact release tag"); update deliberately or by Dependabot PR |
| `@v1` | Never — the floating alias is frozen and receives no further releases |
| `@main` | Never — breaking changes land here first; not for consumers |

Never pin to `@main` in production. Move axes independently.

**Enforcement governance:** Workflows default to `advisory` (warn-only) when no `enforcement_mode` is passed. Consumers must explicitly set `enforcement_mode: gate` to get fail-closed behavior. Only ADR-backed rules (§7, §8) can be mandated org-wide as required; proposal-only sections (§3–§6, §9–§10) must run advisory-only until their backing ADRs are ratified.

---

## 4. Self-Test Fixtures (§4)

Each workflow must have corresponding fixture directories under `fixtures/` in this standards repo:
- `fixtures/{workflow-name}/pass/` — files that must pass all checks
- `fixtures/{workflow-name}/fail/` — files that must trigger at least one check

Presence-validation steps and Bucket-3 grep guards start **WARN-ONLY** until self-test fixtures are authored and the CI self-test suite is wired (tracked in the platform backlog). Each warn-only step carries a comment: `# WARN-ONLY — flips to required after self-test fixtures authored (STD-TOOLCHAIN-001 §4)`.

---

## 5. Governed-Action Gate (§5)

Mutation entry points must call `assert_governed_action()` before mutating state.

**Auto-detected entry points** (no annotation required): top-level functions whose names match `wp_ajax_*`, `wp_ajax_nopriv_*`, `admin_post_*`, or `admin_post_nopriv_*`.

**Annotation-gated entry points**: REST route callbacks, WP-CLI mutation commands, and any other entry point may be brought under the gate by adding `@governed-mutation` to the function or method docblock. Without this annotation those entry points are out of scope for the current rule.

Enforced by: `GovernedActionGateRule` PHPStan rule (see `standards/phpstan-rules/`). Status: warn-only until backing ADR is ratified.

---

## 6. Conformance Test Suite (§6)

A self-test CI job runs against the fixtures in this repo to validate that pass fixtures pass and fail fixtures fail. This suite must be green before any presence-validation or Bucket-3 check flips from warn-only to required.

---

## 7. Package Manager

All JS/TS repositories use **pnpm** exclusively. ADR-069 names npm unless an alternative is approved; approval for pnpm
is pending (see the authority table above). `pnpm-enforcement.yml` validates lockfile presence and blocks npm/yarn
usage.

---

## 8. Exception Process (§8)

Advisory exceptions to required rules must be declared in `.standards/standards-exceptions.yml` in the consuming repo. Each exception entry requires:

```yaml
exceptions:
  - id: EXC-001
    rule: JS-TEST-001
    reason: "Migrating from Jest to Vitest — 30-day window"
    owner: "@team-handle"
    expires: "<YYYY-MM-DD>"
    approval: "<approving authority>"
```

Required fields: `id`, `rule`, `reason`, `owner`, `expires`, `approval`.

The parser checks these six fields. Definition of Completeness §43 also requires the affected scope, the associated risk
and compensating controls; the parser does not yet check them. Exceptions are approved by the designated governance
authority, and coding agents do not create them (ADR-069). ADR-019 (Proposed) names the file
`.sparxstar/standards-exceptions.yml`; the workflows read `.standards/standards-exceptions.yml`, and this document
follows the code.

Expired exceptions are **fail-closed** — CI blocks immediately. Malformed entries also block. The exceptions parser runs in every workflow before presence validation.

---

## 9. Profiles

### 9.1 wp-plugin / wp-module

**PHP toolchain:**
- `squizlabs/php_codesniffer` ^3.13.5
- `wp-coding-standards/wpcs` ^3.4
- `automattic/vipwpcs` ^3.1
- `phpcompatibility/phpcompatibility-wp` ^2.1
- `phpstan/phpstan` ^2.4
- `szepeviktor/phpstan-wordpress` ^2.0
- `php-stubs/wordpress-stubs` ^7
- `brain/monkey` ^2.8
- `dealerdirect/phpcodesniffer-composer-installer` (allow-plugins)

Required rulesets: `WordPressVIPMinimum`, `WordPress-Extra`, `WordPress-Docs`, `PHPCompatibilityWP`

Required files: `composer.json`, `composer.lock`, `phpcs.xml`, `phpstan.neon`
Recommended files: `phpunit.xml`

**JS toolchain (via @wordpress/scripts):**
- `@wordpress/scripts` ^38
- `@wordpress/stylelint-config` ^28
- Do NOT hand-pin `eslint` or `stylelint` — `@wordpress/scripts` owns those versions.
- Prohibited: `typescript-eslint`, hand-pinned `eslint`, hand-pinned `stylelint`

**E2E:** `@playwright/test`, `@wordpress/e2e-test-utils-playwright`, `@axe-core/playwright`

See machine-readable contract: `standards/profiles/wp/v1/manifest.json`

### 9.2 standalone-react

- `eslint` ^10 with flat config (`eslint.config.mjs`)
- `typescript` ^6, `typescript-eslint` ^8
- `eslint-plugin-react` ^7, `eslint-plugin-react-hooks` ^7, `eslint-plugin-jsx-a11y` ^6
- `vitest` ^5 (exception required to use Jest)
- `@testing-library/react` ^16, `@testing-library/jest-dom` ^8
- `stylelint` ^18, `stylelint-config-standard` ^41
- `@playwright/test` ^1, `@axe-core/playwright` ^4
- Prohibited: `@wordpress/scripts`, Jest (without exception)

Required files: `package.json`, `pnpm-lock.yaml`, `eslint.config.mjs`, `tsconfig.json` (strict: true), `.stylelintrc.json`

See machine-readable contract: `standards/profiles/standalone-react/v1/manifest.json`

### 9.3 standalone-node

- `eslint` ^10, `typescript` ^6, `typescript-eslint` ^8
- `eslint-plugin-n` ^18 (NOT `eslint-plugin-node` — unmaintained)
- `vitest` ^5
- Prohibited: `@wordpress/scripts`, `eslint-plugin-node`

Required files: `package.json`, `pnpm-lock.yaml`, `eslint.config.mjs`, `tsconfig.json` (strict: true); `package.json` (`type: "module"` — enforced by NODE-ESM-001)

See machine-readable contract: `standards/profiles/standalone-node/v1/manifest.json`

### 9.4 python-service

- `ruff`, `mypy` (strict: true), `pytest`, `pytest-cov`
- All config in `pyproject.toml`

See machine-readable contract: `standards/profiles/python/v1/manifest.json`

---

## 10. Bucket Classification

| Bucket | Description | Enforcement |
|--------|-------------|-------------|
| 1 | Security-critical (SQL injection, secrets, arbitrary eval) | Required, fail-closed |
| 2 | Standard conformance (lint, type, test, build) | Required, fail-closed |
| 3 | Advisory quality (unbounded queries, CSS perf, media constraints) | Warn-only until §4 |

---

## 11. Changelog

| Version | Date | Summary |
|---------|------|---------|
| 1.3 | 2026-06-21 | Three-axis versioning; profile manifests; exception parser; GovernedActionGateRule scaffold |
| 1.2 | 2026-03-15 | Added python-service profile; Bucket-3 classification |
| 1.1 | 2026-01-10 | Added standalone-node profile; pnpm enforcement |
| 1.0 | 2025-11-01 | Initial standard: wp-plugin, standalone-react |
