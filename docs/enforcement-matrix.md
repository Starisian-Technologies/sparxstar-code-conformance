# Enforcement Matrix

**Starisian Technologies — CI/CD Enforcement Reference**

Starisian Technologies

---

This document maps every enforceable rule in the Starisian Technologies standards to the tool that enforces it, the CI stage where it runs, and the mode in which it blocks merge.

**Legend:**

| Symbol | Meaning |
| :---- | :---- |
| (B) | Blocks merge |
| (W) | Warns only — does not block |
| draft | Applies in draft mode |
| dev | Applies in development mode |
| prod | Applies in production mode |

The stage columns show the intended behavior once a check exists. A rule is ENFORCED only where its mechanism is
implemented and verified (ADR-069); [`CI-Enforcement-Matrix.md`](../CI-Enforcement-Matrix.md) holds the verified status.
Several tools named below are not shipped by this repository: git-secrets, truffleHog, license-checker, `composer
audit`, a license-header sniff, and the custom PHPStan and ESLint rules. Platform Security Standard §5.8 requires the
vulnerability scan to block merging in every mode; `node-enforcement.yml` still only warns in draft mode, which is a
gap in the workflow, not a relaxed rule.

---

## Related Standards

| Standard | Document |
| :---- | :---- |
| Language-Agnostic Handbook | [standards-handbook.md](standards-handbook.md) |
| PHP + WordPress | [php-wordpress-standard.md](php-wordpress-standard.md) |
| JavaScript + React | [javascript-react-standard.md](javascript-react-standard.md) |
| Node / Server-side JS | [node-standard.md](node-standard.md) |
| CSS / Build Limits | [css-standard.md](css-standard.md) |
| Media / Audio / TUS | [media-upload-standard.md](media-upload-standard.md) |
| Internationalization | [internationalization-standard.md](internationalization-standard.md) |

---

# 1. PHP Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| PHP file missing `declare(strict_types=1)` | PHPStan + PHPCS | Lint | (W) | (B) | (B) |
| Function missing typed parameters or return type | PHPStan | Static analysis | (W) | (B) | (B) |
| Raw superglobal access without sanitization | PHPCS (custom sniff) | Lint | (W) | (B) | (B) |
| Direct SQL string interpolation | PHPCS VIP sniff | Lint | (W) | (B) | (B) |
| `SELECT *` in any query | PHPCS (custom sniff) | Lint | (W) | (B) | (B) |
| Unbounded query without `LIMIT` | PHPCS (custom sniff) | Lint | (W) | (B) | (B) |
| Hardcoded `wp_` table prefix | PHPCS VIP sniff | Lint | (W) | (B) | (B) |
| Governed action without authority-layer call | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Governed action without ability check | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Governed action without consent verification | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Authority-layer output modified or overridden downstream | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Unprefixed global function, hook, CPT, taxonomy | PHPCS (custom sniff) | Lint | (W) | (B) | (B) |
| PHPStan level < 5 violations | PHPStan | Static analysis | (W) | (B) | (B) |
| Plugin activation not handling network-wide activation | PHPUnit (test) | Test | (W) | (B) | (B) |
| **PHP-001** PHP file missing `declare(strict_types=1)` | `php-enforcement.yml` (PHP-STRICT-001) | CI | (W) | (B) | (B) |
| **PHP-002** `SELECT *` in query | `php-enforcement.yml` (PHP-SQL-002) | CI | (W) | (B) | (B) |
| **PHP-003** DB query not using `$wpdb->prepare()` | `php-enforcement.yml` (PHP-SQL-001 + the repo's phpcs config) | CI | (W) | (B) | (B) |

---

# 2. JavaScript Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| JS bundle exceeds 150 KB gzipped | Webpack / Vite size plugin | Build | (W) | (B) | (B) |
| Event listener without throttle or debounce | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| Continuous interval without bounded execution | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| API call without timeout | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| Infinite retry loop | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| `localStorage` used for critical data without TTL | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| IndexedDB usage without defined eviction policy | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| Blob in memory exceeds 5 MB | Jest (runtime assertion) | Test | (W) | (B) | (B) |
| Sensor active beyond 5 seconds without auto-disable | Jest (runtime assertion) | Test | (W) | (B) | (B) |
| Direct `MediaRecorder` usage | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| `console.log` in production build | ESLint `no-console` | Lint | (W) | (W) | (B) |
| Accessibility violations | axe-core (Playwright) | E2E test | (W) | (B) | (B) |
| **JS-003** `@typescript-eslint/no-explicit-any` violation | `js-standards.yml` (eslint) | CI | (W) | (B) | (B) |
| **JS-004** TypeScript type errors (`tsc --noEmit`) | `js-standards.yml` (typescript) | CI | (W) | (B) | (B) |

---

# 3. TypeScript / Node.js Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| TypeScript `noImplicitAny` violations | `tsc --noEmit` | Build | (W) | (B) | (B) |
| `any` without justification comment | ESLint `@typescript-eslint/no-explicit-any` | Lint | (W) | (B) | (B) |
| `process.env` accessed outside config module | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| Service missing required env var validation at startup | Jest (startup test) | Test | (W) | (B) | (B) |
| Raw SQL string interpolation | ESLint (custom rule) / Knex lint | Lint | (W) | (B) | (B) |
| Unbounded query without `LIMIT` | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| `SELECT *` in any query | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| Async route handler without error boundary | ESLint (custom rule) | Lint | (W) | (B) | (B) |
| `console.log` in production code | ESLint `no-console` | Lint | (W) | (B) | (B) |
| **WP-001** WordPress Plugin Check fails (performance, accessibility, security) | SPECIFIED — the shared `wp-plugin-check.yml` was retired 2026-11-25 (owner ruling: no callers) | CI | (W) | (B) | (B) |
| Package manager other than `pnpm` invoked | `.github/workflows/pnpm-enforcement.yml` | CI | (W) | (B) | (B) |
| `package-lock.json` or `yarn.lock` present | `.github/workflows/pnpm-enforcement.yml` | CI | (W) | (B) | (B) |
| `package.json` missing `packageManager: pnpm@...` | `.github/workflows/pnpm-enforcement.yml` | CI | (W) | (B) | (B) |

---

# 4. CSS Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| CSS bundle exceeds 50 KB gzipped | Webpack / Vite size plugin | Build | (W) | (B) | (B) |
| `filter: blur` in production CSS | Stylelint (custom rule) | Lint | (W) | (B) | (B) |
| `backdrop-filter` in production CSS | Stylelint (custom rule) | Lint | (W) | (B) | (B) |
| `box-shadow` with spread > 4px | Stylelint (custom rule) | Lint | (W) | (B) | (B) |
| Animation on layout properties | Stylelint (custom rule) | Lint | (W) | (B) | (B) |
| `outline: none` without visible focus replacement | Stylelint `a11y` plugin | Lint | (W) | (B) | (B) |
| ID selectors in stylesheets | Stylelint `selector-max-id` | Lint | (W) | (B) | (B) |
| `px` units for font sizes | Stylelint (custom rule) | Lint | (W) | (B) | (B) |
| Hard-coded hex/pixel values (non-token) | Stylelint (custom rule) | Lint | (W) | (W) | (B) |
| Missing `prefers-reduced-motion` for animations | Stylelint `a11y` plugin | Lint | (W) | (B) | (B) |
| **CSS-003** Prohibited CSS properties (`filter`, `backdrop-filter`) | `css-standards.yml` (stylelint) | CI | (W) | (B) | (B) |

---

# 5. Formatting Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **FORMAT-001** Prettier formatting violation | `formatting.yml` | CI | (W) | (B) | (B) |

---

# 6. Documentation Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **DOCS-001** Markdownlint violation | `markdownlint.yml` | CI | (W) | (B) | (B) |

---

# 7. Media and Upload Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Audio `sampleRate > 16000` | ESLint (custom rule) / Jest | Lint + Test | (W) | (B) | (B) |
| Audio `channels > 1` | ESLint (custom rule) / Jest | Lint + Test | (W) | (B) | (B) |
| Audio `bitrate > 32000` | ESLint (custom rule) / Jest | Lint + Test | (W) | (B) | (B) |
| Audio format is WAV or uncompressed PCM | Jest (runtime assertion) | Test | (W) | (B) | (B) |
| Video width > 640 or height > 480 | ESLint (custom rule) / Jest | Lint + Test | (W) | (B) | (B) |
| Video fps > 15 | ESLint (custom rule) / Jest | Lint + Test | (W) | (B) | (B) |
| Video bitrate > 800 kbps | Jest (runtime assertion) | Test | (W) | (B) | (B) |
| Video codec is not H.264 Baseline | Jest (runtime assertion) | Test | (W) | (B) | (B) |
| Upload chunk > 512 KB | Jest (server-side test) | Test | (W) | (B) | (B) |
| Upload without chunk checksum | PHPUnit / Jest | Test | (W) | (B) | (B) |
| Upload without UUID | PHPUnit / Jest | Test | (W) | (B) | (B) |
| Full-file upload endpoint present | PHPUnit (route audit) | Test | (W) | (B) | (B) |
| Synchronous media transcoding in request lifecycle | PHPStan + PHPUnit | Static analysis + Test | (W) | (B) | (B) |
| Media processed with user-supplied FFmpeg arguments | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |

---

# 8. Distributed System and Architecture Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Cache invalidation before DB commit confirmed | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Event emission before DB commit confirmed | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Client-supplied timestamp used for ordering | Code review + PHPStan | Static analysis | (W) | (B) | (B) |
| DB timestamp accepted from client payload | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |
| Async job without retry policy | PHPStan / ESLint | Static analysis | (W) | (B) | (B) |
| Async job without timeout | PHPStan / ESLint | Static analysis | (W) | (B) | (B) |
| Job silently discarded after max retries | PHPUnit / Jest | Test | (W) | (B) | (B) |
| Direct provider-specific API call without abstraction | Code review + PHPStan | Static analysis + Review | (W) | (B) | (B) |
| Breaking schema change without feature flag | Code review (PR checklist) | Review gate | (W) | (B) | (B) |
| DB migration that is not rollback-safe | Code review (PR checklist) | Review gate | (W) | (B) | (B) |

---

# 9. GraphQL Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Query depth > 5 | graphql-depth-limit | Runtime / Test | (W) | (B) | (B) |
| N+1 query pattern in resolver | PHPStan / DataLoader audit | Static analysis + Review | (W) | (B) | (B) |
| Unbounded list query without limit | graphql-query-complexity | Runtime / Test | (W) | (B) | (B) |
| Governed resolver without authority-layer check | PHPStan (custom rule) | Static analysis | (W) | (B) | (B) |

---

# 10. Security and Commercialization Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Hardcoded credentials or API keys in source | git-secrets / truffleHog | Pre-commit + CI | (B) | (B) | (B) |
| Undocumented public APIs (missing DocBlocks) | PHPCS / ESLint JSDoc | Lint | (W) | (B) | (B) |
| Commented-out code in production | PHPCS / ESLint | Lint | (W) | (B) | (B) |
| Missing proprietary license header ([ENGINEERING-STANDARDS.md §16](../ENGINEERING-STANDARDS.md)) | Not shipped — SPECIFIED | — | — | — | — |
| Open critical or high vulnerability findings (Platform Security Standard §5.8) | `pnpm audit` in `node-enforcement.yml` (NODE-AUDIT-001); `composer audit` not shipped | CI | (W) | (B) | (B) |
| Dependency license violation | license-checker | CI | (W) | (B) | (B) |

---

# 11. Cross-Stack Data and Framework Enforcement

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| SQL query interpolation without parameters | Static analysis + query lint | Lint / Static analysis | (W) | (B) | (B) |
| PostgreSQL-specific feature used without abstraction guard | Code review + static analysis | Review gate / Static analysis | (W) | (B) | (B) |
| Cypher query interpolation in Neo4j operations | Static analysis + integration tests | Lint / Test | (W) | (B) | (B) |
| XML parser allows unsafe entity expansion or external entities | Security tests + parser policy checks | Test | (W) | (B) | (B) |
| JSON payload accepted without schema or contract validation | Contract tests | Test | (W) | (B) | (B) |
| Laravel request handling without explicit validation/authorization boundaries | PHPUnit + static analysis | Test / Static analysis | (W) | (B) | (B) |
| Vite build output is non-deterministic or exceeds asset/bundle budgets | Build tooling checks | Build | (W) | (B) | (B) |

---

# 12. Internationalization Enforcement

Every row is SPECIFIED: no shared workflow checks it yet. Modes apply once a gate ships.

| Rule | Tool | Stage | draft | dev | prod |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **I18N-001** User-facing strings externalized through the stack's i18n API; no sentence fragments joined | `WordPress.WP.I18n` in `config/phpcs/starisian-strict.xml` (text domain, literals, placeholders; not hardcoded strings) runs only if the repo's phpcs config includes it; otherwise documented review | Lint | (W) | (B) | (B) |
| **I18N-002** UTF-8 everywhere; `utf8mb4` for MySQL/MariaDB | Documented review + supplementary-plane round-trip test (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-003** Unicode-safe processing: original content recoverable; grapheme-aware length and truncation; no silent removal of diacritics or tone marks | Documented review + fixture tests (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-004** Normalization only for derived values, in a declared form; no compatibility form (NFKC/NFKD) on original content | Documented review + round-trip and equivalence tests (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-005** BCP 47 language tags; script subtags kept where needed | Tag validation tests (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-006** Language never determines nationality, residence, currency, religion or jurisdiction; geography is not conclusive | Documented review | Review gate / Test | (W) | (B) | (B) |
| **I18N-007** Locale-aware formatting of numbers, dates, times, lists, units and currency | Documented review + two-locale tests (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-008** Plural-aware messages; reorderable placeholders; translator comments | `WordPress.WP.I18n` (PHP, same scope limit as I18N-001); documented review for JS/TS | Lint | (W) | (B) | (B) |
| **I18N-009** Locale-aware collation for user-visible sorting | Documented review + collation test (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-010** Instants in UTC; calendar-only dates and local schedules not converted | Documented review + multi-time-zone tests (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-011** Exact, locale-independent money arithmetic; ISO 4217 code with every amount | Documented review + rounding tests (per-repo) | Review gate / Test | (W) | (B) | (B) |
| **I18N-012** CSS logical properties for direction-dependent layout; `dir` set | Documented review + RTL rendering test where RTL is supported; no shared Stylelint rule (plugin needs vendor approval) | Review gate / Test | (W) | (B) | (B) |
| **I18N-013** `lang` on `<html>` and on content in another language | axe-core `html-has-lang`, `html-lang-valid`, `valid-lang` where a repo runs axe-core; no shared gate (Catalog #7) | E2E test | (W) | (B) | (B) |
| **I18N-014** Offline features carry their translation resources; missing translations fall back to the source language | Offline E2E test (per-repo) | E2E test | (W) | (B) | (B) |
| **I18N-015** WCAG 2.2 Level AA (code level; no design dimensions) | axe-core in E2E + documented review; no shared gate (Catalog #7) | E2E test | (W) | (B) | (B) |
| **I18N-016** Localization tests: fallback, text expansion, combining marks, RTL where supported | Documented review that tests exist and run | Review gate / Test | (W) | (B) | (B) |

---

# 13. CI Pipeline Stages and Order

All repositories governed by Starisian Technologies standards run CI in the following stage order. Later stages do not run if earlier stages fail.

| Order | Stage | What Runs |
| :---- | :---- | :---- |
| 1 | Secret scan | git-secrets / truffleHog — immediate block on any match |
| 2 | Lint | PHPCS, ESLint, Stylelint, markdownlint, JSON lint |
| 3 | Static analysis | PHPStan, `tsc --noEmit` |
| 4 | Unit tests | PHPUnit, Jest |
| 5 | Build | Webpack / Vite — bundle size checked here |
| 6 | Integration tests | PHPUnit integration suite, Jest integration suite |
| 7 | E2E tests | Playwright |
| 8 | Accessibility | axe-core (via Playwright) |
| 9 | Security audit | pnpm audit / composer audit, license-checker |
| 10 | Review gates | PR checklist items (schema changes, migration safety, feature flags) |

**Rules:**

- (M) A pull request merges only when CI is green and it has zero unresolved review threads (ADR-037). Dependency
  updates also pass applicable verification before merging (ADR-070)
- (M) Exceptions carry the fields required by Definition of Completeness §43 and are approved as ADR-069 requires
- (X) Auto-fix in CI — fix must be committed by the author
- (X) Manual releases — release-please prepares every release, and merging its release pull request creates the tag;
  nobody tags by hand (ADR-053)

---

Version: 2.0 | Starisian Technologies | May 2026

Applies to: All repositories governed by Starisian Technologies standards.
