# CI Enforcement Matrix

Companion to `/docs/standards-handbook.md` and implementation standards. This matrix converts standards into machine-checkable enforcement states.

## Scope — Org-Generic Only (Matrix Housing: Split, 2026-06-12)

This matrix holds **organization-wide rules only**. Rules that only make sense with a product name attached do not live here — they live in a matrix supplement inside that product's own standards repo. Per-product supplements:

- Cite this file as their parent matrix.
- Never restate rows that already appear here.
- Use product-scoped rule IDs (e.g. `<PRODUCT>-PHP-001`); org-generic IDs (`PHP-001`, `JS-001`, `AUTH-001`, etc.) are reserved for this matrix.
- Follow the same `ENFORCED` / `CONFIGURATION-DEPENDENT` / `WARN` / `SPECIFIED` / `REFERENCE` / `RESERVED` vocabulary and the same honesty rule (no row may claim `ENFORCED` without a backing tool that ships).

## Enforcement Status Vocabulary

| Status | Meaning |
| :--- | :--- |
| `ENFORCED` | Mode-aware CI behavior: warn in `draft`; block violations in `development` and `production` per `docs/enforcement-matrix.md` |
| `CONFIGURATION-DEPENDENT` | Gate or advisory according to the workflow input; `auto` changes from advisory to gate on the configured date |
| `WARN` | CI warning only |
| `SPECIFIED` | Required by architecture but not yet fully automated |
| `REFERENCE` | Example implementation only |
| `RESERVED` | Not active yet |

## Matrix

> **Honesty rule:** `ENFORCED` is reserved for rules wired into CI via a reusable workflow (or equivalent CI gate) shipped from this repo. A shipped config (`ruleset.xml`, `tsconfig`, etc.) is necessary but not sufficient — without a workflow that actually runs the tool in `draft` / `development` / `production`, the row reads `SPECIFIED`. Each delivered workflow promotes its rows from `SPECIFIED` to `ENFORCED` in the same PR that lands the workflow. See `docs/standards-catalog.md` Part III–IV.

| Rule ID | Section | Rule | Applies To | Enforcement | Tool |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SYS-001 | standards-handbook §0.1 | System mode declaration required (`draft`, `development`, `production`) | All | SPECIFIED | CI config validation / custom script (no shared script ships yet) |
| SYS-002 | standards-handbook §0.3 | No silent failure (defined error + internal logging) | All | SPECIFIED | Runtime validation + integration tests |
| SYS-003 | standards-handbook §0.4 | Max request size 5 MB | API / Edge | SPECIFIED | API gateway / request limit checks (per-repo ops policy) |
| SYS-004 | standards-handbook §0.4 | Max API response 100 KB | API | SPECIFIED | API tests / response size checks (per-repo) |
| SYS-005 | standards-handbook §0.5 | Idempotency key required for write operations | API / Mutations / Uploads | SPECIFIED | Contract tests / runtime middleware |
| SYS-006 | standards-handbook §0.6 | Reserved section | All | RESERVED | N/A |
| SYS-007 | standards-handbook §0.7 | No direct provider SDK usage without abstraction layer | App code | SPECIFIED | PHPStan custom rule (not yet shipped) + review gate |
| SYS-008 | standards-handbook §0.4 | Max first-screen weight 100 KB compressed, fonts and inline SVG included; no images on the first screen (OQ-008) | Frontend | SPECIFIED | Page-weight check (no shared gate ships yet — Catalog #10) |
| AUTH-001 | standards-handbook §1.2 | Governed actions must call the authority layer before execution | Backend / Frontend governed flows | SPECIFIED | `scripts/audit-governed-actions.php` ships (fixture-tested); its CI gate `full-quality-gate.yml` was retired 2026-11-25 (owner ruling), so no shared workflow runs it |
| AUTH-002 | standards-handbook §1.3 | Fail closed when authority-layer context/authority is unavailable | All governed repos | SPECIFIED | Integration tests |
| GQL-001 | standards-handbook §2.1 | GraphQL max query depth 5 | GraphQL | SPECIFIED | `graphql-depth-limit` (no shared config ships yet) |
| GQL-002 | standards-handbook §2.2 | Unbounded list query forbidden | GraphQL | SPECIFIED | Query complexity checks |
| EDGE-001 | standards-handbook §3.1 | Empty/absent User-Agent fails request | Edge / API | SPECIFIED | WAF / reverse proxy policy (per-repo ops) |
| EDGE-002 | standards-handbook §3.4 | Never cache authenticated responses | Edge / CDN | SPECIFIED | Cache policy tests |
| CONS-001 | standards-handbook §4.2 | Primary DB is source of truth; cache is disposable | Backend | SPECIFIED | Architecture checks / integration tests |
| CONS-002 | standards-handbook §4.3 | Cache invalidation required after successful writes | Backend / Edge | SPECIFIED | Integration tests |
| ASYNC-001 | standards-handbook §5 | Async jobs require retry policy and bounded timeout | Queue workers | SPECIFIED | Worker tests |
| Unassigned | standards-handbook §6 | Data lifecycle policy enforcement (retention/deletion) | Data stores | SPECIFIED | Scheduled compliance jobs |
| OBS-001 | standards-handbook §7 | Required metrics must be emitted | Services | SPECIFIED | Metrics conformance checks |
| DIST-001 | standards-handbook §8.1 | DB commit must precede cache invalidation/event emission | Backend | SPECIFIED | Integration tests |
| DIST-002 | standards-handbook §8.2 | Server is authority for ordering timestamps | Backend | SPECIFIED | Static analysis + tests |
| DIST-003 | standards-handbook §8.4 | Deployment changes must be rollback-safe; breaking changes require feature flags | Release engineering | SPECIFIED | Deployment policy checks / migration tests |
| DIST-004 | standards-handbook §8.5 | Schema version compatibility during rollout | Backend / Clients | SPECIFIED | Migration tests |
| DIST-005 | standards-handbook §8.6 | Critical offline data in IndexedDB, not localStorage | Frontend | SPECIFIED | ESLint custom rule (not yet shipped) |
| PHP-001 | php-wordpress-standard §2 | PHP files require `declare(strict_types=1)` | PHP | ENFORCED | `.github/workflows/php-enforcement.yml` PHP-STRICT-001 step |
| PHP-002 | php-wordpress-standard §5 | No `SELECT *` in queries | PHP / SQL | ENFORCED | `.github/workflows/php-enforcement.yml` PHP-SQL-002 step |
| PHP-003 | php-wordpress-standard §5 | All DB queries prepared (`$wpdb->prepare`) | PHP / SQL | ENFORCED | `.github/workflows/php-enforcement.yml` PHP-SQL-001 (raw interpolation guard) + the repo's phpcs config (PHP-LINT-001) |
| PHP-004 | php-wordpress-standard §3.2 | WordPress globals must be prefixed | WordPress | SPECIFIED | `config/phpcs/starisian-strict.xml` (`WordPress.NamingConventions.PrefixAllGlobals`) ships; `php-enforcement.yml` runs the repo's own phpcs config, which enforces this only if it includes that rule. Consumer MUST set `<config name="prefixes" value="myproduct"/>` |
| PHP-005 | php-wordpress-standard §10.1 | PHPStan level 5 minimum | PHP | ENFORCED | `.github/workflows/php-enforcement.yml` PHP-STATIC-001 (rejects `phpstan-level` below 5) |
| PHP-006 | php-wordpress-standard §4 | `isset()` is forbidden; use `??` or `array_key_exists()` | PHP | SPECIFIED | `scripts/audit-no-isset.php` ships (fixture-tested); its CI gate `full-quality-gate.yml` was retired 2026-11-25 (owner ruling), so no shared workflow runs it |
| PHP-007 | php-wordpress-standard §5 | `dbDelta()` forbidden outside approved schema migration entry points | PHP / WordPress | SPECIFIED | `scripts/audit-no-dbdelta.php` ships (fixture-tested); its CI gate `full-quality-gate.yml` was retired 2026-11-25 (owner ruling), so no shared workflow runs it |
| PHP-008 | php-wordpress-standard §9 | Every directory must contain an `index.php` to prevent directory listing | PHP / WordPress | SPECIFIED | `scripts/audit-required-index-files.php` ships (fixture-tested); its CI gate `full-quality-gate.yml` was retired 2026-11-25 (owner ruling), so no shared workflow runs it |
| PHP-009 | php-wordpress-standard §10.3 | `composer.lock` regenerated by Composer using the version matching the lock's recorded `plugin-api-version`; diff contains `content-hash` only | PHP / Composer | SPECIFIED | no gate yet — `composer validate` catches a stale lock but not which Composer wrote it |
| JS-001 | javascript-react-standard §3 | Fetch/API calls require timeout and bounded retry | JS/TS | SPECIFIED | ESLint custom rule (not yet shipped — Catalog #2) |
| JS-002 | javascript-react-standard §6.2 | IndexedDB for critical offline data | JS/TS | SPECIFIED | ESLint custom rule (not yet shipped) |
| JS-003 | javascript-react-standard §11.2 | The auth SDK required for auth (no custom frontend auth) | JS/TS | SPECIFIED | Architecture checks |
| NODE-001 | node-standard §2 | TypeScript strict mode required | Node.js | SPECIFIED | `@starisian-technologies/tsconfig` shipped (`base.json` sets `strict: true` + `noUncheckedIndexedAccess` etc.); promotes to `ENFORCED` when the JS/TS reusable workflow ships (Catalog Step 5) |
| NODE-002 | node-standard §4.3 | HTTP server timeout configuration required | Node.js | SPECIFIED | Integration tests |
| NODE-003 | node-standard §5 | Parameterized queries only | Node.js / SQL | SPECIFIED | ESLint / query lint rules (not yet shipped) |
| NODE-PKG-001 | node-standard §11 (ADR-017) | `pnpm` is the only permitted JS/Node package manager platform-wide | Node.js / JS / repos with `package.json` | ENFORCED | `.github/workflows/pnpm-enforcement.yml` (reusable; mode-aware) |
| NODE-PKG-002 | node-standard §11 (ADR-017) | `pnpm-lock.yaml` is the only permitted JS lockfile; `package-lock.json` and `yarn.lock` forbidden | Node.js / JS | ENFORCED | `.github/workflows/pnpm-enforcement.yml` |
| NODE-PKG-003 | node-standard §11 (ADR-017) | `package.json` MUST set `packageManager: "pnpm@..."` for Corepack pinning | Node.js / JS | ENFORCED | `.github/workflows/pnpm-enforcement.yml` |
| NODE-PKG-004 | node-standard §11 (ADR-017) | CI installs MUST use `pnpm install --frozen-lockfile` | Node.js / JS / CI | ENFORCED | `.github/workflows/pnpm-enforcement.yml` |
| SQL-001 | standards-handbook §0.8 | SQL queries must be parameterized and explicitly bounded (e.g., `LIMIT` / max rows) | SQL | SPECIFIED | Static analysis + query lint |
| PG-001 | standards-handbook §0.8 | PostgreSQL queries must be parameterized; extension use behind abstraction | PostgreSQL | SPECIFIED | Static analysis + architecture checks |
| NEO4J-001 | standards-handbook §0.8 | Cypher queries must use parameters; no string interpolation | Neo4j | SPECIFIED | Driver lint + integration tests |
| DATA-XML-001 | standards-handbook §0.8 | XML parsing must disable unsafe parser features and validate structure | XML | SPECIFIED | Security tests + parser config checks |
| DATA-JSON-001 | standards-handbook §0.8 | JSON payloads require schema/contract validation before use | JSON | SPECIFIED | Contract tests + runtime validation (per-repo) |
| LARAVEL-001 | standards-handbook §0.8 | Laravel code must enforce explicit authorization and validation boundaries | Laravel | SPECIFIED | PHPUnit + static analysis |
| VITE-001 | standards-handbook §0.8 | Vite production builds must enforce asset budgets and deterministic output | Vite | SPECIFIED | Build checks (no shared Vite config ships yet) |
| CSS-001 | css-standard §1 | CSS bundle must stay within 50 KB gzipped total per page | Frontend CSS | SPECIFIED | Build size check (no shared build config ships yet — Catalog #4, #10) |
| CSS-002 | css-standard §2 | Prohibited high-cost CSS properties blocked | Frontend CSS | SPECIFIED | Stylelint custom rule (no shared `stylelint` config ships yet — Catalog #4) |
| CSS-003 | css-standard §2 | Prohibited CSS properties `filter` and `backdrop-filter` | Frontend CSS | ENFORCED | `css-standards.yml` (Stylelint `property-disallowed-list` from `stylelint-config`); see `docs/enforcement-matrix.md` §4 |
| CSS-004 | css-standard §6.2 | Platform fonts: Inter as one subsetted WOFF2 with African-orthography coverage; Google Sans/Fira only as reported fallbacks; no Noto; `font-display: swap` (OQ-008) | Frontend CSS | SPECIFIED | Font-subset and page-weight checks (not yet shipped); `css-enforcement.yml` CSS-PERF-006 warns only when `font-display` is missing |
| MEDIA-001 | media-upload-standard §1 | Audio sample rate <= 16000 | JS/PHP | SPECIFIED | Runtime validation |
| MEDIA-002 | media-upload-standard §2 | Video constraints (max resolution/FPS/bitrate) enforced | JS/PHP | SPECIFIED | Runtime validation |
| MEDIA-003 | media-upload-standard §4 | The audio capture SDK required (no raw `MediaRecorder`) | JS/TS | SPECIFIED | ESLint custom rule (not yet shipped — Catalog #5) |
| MEDIA-004 | media-upload-standard §5.1 | Upload chunk size <= 512 KB | Upload services | SPECIFIED | Upload API tests (per-repo) |
| MEDIA-005 | media-upload-standard §7.1 | Controlled FFmpeg pipeline only | Backend media processing | SPECIFIED | Processing service policy checks |
| DOC-001 | README.md §Documentation Structure | Repository documentation structure reference | This repository | REFERENCE | Documentation reference |
| CRED-001 | cross-repo access doc, ADR-056 | Workflows reference only `GITHUB_TOKEN`, the composer-resolver (read) and contract-sync (write) App credentials, and the repository's declared deploy secrets | All repositories | ENFORCED | `credential-policy.yml` (gate; self-test `credential-policy-self-test.yml`) |
| CRED-002 | ADR-056 | No personal access tokens or ad-hoc GitHub token names; no GitHub token committed in a workflow | All repositories | ENFORCED | `credential-policy.yml` |
| CRED-003 | ADR-048, ADR-056 | No AI provider keys outside the central review repository | All repositories | ENFORCED | `credential-policy.yml` |
| CRED-004 | cross-repo access doc, ADR-056 | No `secrets: inherit`, no dynamic secret lookups, no keys in variables; deploy secrets declared in `.github/credential-policy.yml` | All repositories | ENFORCED | `credential-policy.yml` |
| COST-001 | REUSABLE-WORKFLOWS "CI cost rules" (owner instruction 2026-11-26) | CI runs only on pull requests and pushes to the default branch; no other push triggers; `workflow_dispatch` kept where it exists | All repositories | ENFORCED | `credential-policy.yml` (CI cost step); fixtures `fixtures/cost-policy/` |
| COST-002 | same | Workflow-level concurrency per workflow and ref; a new push cancels the older run of the same PR; never cancel on the default branch; release/deploy never cancel | All repositories | ENFORCED | `credential-policy.yml` (CI cost step) |
| COST-003 | same | Path filters at the job level (`changed-paths.yml`); docs-only changes run no code, security or browser job | All repositories | ENFORCED | `credential-policy.yml` (rejects pull_request path filters); `changed-paths.yml` + self-test |
| COST-004 | same | Security scans on PRs to main plus weekly schedule, not on push | All repositories | ENFORCED | `credential-policy.yml` (workflow-based scans); CodeQL default setup is a setting and is not checked |
| COST-005 | same | Dependency installs are cached | All repositories | ENFORCED | `credential-policy.yml` (CI cost step) |
| COST-006 | same | Browser (Playwright) and database jobs run only when the code they cover changes | All repositories | ENFORCED | `credential-policy.yml` (job must be gated on a `needs` output) |
| COST-007 | same | No push to a PR just to re-run a check blocked outside the code; report and wait | Agents | SPECIFIED | `AGENTS.md`; not checkable |
| PIN-001 | REUSABLE-WORKFLOWS "Pin an exact release tag" (owner instruction 2026-11-28) | Our own reusable workflows (this repository, the central review repository) are pinned to an immutable release, `@vX.Y.Z`; never `@main`, `@v1` or a SHA | This repository's workflows and caller templates | ENFORCED | `release-self-test.yml` (pin rule step) |
| PIN-002 | same; ADR-053 decision 5 | Third-party actions are pinned by full commit SHA with a `# vX.Y.Z` comment, changed only by Dependabot's `github-actions` updates; agents never resolve SHAs by hand | This repository's workflows and caller templates (SHA and comment); agents (Dependabot-only) | ENFORCED (SHA and comment); SPECIFIED (Dependabot-only) | `release-self-test.yml` (pin rule step); agent rule |
| DEP-001 | same | Shared `.github/dependabot.yml`: weekly; minor and patch updates in one PR per ecosystem, majors separate; security updates in one PR per ecosystem; open-pull-requests-limit 5; 3-day cooldown | All repositories | ENFORCED | `credential-policy.yml` (CI cost step); template self-test `dependabot-template-self-test.yml` |
| DEP-002 | ADR-061 and the high-risk dependency list | Select the hybrid verification lane. Keep current required checks and reviews until the authorized rollout. | Dependency updates | SPECIFIED | Classify risk and record applicable verification; automated rollout pending |
| DATA-001 | README "Platform security and data protection checks"; The Gambia's Personal Data Protection and Privacy Act, 2025 | A service repository has `docs/data-inventory.md` with the headings Personal data held, Purpose, Lawful basis, Retention, Storage location, Recipients | Service repositories | CONFIGURATION-DEPENDENT (`auto` gates from `SECURITY_ENFORCE_FROM`; explicit modes override) | `credential-policy.yml` (security step); fixtures `fixtures/security-policy/` |
| TLS-001 | same; Platform Security Standard | Database TLS verifies the certificate: `sslmode` is `verify-full`; no `rejectUnauthorized` set to `false` | All repositories | CONFIGURATION-DEPENDENT (`auto` gates from `SECURITY_ENFORCE_FROM`; explicit modes override) | `credential-policy.yml` (security step) |
| NEON-001 | Existing credential-policy scanner | Legacy detection flags matching host names without assessing migration status. The proposed completeness check applies only to active references after a confirmed approved migration. | Existing scanner scope; proposed check is migration-specific | EXISTING SCANNER; PROPOSED WARN-ONLY CHECK | `credential-policy.yml`; migration evidence is required for substantive conformance |
| REF-001 | docs/enforcement-matrix.md | Existing CI/CD matrix remains reference mapping for stage execution | All | REFERENCE | Documentation cross-reference |

## Notes for CI Implementers

- Keep `Rule ID` stable across repositories.
- Treat `ENFORCED` as mode-sensitive: warn only in `draft`, block violations in `development`, and block violations in `production`, matching `/docs/enforcement-matrix.md`.
- Promote `SPECIFIED` rules to `ENFORCED` as automation lands; do not remove requirement language.
