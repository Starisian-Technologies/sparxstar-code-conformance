# Questions for Clarification — Coding Standards Review

This file tracks current clarification questions, review notes, and organization implications. Originally written against the v1 monolithic standards; those have been split into the `docs/` rulebooks and the legacy file deleted (2026-06-12).

## What It Gets Right

1. **The authority layer as the only named dependency**
   Naming the authority layer specifically while keeping other dependencies provider-agnostic is architecturally sound. The authority layer is structural as the control plane, while other dependencies are operational.

2. **Fail closed as the default posture**
   Every unavailability condition (authority layer down, context null, authority null) resolves to fail closed. This is the correct governance stance.

3. **Idempotency as a first-class requirement**
   Making idempotency mandatory for governed mutations is correct for unreliable networks where retries are expected.

4. **Bounded limits throughout the system**
   Explicit limits for query depth, list size, chunk size, CPU time, concurrent ops, bundle size, event rate, and blob size reflect disciplined engineering for constrained environments.

5. **No partial success states**
   The transaction pattern in §8.5 (commit or roll back, including upload cleanup on DB failure) correctly avoids orphaned state.

6. **Write-order guarantee**
   The order DB commit → cache invalidation → edge purge → event emission addresses common distributed-systems failure modes.

## Where It Has Gaps or Tensions

1. **Audio limits vs. preservation of non-digitized, oral languages**
   §4.1 caps production audio at 120 seconds. This is efficient for everyday capture, but can truncate culturally important long-form recordings. Clarification is needed on whether this cap applies only to intake/capture while longer recordings use a governed async flow.

2. **Concurrency model may be aggressive for low-end Android on 2G**
   §0.4 appears to impose a one-operation-per-user rule, while §8.1 separately caps active mutations and active uploads and rejects concurrent requests with 429. The standard should explicitly connect this with client queueing/retry behavior under high latency when responses may be delayed or dropped.

3. **Offline-first architecture lacks explicit state-machine standards**
   IndexedDB queueing is specified (§3.5), but there is no governed offline state model defining what is available offline, what queues, what blocks until online, and what requires fresh authority-layer context.

4. **Governance token flow is not reflected in this standards document**
   The standards cover authority-layer resolution and write ordering, but do not explicitly include governance token lifecycle requirements for high-stakes vault writes. The document should reference this requirement directly or point to the authoritative governance spec.

5. **CSS blur/shadow rule in §13.6 needs rationale**
   The rule is appropriate for constrained devices, but adding one line of rationale would improve enforceability and reduce workaround behavior.

6. **Dead-letter queue rule (§12.3) has no retention policy**
   Alerting and manual retry are defined, but retention and deletion policy for dead-letter entries is not. Governance-sensitive failures need explicit retention and audit handling.

7. **No code standard for access-tier propagation**
   Access tiers are referenced at edge level (§7.5), but there is no coding standard for how access tier is represented and propagated through the request lifecycle.

## Open Questions — Pending ADR

The following items are referenced in standards documents by OQ number. A formal ADR must be filed in the ADR
registry for each before the associated requirement can be promoted from SPECIFIED to ENFORCED.

- **OQ-001** (`specs/general/offline-state-machine.md`): Quantitative thresholds — latency 3s, IndexedDB
  cap 20 MB, retry limit 3 — established 2026-06-18 review session; not yet traced to a formal ADR.

- **OQ-002** (`docs/standards-handbook.md` §3.1.1): 429 client-behavior rules (queuing, retry schedule,
  Retry-After handling) — established 2026-06-18 review session; not yet traced to a formal ADR.

- **OQ-003** (`docs/standards-handbook.md` §8.3): Dead-letter retention periods (90 days
  governance-sensitive, 7 days non-governance) — established 2026-06-18 review session; not yet traced.

- **OQ-004** (`docs/standards-handbook.md` §1): Governance token lifecycle (minting, propagation,
  validation per layer); ADR needed to make the product-architecture cross-reference normative.

- **OQ-005** (`docs/standards-handbook.md` §1): Access-tier resolution and propagation rules; ADR
  needed to make the requirement normative.

- **OQ-006** (`docs/python-standard.md`): All normative requirements in the Python standard (package
  manager, toolchain, enforcement rules); document is SPECIFIED-pending-ADR until formal ADR is filed.

- **OQ-007** — canonical statement; `docs/standards-catalog.md` (Trademark rule), `AGENTS.md`, and
  `.github/copilot-instructions.md` each hold only a one-line pointer back to this entry, not a
  restatement:

  **Amended 2026-09-10 (owner ruling): the base rule now permits this repository
  to name itself.** `sparxstar-code-conformance` may appear anywhere — prose,
  filenames, comments, examples — because a repository cannot document its own
  reusable workflows without saying what to call them. Every OTHER product or
  repo name remains prohibited outside the carve-out below, and the carve-out's
  scope is unchanged by this amendment. Applied to `docs/standards-catalog.md`
  (Trademark rule) and both statements in `AGENTS.md`. Still not traced to a
  formal ADR.

  Carve-out to the "no other product/repo names" rule. **Scope: the exemption covers repository names,
  secret/variable names, and tag pins together — it is not limited to bare repository names.** It
  applies in exactly three places: `docs/platform-setup/` (real cross-repo `uses:` integration
  syntax — workflow calls, secret names, tag pins), `caller-templates/` (this repo's own copy/paste
  `uses:` blocks for its reusable workflows — same reason), and the "Reference repositories" section
  of `.github/copilot-instructions.md` (the MCP repos Copilot must fetch by exact identifier to
  review a PR). All three are operational content, not standards prose, and are meaningless — or
  non-functional — without these exact identifiers. Applied to all three governing documents on
  2026-07-09 during platform-governance-setup doc review; `caller-templates/` added the same day
  after review found it was already exempt in practice (it predates this OQ and was never flagged)
  but missing from the carve-out's own text. Not yet traced to a formal ADR. Until ratified, treat
  the carve-out as scoped strictly to these three named locations and not precedent for naming
  other products elsewhere in this repo.

  **`SETUP.md` (2026-09-10):** a consumer-facing setup router was added at the repo root naming
  five other governance repos. Under the amended base rule that is not permitted at root, and it
  was NOT added to the carve-out — the carve-out stays at three locations. The file was moved to
  `docs/platform-setup/SETUP.md` instead, which is already carved out for exactly this content.
  The root pointer to it in `README.md` names no repository but this one.

- **OQ-008** (`docs/standards-handbook.md` §0.4, `docs/css-standard.md` §6.2): First-screen page weight
  and platform fonts. Owner ruling, 2026-11-04, recorded platform-wide (owner decision on scope,
  2026-11-06). Not yet traced to a formal ADR.
  - **Page weight:** 100 KB compressed for the whole first screen of any user interface. Web fonts and inline
    SVG count inside the 100 KB. No images on the first screen; small inline SVG icons are allowed.
  - **Primary font:** Inter, shipped as ONE subsetted WOFF2 file. The subset covers Latin, Latin
    Extended, and the characters African orthographies need. Rendering of ŋ, ɲ, ɛ, ɔ and
    tone-marked vowels is verified, and the subset's size is reported in the PR that adds it.
  - **Fallback fonts:** Google Sans and Fira are approved platform fonts, used only where Inter
    cannot cover a character. Any such use is reported in the PR.
  - **Excluded:** Noto is not used.
  - **Loading:** `font-display: swap`, so text shows immediately while the font loads.
  - **Size measure (owner ruling, 2026-11-06):** the 100 KB is **compressed** size, as sent over
    the network.
  - **Open:** the ruling does not name a CI gate; each product's own plan sets when its gate starts.

## What This Implies for the Platform

- This document should be published to a central standards repository so rules can be consumed and automated consistently.
- CI enforcement in §13 is the key part of the developer loop. Mechanical violations should be blocked in CI so review focuses on architecture and correctness.
- The audio-duration policy should be resolved before publication to avoid hard-coding the wrong default behavior across downstream repositories.
- If version 1.0 is intended as normative law, a clear versioning and propagation policy should be defined for dependent repositories.

## One Question Before This Is Considered Final

The document scopes to WordPress + PHP as the reference implementation. The JavaScript section applies broadly, but there is no Python-specific section for MCP services.

**Question:** Is Python in scope for this document, or should it be governed by a separate standard?

If Python services process audio and governed jobs, async job rules, bounded execution, and no-silent-failure expectations likely apply; however, there are no Python-specific enforcement rules. This should be explicitly scoped in or scoped out.

---

## OQ-009 — Composer lock regeneration: which Composer version is authoritative?

**Status:** OPEN — owner ruling recorded 2026-11-13, pending ADR.

**Context.** Composer's `Locker::getContentHash()` includes the whole `extra`
object, so any metadata edit under `extra` invalidates the committed lock hash.
Regenerating is routine; regenerating *with the wrong Composer* is not, because
`plugin-api-version` is rewritten as a side effect. That field records
`PluginInterface::PLUGIN_API_VERSION`, which is bumped only when the plugin API
changes, so it cannot be derived from the Composer version by pattern — verified
against the release artifacts: 2.8.12 writes `2.6.0`, 2.9.8 writes `2.9.0`.

**Owner ruling, 2026-11-13.** Lock regeneration uses the Composer release whose
plugin API version equals the `plugin-api-version` recorded in the lock being
regenerated, read from the lock rather than assumed. Recorded in
`docs/php-wordpress-standard.md` §10.3 as SPECIFIED.

**Open for the ADR to settle:**

1. Should the platform instead pin one Composer version for every repo, making
   `plugin-api-version` uniform and this rule unnecessary?
2. Should a CI gate enforce the `content-hash`-only diff, and in which job? The
   check is cheap (compare the lock's changed keys against an allowlist) but needs
   a home.
3. Should the pinned version be declared in each repo (`config.platform`, a
   toolchain file) so CI and contributors resolve it the same way, rather than
   each reader inspecting the lock?

## OQ-010 — Internationalization Code Conformance Standard: source ADR is Proposed

**Status:** OPEN — assignment closed 2026-12-07; source ADR not yet Accepted.

**Context.** [`docs/internationalization-standard.md`](docs/internationalization-standard.md)
implements ADR-064 decision 7 in the architecture governance registry. ADR-064 records
the owner's rulings of 2026-12-06 but its status is Proposed, because the policy it
adopts is still a Draft awaiting approval. The owner assigned the standard to this
repository on 2026-12-06.

**Current treatment.** Every rule is SPECIFIED. No rule may be promoted to ENFORCED
until ADR-064 is Accepted and a shared workflow checks the rule.

**Assignment closed, 2026-12-07 (owner instruction).** The standard is retained as
merged. Its scope is not expanded. No tooling, enforcement mechanism or design
requirement is added under this assignment. Existing approved accessibility,
security and coding requirements still apply.

**Open questions:**

1. ADR-064 is Proposed. The standard's rules have no Accepted source until it is
   Accepted.
2. Touch-target size is unresolved and is left to the organization's design
   standards initiative. The documents disagree today: Foundational Principle 2
   in `docs/standards-catalog.md` says 48 px; `docs/css-standard.md` §4 and
   `docs/wordpress-plugin-standards.md` §8 say 44 × 44 px; and `css-standard.md`
   cites WCAG 2.5.5, which is a Level AAA criterion (the Level AA criterion in
   WCAG 2.2 is 2.5.8). This repository leaves the text as it was until that
   initiative decides.
3. The normalization form for derived values (I18N-004) is set by the governing
   contract or specification. None is recorded yet.

**Technical deficiencies (recorded, not scheduled):**

1. No shared workflow checks any I18N rule; all are SPECIFIED.
2. `WordPress.WP.I18n` in `config/phpcs/starisian-strict.xml` checks text domains,
   literals, placeholders and translator comments, but not hardcoded strings. It
   runs only where a consuming repository's phpcs config includes it.
3. No shared ESLint rule checks internationalization in JS/TS.
4. No shared Stylelint rule checks logical properties (I18N-012). No core rule can
   tell which physical `left` or `right` depends on writing direction.
5. No shared accessibility gate ships (Catalog #7), so the axe-core language rules
   (I18N-013) and WCAG 2.2 AA checks (I18N-015) run only where a repository runs
   axe-core itself.
6. No check covers Unicode normalization, collation, date handling or money
   arithmetic (I18N-003, I18N-004, I18N-009 to I18N-011).
