# Internationalization Code Conformance Standard

**Version:** 0.1
**Status:** SPECIFIED. No rule in this document is wired into CI yet.
**Source:** ADR-064 decision 7 in the architecture governance registry (Proposed; it records the
owner's rulings of 2026-12-06). See OQ-010 in `QUESTIONS.md`.
**Scope:** Code-level internationalization in every repository governed by these standards.

---

## Scope

This standard holds only:

- coding requirements;
- prohibited coding practices;
- applicable automated checks;
- test requirements;
- conformance evidence.

It does not hold the following. Each has its own home, as ADR-064 decision 6 assigns:

| Not in this standard | Where it lives |
| :---- | :---- |
| Public internationalization commitments | The public platform policy |
| Architectural decisions and cross-repository responsibilities | The architecture governance registry |
| Language identifiers and data representation exchanged across interfaces | The contracts registry |
| Product language support and product-internal data models | The product specification registry |
| Server, database and infrastructure behavior | The infrastructure contract specification |

Linguistic governance and translation approval procedures are also outside this standard.

Where this standard and one of those homes seem to conflict, the other home governs its subject. Report
the conflict; do not edit around it.

All rules in the [Standards Handbook](standards-handbook.md) apply in full.

---

## How to read the rules

- (M) is a mandatory practice. (X) is a prohibited practice.
- Every rule names its **verification**: an automated test, static analysis or a documented review.
- Every rule has a matrix ID (`I18N-NNN`) in [`CI-Enforcement-Matrix.md`](../CI-Enforcement-Matrix.md).
- A rule verified by **documented review** is met when the pull request records that the reviewer
  checked it. See [Conformance evidence](#13-conformance-evidence).
- **Dependencies.** No rule here selects a library. Adding an internationalization library, lint plugin
  or test tool to meet a rule needs vendor approval first.

---

## 1. Externalized strings — I18N-001

- (M) Every user-facing string comes from a translation resource through the stack's
  internationalization API. In WordPress, use `__()`, `_e()`, `esc_html__()`, `esc_attr__()` and their
  context and plural forms, with the plugin's text domain.
- (M) Every string a translator sees can be translated as a whole sentence.
- (X) Hardcoded user-facing strings in templates, components, error messages or notifications.
- (X) Building a sentence by joining translated fragments. Use one string with placeholders.
- (X) Translating a variable or a computed string. Translation functions take literal strings.

**Verification:**

- PHP: static analysis. `WordPress.WP.I18n` ships in `config/phpcs/starisian-strict.xml`. It checks text
  domains, literal arguments and placeholders. It does not find hardcoded strings. It runs only where the
  consuming repository's phpcs config includes it (the same pattern as PHP-004).
- JS/TS: documented review. No shared ESLint rule ships.
- All stacks: documented review for hardcoded strings.

---

## 2. Text encoding — I18N-002

- (M) Source files, translation resources, HTTP bodies and generated files are UTF-8.
- (M) Code that creates tables or declares a character set declares UTF-8. For MySQL and MariaDB this
  is `utf8mb4`. In WordPress, use `$wpdb->get_charset_collate()`.
- (X) Declaring `utf8` (three-byte) in MySQL or MariaDB, Latin-1, or a platform-default encoding.

**Verification:** documented review, plus a test that stores and reads back a string with characters
outside the Basic Multilingual Plane.

---

## 3. Unicode-safe text processing — I18N-003

- (M) Text that people wrote is stored and returned as it was received. The original stays recoverable.
- (M) Length limits, truncation and cursor logic count user-perceived characters (grapheme clusters).
  In JS, use `Intl.Segmenter`. In PHP, use the `mb_*` or `grapheme_*` functions.
- (M) Case changes on user text use locale-aware functions.
- (X) Byte-oriented string functions (`strlen`, `substr`, `strtolower` and similar) on user text.
- (X) Silently removing diacritics, combining marks or tone marks from user content. Silently
  transliterating or translating it.
- (X) Truncating inside a grapheme cluster, which splits a base letter from its marks.

**Verification:** documented review, plus tests with fixtures that contain combining marks, tone-marked
vowels, characters outside the Basic Multilingual Plane, and a right-to-left script.

---

## 4. Unicode normalization — I18N-004

Normalization rules depend on what the value is for.

| Value | Rule |
| :---- | :---- |
| Original content | (M) Store and return it as received. (X) Apply a compatibility form (NFKC, NFKD) to it. |
| Derived values for storage keys, search, comparison and indexing | (M) Normalize with the form the governing contract or specification names. Keep the original beside it. |
| Equality checks | (M) Normalize both sides to the same declared form before comparing. |

- (M) The form a derived value uses is declared once in code, as a named constant or configuration.
- (M) Compatibility forms appear only in derived values that are never shown or returned as content.
- (X) Normalizing without a declared form. (X) Comparing strings in two different forms.

**Verification:** documented review, plus a test that a value written and read back still matches the
original byte for byte, and a test that two canonically equivalent inputs compare equal.

---

## 5. Language identifiers — I18N-005

- (M) Code that stores, sends or compares a language or locale uses BCP 47 tags.
- (M) Keep a script subtag where the same language is written in more than one script.
- (M) Compare tags case-insensitively, or canonicalize them first.
- (X) Ad-hoc language codes, display names used as identifiers, or tags assembled by string joining
  without validation.

**Verification:** tests that reject malformed tags and keep script subtags. The data format at an
interface is set by the contracts registry, not here.

---

## 6. Language is not location or jurisdiction — I18N-006

- (X) Deriving nationality, residence, currency, religion or legal jurisdiction from a language or
  locale.
- (X) Treating geography as conclusive evidence of jurisdiction. It may be one input.
- (X) Requesting precise location only to choose a language or locale.

**Verification:** documented review.

---

## 7. Locale-aware formatting — I18N-007

- (M) Numbers, dates, times, lists, units and currency display use the runtime's locale APIs (`Intl.*`
  in JS; `wp_date()` and `number_format_i18n()` in WordPress; the `intl` extension in PHP where it is
  available).
- (X) Hand-built formatting: fixed decimal or thousands separators, hardcoded AM/PM, fixed date order.

**Verification:** documented review, plus tests that format the same value in two locales with
different separators and date order.

---

## 8. Plurals and grammar — I18N-008

- (M) Messages with a count use plural-aware APIs. In WordPress, use `_n()` and `_nx()`. In JS, use an
  ICU MessageFormat-compatible mechanism or `Intl.PluralRules`.
- (M) Placeholders are numbered or named so translators can reorder them.
- (M) A string with placeholders or an unclear meaning has a translator comment
  (`/* translators: ... */` in WordPress).
- (X) Choosing singular or plural with `count === 1` or a similar test.

**Verification:**

- PHP: static analysis. `WordPress.WP.I18n` checks placeholders and translator comments, with the same
  scope limit as I18N-001.
- JS/TS and plural selection logic: documented review.

---

## 9. Sorting — I18N-009

- (M) Text sorted for people uses locale-aware collation (`Intl.Collator` or `localeCompare` with an
  explicit locale in JS; `Collator` in PHP where the `intl` extension is available).
- (X) Byte or code-point order for user-visible sorting.

**Verification:** documented review, plus a test that sorts words with diacritics in a named locale.

---

## 10. Dates and times — I18N-010

- (M) Actual instants are stored and exchanged in UTC.
- (M) Calendar-only dates and local schedules are stored without time-zone conversion.
- (M) Conversion to local time happens only at display.
- (X) Logic that depends on the server's or client's default time zone.
- (X) Applying a time-zone conversion to a calendar-only date.

DIST-002 (the server is the authority for ordering timestamps) still applies.

**Verification:** documented review, plus tests that run under at least two time zones, including one
with a negative offset.

---

## 11. Money — I18N-011

- (M) Amounts use integer minor units or an exact decimal type.
- (M) Every amount carries its ISO 4217 currency code.
- (M) Arithmetic does not depend on the locale.
- (X) Binary floating point for amounts. (X) Treating locale formatting as currency conversion.

**Verification:** documented review, plus tests for rounding and for an amount in a currency with no
minor unit.

---

## 12. Direction, markup and accessibility — I18N-012 to I18N-016

### I18N-012 Writing direction

- (M) Direction-dependent layout uses CSS logical properties and values (`margin-inline-start`,
  `padding-inline-end`, `inset-inline-start`, `text-align: start`).
- (M) Pages set `dir`. Content of unknown direction, such as user-generated text, uses `dir="auto"`.
- (M) Icons with a directional meaning mirror in right-to-left layouts.
- (X) Physical `left` and `right` for layout that must follow writing direction.

**Verification:** documented review, plus a right-to-left rendering test where a product supports a
right-to-left language. The shared `stylelint-config` has no logical-properties rule. A core rule cannot
tell which `left` or `right` depends on direction, and a plugin needs vendor approval.

### I18N-013 Language markup

- (M) `<html lang>` carries the page's BCP 47 tag.
- (M) Content in a different language carries its own `lang`.

**Verification:** automated test. The axe-core rules `html-has-lang`, `html-lang-valid` and
`valid-lang` cover this where a repository runs axe-core. No shared accessibility gate ships
(Catalog #7).

### I18N-014 Offline translation resources

- (M) A feature that works offline has the translation resources it needs offline.
- (M) A missing translation falls back to the source-language string, never to a key or an empty string.

**Verification:** an end-to-end test that loads the feature offline in a non-source locale.

### I18N-015 WCAG 2.2 Level AA

- (M) User-interface code meets WCAG 2.2 Level AA.
- (M) Touch targets meet the 48 × 48 CSS pixel floor in [Foundational Principle 2](standards-catalog.md).
  This exceeds WCAG 2.2 success criterion 2.5.8 (Target Size, Minimum).

**Verification:** automated axe-core tests in end-to-end runs, plus documented review for criteria
that automation cannot check (keyboard completeness, focus order, meaningful labels).

### I18N-016 Localization tests

A repository with user-facing text has tests that cover:

- (M) a missing translation, which falls back to the source language;
- (M) strings longer than the source language, without clipping or overlap;
- (M) a script with combining marks;
- (M) a right-to-left script, where the product supports one.

**Verification:** documented review that the tests exist and run in CI.

---

## 13. Conformance evidence

- (M) A pull request that changes user-facing text, formatting, sorting, dates, money or layout states
  which `I18N` rules apply.
- (M) For a rule verified by documented review, the pull request records the reviewer's check.
- (M) For a rule verified by a test or static analysis, the CI run is the evidence.
- (M) An exception names the rule, the reason, an expiry date and the approval.

---

## 14. Enforcement status

Every rule is `SPECIFIED`. A rule moves to `ENFORCED` only in the pull request that ships a reusable
workflow that checks it, per the honesty rule in [`CI-Enforcement-Matrix.md`](../CI-Enforcement-Matrix.md).

---

Version: 0.1 | Starisian Technologies | December 2026

Applies to: All code governed by Starisian Technologies standards.
