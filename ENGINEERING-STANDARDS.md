Starisian Technologies Engineering Standards v2
===============================================

**Enterprise Implementation Specification**

* * * * *

## Scope and governing references

This document covers engineering mechanics. WordPress APIs, VIP guidance and
multisite practices apply only to the WordPress lane. Use the current scoped
runtime requirements and adopted ADRs for superseded runtime and namespace
examples. In particular, ADR-023 governs the WordPress floor for
ability-registering repositories and ADR-028 governs the PHP namespace.

Platform boundaries for request context and authorization, and the
platform-wide Africa-first, offline-first and commercialization obligations,
live in the architecture governance registry's legacy engineering policy record (`docs/legacy-engineering-policy.md`).
That record received them from §§1, 7, 8, 16 and 20 of this
document, which now point to it instead of restating them. ADR-047 limits where
the request-context and authorization dependencies apply. Product-family
standards govern product behavior and capture profiles under ADR-035.

1\. Engineering Principles (Non-Negotiable)
-------------------------------------------

These do not change with tools, frameworks, or vendors.

-   Code is written as if it will be **licensed, audited, sold, and maintained by strangers**

-   **Correctness over speed** --- broken fast systems cost more than slow correct ones

-   **Global scope is hostile** --- everything must be explicitly namespaced or prefixed

-   **Platform independence where possible, platform optimization where necessary**

-   **Africa-first and offline-first:** the obligations are in the architecture governance registry's legacy engineering
    policy record (`docs/legacy-engineering-policy.md`)

* * * * *

2\. Standards Classification
----------------------------

All rules fall into one of four categories:

### Mandatory (M)

Must be followed. Violations block merge.

### Preferred (P)

Strong default. Deviations require justification.

### Situational (S)

Used when context applies.

### Prohibited (X)

Never allowed.

* * * * *

3\. Language & Runtime Standards
--------------------------------

### PHP

-   (M) PHP within the supported window in [docs/php-wordpress-standard.md §1.1](docs/php-wordpress-standard.md)

-   (M) `declare(strict_types=1);`

-   (M) PSR-1, PSR-4, PSR-12

-   (X) PSR-2 (deprecated)

-   (P) readonly properties/classes where appropriate

-   (S) enums for domain modeling

-   (S) fibers only with documented use case

### WordPress

-   (M) WordPress 7.2+

-   (M) PSR is the primary PHP standard. Where a PSR requirement would break WordPress compatibility, the WordPress VIP
    coding standard takes precedence only as narrowly as necessary, without weakening security or code quality (ADR-069)

-   (M) Multisite-first architecture --- never retrofitted

-   (M) All code network-aware from inception

### Architecture

-   (M) Business logic isolated from WordPress-specific code

-   (M) Platform adapters/interfaces for portability

-   (P) Laravel / C# / external services supported via abstraction layers

* * * * *

4\. Namespacing & Prefixing
---------------------------

### Namespaces

-   (M) `Starisian\Sparxstar\{Product}\…` for new and materially touched code (ADR-028)

-   (X) Abbreviations or deviations

### WordPress Global Scope

-   (M) All globals prefixed:

    -   functions

    -   hooks

    -   CPTs

    -   taxonomies

    -   meta keys

    -   options

    -   DB tables

Global identifiers MUST carry the tier prefix set by ADR-016 §3, as amended by ADR-028:

| Identifier | Pattern |
| --- | --- |
| Functions | `spx_` prefix (ADR-016, Manifest Protocol) |
| Hooks (`do_action()`, `apply_filters()`) | `sparxstar_{product}_{event}` |
| DB tables | `{$wpdb->prefix}sparx_{product}_{name}` |
| CPTs, taxonomies, meta keys, options | `sparx_{product}_{name}` |

The PHP class-name prefix is not settled (ADR-028 leaves it open), so this
standard does not set one.

-   (X) Unprefixed global identifiers

* * * * *

5\. Static Analysis & Linting
-----------------------------

### Static Analysis

-   (M) PHPStan Level 5 minimum

-   (P) Level 8+ for core systems

-   (M) No suppression without:

    -   inline reason

    -   linked issue or remediation plan

### Linters (Report Mode Only)

-   (M) PHPCS (VIP + PSR-12)

-   (M) ESLint

-   (M) Stylelint

-   (M) HTMLHint

-   (M) markdownlint

-   (M) JSON linting

-   (X) Auto-fix in CI

-   (M) Lint failures block merge

* * * * *

6\. Stack Awareness (Production Model)
--------------------------------------

### Production Stack

The production stack, including CDN, edge, web server, cache and database, comes
from the platform's approved list (Platform Security Standard §5.2). No
repository chooses its own vendor or provider.

### Rule

-   (M) Code must **not break caching, proxying, or edge behavior**

-   (P) Code should be aware of upstream/downstream layers

-   (S) Must degrade gracefully when layers are absent (local/dev)

* * * * *

7\. First-Party SDKs
--------------------

These are **organization-wide primitives**, not optional plugins.

### Governance SDK

-   (M) Used for device, network, and environment context

-   (X) Custom device fingerprinting

-   (M) Frontend error reporting through the governance SDK

### Authentication SDK

-   (M) Trust identity issued by the auth SDK

-   (X) Custom frontend auth systems

-   (X) Direct use of `wp_set_auth_cookie()` for frontend users

### Audio Capture SDK

-   (M) All recording via the approved audio capture SDK

-   (X) Raw MediaRecorder implementations

* * * * *

8\. Africa-First Performance Model
----------------------------------

The network, device, offline and sync obligations are in the architecture governance registry's legacy engineering
policy record (`docs/legacy-engineering-policy.md`).

* * * * *

9\. PWA Requirements
--------------------

-   (M) App shell architecture

-   (M) Service worker

-   (P) Installability

-   (S) Push notifications (phase-based)

* * * * *

10\. Media & Uploads
--------------------

### Uploads

-   (M) TUS required for:

    -   large files

    -   unreliable network flows

    -   user-generated content

### Processing

-   (M) FFmpeg (sandboxed)

-   (M) ImageMagick (sandboxed)

-   (X) User-controlled execution parameters

### Storage

-   (M) Abstracted storage layer

-   (M) Object storage from the platform's approved list (Platform Security Standard §5.2)

-   (X) Hardcoded storage URLs

* * * * *

11\. Multisite Requirements
---------------------------

-   (M) Network-aware from line one

-   (M) Proper use of:

    -   `$wpdb->prefix`

    -   `get_option()` vs `get_site_option()`

### Lifecycle

-   (M) Activation handles all sites

-   (M) New site creation initializes automatically

* * * * *

12\. Database Standards
-----------------------

-   (M) Prepared statements only

-   (M) Sanitized queries

### Storage Strategy

-   CPT → content

-   Custom tables → high-volume/structured data

-   Redis → cache/transient

### Rule

-   (P) Use `dbDelta()` for standard schema management

-   (S) Versioned migrations allowed when justified

* * * * *

13\. Data Handling & Security
-----------------------------

### Core Principle

**Sanitize → Validate → Escape (in that order)**

-   (M) Sanitize input

-   (M) Validate domain logic

-   (M) Escape output

### Functions

-   `sanitize_text_field()` → machine data

-   `wp_kses_post()` → human content

-   `esc_*()` → output context

* * * * *

14\. Geo & Privacy
------------------

-   (M) Geolocation provider from the platform's approved list (Platform Security Standard §5.2)

-   (M) IP anonymization (last octet zeroed)

-   (X) Trusting user-supplied location blindly

* * * * *

15\. Testing Strategy
---------------------

-   (M) Test categories follow the repository's actual responsibilities and risks (Definition of Completeness §20). Not
    every category applies to every repository.

-   (M) Test tooling follows the lane profile in [docs/STD-TOOLCHAIN-001.md](docs/STD-TOOLCHAIN-001.md) (ADR-019,
    Proposed): PHPUnit for PHP, Vitest for standalone JavaScript and TypeScript, Playwright with axe-core where a
    repository has a user interface

-   (S) Puppeteer for automation tasks

* * * * *

16\. Commercialization Standards
--------------------------------

The commercialization obligations are in the architecture governance registry's legacy engineering policy record
(`docs/legacy-engineering-policy.md`). This section sets how
Starisian Technologies' own source files meet the license-header obligation.
ADR-068 makes the organization's proprietary-license repository the
authoritative source for the license text and headers.

-   (M) Every Starisian Technologies source file carries the proprietary license header defined in `LICENSE_HEADER.md`
    in that repository, from its applicable approved release (ADR-068). The wording is defined there only; this document
    does not restate it.

-   (M) Primary source files use the Full header. Secondary and supporting files, such as helpers, configuration and
    templates, use the Short header.

-   (M) Change only the comment delimiters for the file's language, never the wording.

-   (M) The header comes first in the file, before imports, docstrings and directives. Two exceptions: a shebang stays
    on line 1, and a PHP file keeps its opening `<?php` line first.

-   (M) No SPDX identifier, GPL, BSL or other license header on Starisian Technologies' own files.

-   (X) The proprietary header on third-party, vendored or generated material. Those keep their upstream notices.
    Separately licensed repositories and approved exceptions follow ADR-068 decision 4.

-   Files that cannot hold comments, such as JSON, are covered by the license file alone. `LICENSE_HEADER.md` lists the
    remaining exemptions.

* * * * *

17\. Documentation
------------------

-   (M) DocBlocks for all public interfaces

-   (P) Generated reference documentation

-   (M) Manual documentation for:

    -   architecture

    -   integrations

    -   operational procedures

* * * * *

18\. Release Engineering
------------------------

### Single Source of Truth

-   (M) One canonical version source

### Automated Release Pipeline

For an applicable release candidate under ADR-053 through ADR-055, complete these checks and artifact preparation steps before publication:

1.  Validate version consistency

2.  Run lint suite

3.  Run full test suite

4.  Build/minify assets

5.  Generate translations

6.  Package distribution

7.  Generate checksums

8.  Publish through the approved release-please process after applicable review and release authorization

-   (M) All steps required

-   (X) Manual releases

* * * * *

19\. Enforcement Model
----------------------

-   (M) A pull request merges only when CI is green and it has zero unresolved review threads (ADR-037). Lint, test and
    static-analysis failures fail CI.

-   (M) Exceptions carry the fields required by Definition of Completeness §43 and are approved as ADR-069 requires.
    Coding agents do not create exceptions.

* * * * *

20\. The Short Version (Operational)
------------------------------------

-   Modern PHP only

-   WordPress VIP when applicable

-   PSR everywhere else

-   Prefix everything global

-   Multisite first

-   Offline-first always

-   2G-first design

-   Use organization-wide SDKs (governance, auth, audio capture)

-   No silent failures

-   No hidden dependencies

-   Every line commercial-ready

* * * * *

Final Positioning
-----------------

This is no longer a "coding standard."\
This is a **platform contract**.

It defines:

-   how systems behave

-   how data flows

-   how users are supported

-   how products scale commercially

If enforced, this creates:

-   predictable engineering output

-   faster onboarding of new developers

-   reduced long-term maintenance cost

-   real enterprise credibility
