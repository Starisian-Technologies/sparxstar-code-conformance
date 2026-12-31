# Adopting Reusable Workflows from Coding Standards

Every product repo calls reusable workflows from the coding-standards repo
instead of writing its own CI checks. This keeps enforcement consistent
and means a standard update fixes every repo at once.

> **Already using these workflows?** Go to ["Upgrading a product repository to v4"](#upgrading-a-product-repository-to-v4).

## Source repo

`Starisian-Technologies/sparxstar-code-conformance`
(public — no auth needed to call reusable workflows)

## How to add a reusable workflow

Create one file in your repo: `.github/workflows/standards.yml`

This single file can call one or more reusable workflows. You don't need
a separate workflow file per check — one file, multiple jobs.

> **Pin an exact release tag in every example below.** `vX.Y.Z` in the
> examples stands for the latest release tag of this repository; look it up
> (see "Pin an exact release tag") and never copy a number from a document.
> Never `@main`, never the frozen `@v1` alias.

```yaml
# .github/workflows/standards.yml
name: Platform Standards

on:
  pull_request:
  push:
    branches: [main]

jobs:
  pnpm:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/pnpm-enforcement.yml@vX.Y.Z
    with:
      enforcement_mode: gate

  # Additional domain workflows (PHP, JS, CSS, formatting, etc.) will be added
  # to this repository over time. Add their jobs here once they exist under
  # .github/workflows/ in this repo.
```

## Which jobs to include

Not every repo needs every job. Include only what applies:

| Job | Workflow | Include when |
|---|---|---|
| `pnpm` | `pnpm-enforcement.yml` | Repo has a `package.json` |
| `php` | `php-enforcement.yml` | Repo has PHP code |
| `react` | `react-enforcement.yml` | Repo is a standalone React app |
| `node` | `node-enforcement.yml` | Repo is a standalone Node/TS service |
| `css` | `css-enforcement.yml` | Repo has CSS or stylesheets |
| `media` | `media-enforcement.yml` | Repo records, uploads, or processes audio/video |
| `changes` | `changed-paths.yml` | **Always** — first job; gates every other job (CI cost rules) |
| `credentials` | `credential-policy.yml` | **Always** — every repo (ADR-056; also checks the CI cost rules) |
| `registry-access` | `verify-registry-access.yml` | Repo reads a platform registry — own file, template `caller-templates/registry-access.yml`; [procedure](cross-repo/cross-repo-access-and-installation.md#verify-registry-access) |
| `analyze` | `caller-templates/codeql.yml` | Repo has CodeQL-supported code (CI cost rules: PRs + weekly, not on push) |
| `js` / `css` / `formatting` / `markdownlint` | `js-standards.yml`, `css-standards.yml`, `formatting.yml`, `markdownlint.yml` | ESLint + `tsc`, Stylelint, Prettier, markdownlint — template `caller-templates/standards-lint.yml`, self-test `lint-workflows-self-test.yml` |

PHP-only repos (no JS) skip the `react`, `node`, and `css` jobs.

Retired (owner ruling, 2026-11-25; no repository called them):
`php-standards.yml` (use `php-enforcement.yml`), `wp-plugin-check.yml` and
`full-quality-gate.yml`. The rules they covered are listed in
`CI-Enforcement-Matrix.md` with their current status.
JS/React repos (no PHP) skip the `php` job.

---

## Upgrading a product repository to v4

For the coding agent or person moving one product repository from v3 to v4. Do
all of it in one pull request in that repository. Nothing changes there until
its pin moves.

v4 checks code with current stable tools. It also makes the shared PHPCS
rulesets run: before v4 they stopped before checking any file, so expect PHP
findings nobody has seen.

### Upgrade steps: every repository

1. Look up the latest release tag ("Pin an exact release tag"). Set it on every
   `uses:` line that calls this repository, and in `contract_ref`.
2. If a gate now fails on existing code, follow "Advisory first, gate when
   clean". Do not disable a check or add an exception to get past it.

### Upgrade steps: PHP and WordPress

1. Confirm that production runs WordPress 7.2 or later. Earlier versions do not
   support PHP 8.6. If you cannot confirm it, ask the owner before merging.
2. Set `php-version: '8.6'` on the `php-enforcement.yml` job. An explicit older
   value overrides the new default.
3. In `composer.json`, set `require.php` to `>=8.5` and raise the direct
   development tools to the versions in the
   [`wp` profile](standards/profiles/wp/v1/manifest.json). Keep
   PHP_CodeSniffer on 3.x; the WordPress standards do not support 4. Run
   `composer update` and commit `composer.lock`.
4. If the repository uses a shared ruleset, run the autofixer, commit the result
   on its own, then fix what remains by hand:

   ```bash
   vendor/bin/phpcbf --standard=vendor/starisian-technologies/coding-standards/config/phpcs/starisian-autofix.xml src/
   ```

   Fix findings under `WordPress.DB` and `WordPress.Security` in the code; never
   silence them.

### Upgrade steps: JavaScript, React and Node

1. Raise the tools to the versions in the profile for the repository type:
   [`standalone-react`](standards/profiles/standalone-react/v1/manifest.json),
   [`standalone-node`](standards/profiles/standalone-node/v1/manifest.json) or
   [`wp`](standards/profiles/wp/v1/manifest.json). Keep TypeScript on 6.x;
   `typescript-eslint` does not support 7.
2. Set `node-version: '26'` in the caller, and `packageManager` to an exact
   pnpm 12 release.
3. Move everything under `pnpm` in `package.json`, such as `overrides`, to
   `pnpm-workspace.yaml`. pnpm 12 ignores the old place and only warns, so
   security overrides left there stop working. Run `pnpm install`, commit
   `pnpm-lock.yaml`, and check that each override still applies.
4. If the ESLint config loads `eslint-plugin-react`, `eslint-plugin-jsx-a11y` or
   `eslint-plugin-import` itself, wrap each in `fixupPluginRules` from
   `@eslint/compat`, as the
   [React example](fixtures/react-enforcement/pass/eslint.config.mjs) does. The
   shared config already does this.

### Upgrade steps: done when

The standards workflow is green on the new pin, it shows no
PHP-VER-001 warning, and the pull request lists any finding left open. To roll
back, revert the pull request.

---

## Adopting these workflows in your repo

This section takes a repo from nothing to an enforcing pull request. If you
follow it top to bottom and your repo type is listed, you do not need to read
any other file in this repository.

### Before you start

Confirm two things:

- You know your **repo type**. Pick exactly one:
  - `wp-plugin` — a WordPress plugin or mu-plugin (PHP).
  - `standalone-react` — a React app or component library (TypeScript/JS).
  - `standalone-node` — a Node service or library, no React (TypeScript/JS).
- You have looked up the **latest release tag** of `sparxstar-code-conformance`
  (see "Pin an exact release tag" below). You pin to it in step 2. Pinning to
  `@main` is not allowed.

### Step 1 — Copy the caller template for your repo type

Each repo type has a ready-made caller in `caller-templates/`. Copy the one
that matches your repo into your repo's `.github/workflows/` directory as
**`standards.yml`**:

| Your repo type | Copy this file | Into your repo at |
|---|---|---|
| `wp-plugin` | `caller-templates/standards-php-wordpress.yml` | `.github/workflows/standards.yml` |
| `standalone-react` | `caller-templates/standards-react.yml` | `.github/workflows/standards.yml` |
| `standalone-node` | `caller-templates/standards-node.yml` | `.github/workflows/standards.yml` |
| Documentation only (no application code) | `caller-templates/standards-docs.yml` | `.github/workflows/standards.yml` |

The template is the only file you add. You do not copy the enforcement
workflows themselves — they live here and your caller references them.

### Step 2 — Pin to an immutable patch tag and set the enforcement mode

Open the file you just copied. Two things must be set correctly:

1. **Every `RELEASE_TAG` placeholder is replaced with the latest release
   tag**, on each `uses:` line and in `contract_ref`. Look the tag up (see "Pin
   an exact release tag"); do not change it to `@main` or `@v1`.
2. **`enforcement_mode` is set to `advisory` for new consumers.** New repos
   start advisory (warn-only) so onboarding is never blocked by a gate the
   repo does not yet pass. Switch to `gate` only when all violations are
   resolved — see "Advisory first, gate when clean" below.

Do not leave `enforcement_mode` unset. The empty value falls back to a
deprecated legacy `mode` input that is scheduled for removal on 2027-01-01.

**Immutable pins never move on their own — plan for that.** Every current caller
template includes a `version-check` job (`version-drift-enforcement.yml`) that warns
when your pin falls behind the recommended patch tag and hard-fails if it drops below
the floor in `config/version-policy.yml`, regardless of `enforcement_mode`. Every
repository also copies `caller-templates/dependabot.yml` to `.github/dependabot.yml`
(required; see "CI cost rules" below). Its `github-actions` entry
understands any `uses: owner/repo@vX.Y.Z` line and opens a bump PR when an
upstream workflow you pin cuts a new release.

### Step 3 — Add the exceptions file (only if you need an exception)

If a specific rule cannot pass yet and you need a time-boxed waiver, create
`.standards/standards-exceptions.yml` in your repo root. Every exception entry
requires all six fields — a missing field or a past `expires` date **fails the
build closed**, on purpose:

```yaml
exceptions:
  - id: EXC-001                      # unique id for this exception
    rule: CSS-TYPE-001               # the rule id being waived
    reason: "Legacy theme uses px font sizes; migrating in Q3."
    owner: "@your-github-handle"     # who owns getting this fixed
    expires: "2026-09-30"            # ISO date; after this, the build fails
    approval: "ADR-019"              # the decision authorizing the waiver
```

If you have no exceptions, do not create this file. Its absence is fine and
means "no waivers."

### Step 4 — Commit, open a PR, and read the check

Commit the caller file (and the exceptions file if you added one), push, and
open a pull request. The enforcement workflow runs as a check on the PR.

- In `advisory` mode: the check passes, and any violations appear as warning
  annotations in the PR.
- In `gate` mode: the check fails the PR if any violation is found, with
  the rule id and the offending file/line in the log.

You are now enforcing. That is the whole adoption.

---

## Worked example: enforcing a wp-plugin repo end to end

This is the complete set of changes for a WordPress plugin repo, going from
no enforcement to a blocking gate.

**1. Copy the template.** Copy `caller-templates/standards-php-wordpress.yml`
to `.github/workflows/standards.yml` in your repo. After copying,
the file looks like this:

```yaml
name: Standards (PHP / WordPress)
on:
  pull_request:
  push:
    branches: [main]
jobs:
  php:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/php-enforcement.yml@vX.Y.Z
    with:
      repo_type: wp-plugin
      enforcement_mode: gate
    secrets:
      COMPOSER_RESOLVER_PRIVATE_KEY: ${{ secrets.COMPOSER_RESOLVER_PRIVATE_KEY }}
  css:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/css-enforcement.yml@vX.Y.Z
    with:
      repo_type: wp-plugin
      enforcement_mode: gate
    secrets:
      COMPOSER_RESOLVER_PRIVATE_KEY: ${{ secrets.COMPOSER_RESOLVER_PRIVATE_KEY }}
  media:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/media-enforcement.yml@vX.Y.Z
    with:
      repo_type: wp-plugin
      enforcement_mode: gate
    # media-enforcement.yml declares no secrets, so none are passed.
```

**2. Update pins and set advisory mode.** Update every `uses:` line to end in
the latest release tag, looked up as in "Pin an exact release tag". Set
every `enforcement_mode` to `advisory` for a new consumer — do not flip to
`gate` until violations are zero (see "Advisory first, gate when clean"
below). Set `repo_type` to `wp-plugin` everywhere.

**3. Clean up violations in advisory mode.** With `enforcement_mode: advisory`,
merge the caller file, let the gate run, and fix all reported violations.
Once violations are zero, switch each gate to `enforcement_mode: gate`
in a follow-up PR — that is the deliberate, recorded flip to blocking.

**4. Commit and open the PR.** Add `.github/workflows/standards.yml`,
push the branch, open the PR. The three jobs (php, css, media) run. In
`advisory` mode, a `font-size: 14px` in a stylesheet produces a warning
annotation — the job still passes so the PR is not blocked. Resolve all
warnings, then switch to `enforcement_mode: gate` in a follow-up PR.

That is a wp-plugin repo fully adopted: one file added, pinned to an exact release tag,
advisory mode for onboarding, blocking gate once clean.

---

### Pin an exact release tag

**Our own reusable workflows** (this repository and the central review
repository, `sparxstar-pr-review`) are pinned to a published release version,
`@vX.Y.Z`. Immutable releases are enabled across the organisation, so the tag
of an immutable release cannot be moved or deleted and resolves to the same
commit forever. Your enforcement changes only when you update the pin.

**Only an immutable release qualifies:** one published after immutable
releases were enabled. Its GitHub Release is marked immutable. A bare tag
with no release, or a release published before then, does not qualify. Look
up the latest qualifying release each time; a version written into a document
goes stale:

```bash
gh api repos/Starisian-Technologies/sparxstar-code-conformance/releases \
  --jq '[.[] | select(.immutable and (.draft | not) and (.prerelease | not))][0].tag_name'
```

For the central review repository, use the same command with its name. Empty
output means no release qualifies yet: keep your current pin until one does.

- **`@main`** is never permitted. It is the integration branch, and breaking
  changes land there first.
- **`@v1` is frozen.** The floating major alias was moved by the retired
  manual release workflow. Under ADR-053 nothing moves it any more, so it stays
  at its last position and never receives a fix. A caller still on `@v1` should
  move to an exact release tag. `version-drift-enforcement` rejects a bare `v1`
  as `contract_ref`.
- **No commit SHAs for our own workflows.** The release version is the pin.

**Third-party actions** (everything not published by this organisation) stay
pinned by full commit SHA, with the version as a comment:

```yaml
- uses: owner/action@<40-character commit SHA> # vX.Y.Z
```

Only Dependabot's `github-actions` updates change these pins and their
comments (`caller-templates/dependabot.yml`). Agents never look up, resolve or
edit a third-party SHA by hand. A pin whose comment is only a major version
(`# vN`) is updated to the exact version by Dependabot's next bump.

`release-self-test.yml` checks every `uses:` line in this repository's
workflows and caller templates: our own workflows at `@vX.Y.Z` (or the
template placeholder) or by local path, third-party actions by full SHA with a
version comment.

---

### Advisory first, gate when clean

New consumers set `enforcement_mode: advisory` on every gate. Advisory runs
report violations as warnings but never block merge, so wiring a new gate
cannot stall the team.

Switch a gate to `enforcement_mode: gate` (blocking) only when **all
three** of the following are true:

1. **Zero violations on the most recent advisory run.** Do not flip with
   known unresolved violations — that red-walls every PR immediately.
2. **Conformance is confirmed.** For code-conformance gates: enforcement
   jobs are green. For spec or ADR gates: conformance tests exist and pass.
3. **The switch is a deliberate, recorded decision.** The repo is declaring
   "we now conform and intend to stay conforming."

Once a gate is set to `gate`, a violation blocks merge. That is the
point — it is the commitment that the repo stays clean. Do not switch to
`gate` as a goal in itself; switch when the repo is provably clean and
you want to keep it that way.

**The platform expectation: start advisory, earn gate.** A gate flipped to
blocking on a repo that is not yet clean is a misconfiguration, not
enforcement.

---

## Example: PHP WordPress plugin

```yaml
name: Platform Standards
on:
  pull_request:
  push:
    branches: [main]
jobs:
  pnpm:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/pnpm-enforcement.yml@vX.Y.Z
    with:
      enforcement_mode: gate
  php:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/php-enforcement.yml@vX.Y.Z
    with:
      repo_type: wp-plugin
      profile_version: v1
      enforcement_mode: gate
      phpstan-level: '5'
```

## Example: standalone React app

```yaml
name: Platform Standards
on:
  pull_request:
  push:
    branches: [main]
jobs:
  pnpm:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/pnpm-enforcement.yml@vX.Y.Z
    with:
      enforcement_mode: gate
  react:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/react-enforcement.yml@vX.Y.Z
    with:
      repo_type: standalone-react
      profile_version: v1
      enforcement_mode: gate
  css:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/css-enforcement.yml@vX.Y.Z
    with:
      repo_type: standalone-react
      profile_version: v1
      enforcement_mode: gate
  media:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/media-enforcement.yml@vX.Y.Z
    with:
      enforcement_mode: gate
      profile_version: v1
```

## Example: standalone Node backend

```yaml
name: Platform Standards
on:
  pull_request:
  push:
    branches: [main]
jobs:
  pnpm:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/pnpm-enforcement.yml@vX.Y.Z
    with:
      enforcement_mode: gate
  node:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/node-enforcement.yml@vX.Y.Z
    with:
      repo_type: standalone-node
      profile_version: v1
      enforcement_mode: gate
  media:
    uses: Starisian-Technologies/sparxstar-code-conformance/.github/workflows/media-enforcement.yml@vX.Y.Z
    with:
      enforcement_mode: gate
      profile_version: v1
```

## Releases (ADR-053)

The [shared release caller](caller-templates/release.yml) prepares a draft,
builds any required artifacts in caller jobs, and calls the shared finalizer.
The release-please configuration must set `draft: true` and
`force-tag-creation: true` for the root package. Keep the repository's
release type, changelog and manifest. Adopt the two shared workflows at the
same exact published immutable tag. Existing release PR rules and owner
authorization apply. The finalizer only publishes a verified draft created
by the repository-scoped contract-sync App.

1. **Prepare.** On a default-branch push, release-please opens or updates
   its release PR. On an authorized release PR merge it prepares the draft
   and tag. Preparation verifies the exact tag, version and peeled commit.
   Caller jobs consume `release_created`, `tag_name`, `version` and `sha`.
2. **Build and publish required artifacts.** Each required caller job depends
   on preparation and runs only when `release_created` is true. Check out the
   verified `sha`, fetch the tag and verify it peels to that commit before
   building. Never use an unverified event SHA or the current default branch.
3. **Finalize.** Declare each required producer in `finalize.needs`. Use
   normal success dependencies. Pass explicit JSON lists for
   `expected-assets`, `expected-images` and `expected-packages` in both
   normal and recovery calls. Use `[]` for each inapplicable category.
   Documentation-only repositories still finalize. The finalizer checks
   evidence before making the GitHub release public.

| Artifact type | Producer and finalizer contract |
| --- | --- |
| Downloadable ZIP, checksum or other file | Upload each exact filename as a separate Actions artifact named `release-asset-<filename>`, containing the file and `provenance.json` with keys `asset`, `tag`, `sha` and `digest` (`sha256:<hex>`). List all required filenames in `expected-assets`. The finalizer verifies each digest, attaches each asset and preserves release provenance. |
| Container image | Build from the verified SHA. Push to GHCR with the version and full SHA tags pointing at the same digest, and OCI source, revision and version labels. Declare the untagged `ghcr.io/<owner>/<image>` in `expected-images`. Verify matching provenance before reusing either existing tag, and never rebuild or move an existing version. Keep write permissions limited to the producer. |
| GitHub Packages npm package | Publish the release version from the verified checkout with `gitHead` matching the release SHA. Declare its scoped name in `expected-packages`. The finalizer reads the exact package version and commit metadata. An existing version is reused only after verifying both fields. |
| Multiple artifact types | Make finalization depend on all required producer jobs and declare every required artifact in its category. |

Use the release tag, verified SHA and original artifact-producing run ID to
recover an authorized draft on the default branch with the caller's
`workflow_dispatch` path. Keep declarations identical in normal and recovery
calls. If downloadable artifacts expired, add a recovery producer that
verifies the tag and SHA, reproduces the required build, and uploads the same
artifact names and provenance in the recovery run. Pass that run ID to the
finalizer and make it depend on that producer. Recovery verifies images and
packages already present without republishing them.

The finalizer may replace same-named assets on an unpublished draft after
verifying their replacements. For a published release, it verifies existing
assets and provenance and reports incomplete releases as nonconformance.
Leave immutable published objects and tags untouched.
Confirm organization-wide immutable-release policy with independently
verified administrative evidence before adoption. After publication, the
finalizer reads the release with ordinary Contents read access and requires
GitHub to confirm immutability. Failure is release nonconformance and blocks
deployment. Leave the existing release and tag in place.

Release PR creation and finalization use contract-sync, scoped to the caller.
Use the [access guide](cross-repo/cross-repo-access-and-installation.md) for
credential availability. Repo-local artifact and package reads use the caller's
read permissions. Publisher credentials belong in their applicable producer jobs.

This repository calls the same preparation and finalizer by local path.
The floating `v1` alias remains frozen. Consumer callers use exact published
immutable tags and look up the tag that contains both shared workflows.

### Upgrading a v1 release caller to v2

v2.0.0 changes the release workflow interface. A caller that only moves its
pins from v1.4.0 or earlier fails workflow validation or leaves the release
as an unpublished draft. Before moving the pins:

1. In the release-please configuration, set `draft: true` and
   `force-tag-creation: true` for the root package. The configuration may
   contain only the root package (`"."`).
2. Remove the `image_name`, `image_context` and `dockerfile` inputs from the
   `semver-release.yml` call, and stop reading its `image` output.
3. Move any container image build into a caller job, as described in step 2
   of "Releases" above.
4. Call `semver-release-finalize.yml` at the same tag as `semver-release.yml`,
   with explicit `expected-assets`, `expected-images` and `expected-packages`
   JSON lists, in both the normal and recovery paths. A repository with no
   artifacts still calls the finalizer, with `[]` for each list.

The [shared release caller](caller-templates/release.yml) shows the complete
v2 wiring.

### Upgrading pnpm and CSS enforcement callers for private npm packages

From the release that adds private npm package installs (Block E of the
[access guide](cross-repo/cross-repo-access-and-installation.md)),
`pnpm-enforcement.yml` and `css-enforcement.yml` request `packages: read` on
their job. A reusable workflow cannot get more than its caller allows. If your
calling workflow sets `permissions:` at the top or on the `pnpm` or `css` job,
add `packages: read` there before moving the pin, as the
[caller templates](caller-templates/) do. Otherwise the run fails at startup.
A caller with no `permissions:` block uses the default token and needs no
change.

### When to release

Ordinary pull requests merge as usual. A release is separate, and it is a
production update.

Dependency-only changes can require a tooling release when pinned consumers
need the updates. If Release Please produces no release pull request, use an
owner-authorized Conventional Commit with a `Release-As` footer to request the
intended version. Release Please still prepares the release pull request.

The release report, the owner's `release` authorization and the separation of
deployment follow Definition of Completeness §28 and ADR-053 through ADR-055;
this section does not restate them. The repository-specific mechanics are:

1. **The agent decides when merged work warrants a release:** a user-facing
   change, a fix that should reach production, or a database migration.
2. **The agent reports "Ready to release vX.Y.Z"** with the contents §28
   requires, and posts the same report on the release pull request. Take
   `vX.Y.Z` from the release pull request's title; never write it from memory.
3. **Only the owner's reply "release" merges the release pull request.** No
   agent merges one on its own judgement.
4. **A release never authorizes a deployment.** Deployment authorization is
   separate (§28). Libraries and tooling only publish the version.

WordPad is outside this process.

## CI cost rules

Owner instruction, 2026-11-26: the Actions budget is limited. These rules apply
to this repository and to every repository that adopts the caller templates;
the templates already follow them, so a repository that copies a template gets
them by default. The `credentials` job (`credential-policy.yml`) checks the
rules marked **checked** on every pull request, in the same job as the
credential check, so the check costs no extra runner. A repository working
through its findings can pass `cost_policy: advisory` for a while.

1. **CI runs only on pull requests and pushes to the default branch.** One
   literal branch name under `push.branches` (normally `main`); no push trigger
   on other branches or on tags. Keep `workflow_dispatch` where it exists; publish from the release workflow (or the
   `release` event) instead of a tag push. *Checked (COST-001).*
2. **Cancel superseded verification for the same pull request.** The CI caller
   groups PR jobs by workflow identity and PR number. Each default-branch
   verification run gets a separate group, so a newer push cannot discard it.

   ```yaml
   concurrency:
     group: ${{ github.workflow_ref }}-${{ github.event.pull_request.number || github.run_id }}
     cancel-in-progress: ${{ github.event_name == 'pull_request' }}
   ```

   Release and recovery use separate non-canceling queues with `queue: max`.
   The verification workflow does not write drift records on PRs.
3. **Classify changes at the job level.** Keep PR events for opened,
   synchronize, reopened and ready-for-review. Skip ordinary verification
   jobs on drafts. Low-risk changelog-only and exact generated governance
   snapshot paths can skip code suites. Security-sensitive or governing
   documents continue through applicable verification. Keep required CodeQL
   and secret scanning independent of this classification.
4. **CodeQL and other security scans: pull requests to `main` plus a weekly
   `schedule`, never on every push.** Use `caller-templates/codeql.yml`.
   GitHub's CodeQL *default setup* runs on every push to the default branch,
   so a repository using it switches to advanced setup (Settings → Code
   security) before adopting the template. *Checked for workflow-based scans
   (COST-004); default setup is a repository setting, not a file, and is not
   checked.*
5. **Cache dependencies.** Every job that runs `pnpm install`, `npm ci`,
   `npm install`, `yarn` or `composer install` restores a cache keyed on the
   lockfile (`actions/cache`, or the setup action's `cache:` input). The
   reusable workflows here cache the pnpm store and Composer downloads.
   *Checked (COST-005).*
6. **Browser (Playwright) and database tests run only when the code they
   cover changes.** Give `changed-paths.yml` a named filter for that code and
   gate the job on `fromJSON(needs.changes.outputs.matches).<name>`. *Checked
   (COST-006): a job that runs Playwright or declares `services:` must be
   gated by an `if:` on a `needs` output.*
7. **Do not push to a pull request just to re-run a check that is blocked by
   something outside the code** (budget, permissions, a missing review).
   Report what blocks it and wait. A push re-runs every check. *Not
   checkable; agent rule (this repository's `AGENTS.md`).*
8. **Dependabot: weekly, minor and patch grouped per ecosystem.** Copy
   `caller-templates/dependabot.yml` to `.github/dependabot.yml` and keep the
   ecosystems the repository uses (`github-actions`, `npm` for npm and pnpm,
   `composer`). Each ecosystem gets one pull request for its minor and patch
   updates, each major update as its own pull request, one pull request for
   security updates, `open-pull-requests-limit: 5`, and a 3-day cooldown on
   version updates (security updates are never delayed). Dependabot pull
   requests pass applicable verification before merging (ADR-070).
   *Checked (DEP-001): the file exists, is weekly, groups minor and patch
   updates and all security updates, and sets the limit to 5 or less.*
   (A later owner instruction on 2026-11-26 replaced the earlier "all updates
   in one group".)

   Dependency verification follows ADR-061 as amended by ADR-069 and ADR-070,
   Definition of Completeness §§34–37 and Platform Security Standard §5.8,
   using the [high-risk dependency list](config/high-risk-dependencies.json).
   Every dependency update passes applicable verification before merging;
   ADR-061's merge-before-CI permission no longer applies (ADR-070).
   ADR-059 is superseded by ADR-061.

`changed-paths.yml` reads the changed files from the GitHub compare API with
the caller's token. Anything it cannot classify safely (a new branch, a manual
run, 300 or more changed files, an API error) counts as changed, so it never
skips work it cannot prove unnecessary. This repository's own `ci.yml` is the
worked example: one `changes` job, then each self-test suite as a reusable
workflow gated on its own named filter.

## Credential policy (ADR-056)

Every repository runs `.github/workflows/credential-policy.yml`, as the
`credentials` job in each `standards-*.yml` template or through
`caller-templates/credential-policy.yml`. It reads the repository's workflow
files and fails on any credential other than `GITHUB_TOKEN`, the
composer-resolver and contract-sync App credentials, and the deploy secrets the
repository declares in `.github/credential-policy.yml`. Each failure names the
App to use instead. The rules and the declaration format are in
[`cross-repo/cross-repo-access-and-installation.md`](cross-repo/cross-repo-access-and-installation.md)
("Checked in CI"). It takes no secrets and has no advisory mode.

`credential-policy-self-test.yml` runs the checker against every fixture in
`fixtures/credential-policy/`, checks that a committed token is rejected
without being echoed, checks that every caller template passes, and runs the
real check on this repository.

The same job also runs the platform security and data protection checks
(DATA-001 data inventory, TLS-001 verified database TLS, NEON-001 legacy Neon
host detection). They are warn-only until the date in `SECURITY_ENFORCE_FROM`, then
failing; the `security_policy` input overrides that (`advisory` or `gate`).
Definition of Completeness §46 registers these as warn-only proposals: any
escalation needs technical authorization, and the Neon check applies only
after an approved migration away from Neon is confirmed complete.
A service repository declares `service: true` in `.github/credential-policy.yml`.
What each check flags, and why, is in the
[README](README.md#platform-security-and-data-protection-checks).

## Mode input

The `mode` input on workflows that support it maps to the enforcement
matrix:

| Mode | Behavior |
|---|---|
| `draft` | Violations produce warnings, never block merge |
| `development` | Violations block merge |
| `production` | Violations block merge (strictest checks) |

Default is `development`. Use `draft` for repos in early development
where you want visibility without blocking.

## Composer auth for PHP repos

If the PHP workflow needs private packages, pass the secrets the reusable
workflow declares **by name** in the caller's `secrets:` block. Never use
`secrets: inherit`.

Do not assume the credentials reach your repo. Public repos read the
org-level values; private repos cannot, and must carry repository-level
copies. The names, where each is set, and the auth block itself live in
[`cross-repo/cross-repo-access-and-installation.md`](cross-repo/cross-repo-access-and-installation.md)
(Block A covers Composer auth). Read them there; do not copy them here.

## Pin strategy

| Pin | When to use |
|-----|-------------|
| `@vX.Y.Z` (latest immutable release) | **Always**, for this repository's and the central review repository's workflows. Update deliberately, or merge the Dependabot bump PR. |
| `@<full SHA> # vX.Y.Z` | **Always**, for third-party actions. Changed only by Dependabot. |
| `@v1` | Never for new pins. Frozen at its last position; it receives no further releases. |
| `@main` | Never. Breaking changes land here first; not for consumers. |

## Rules

- **One `standards.yml` file per repo.** Don't create separate workflow
  files per check.
- **Always pin our own workflows to an immutable release (`@vX.Y.Z`), looked
  up, never copied from a document;** third-party actions by full SHA,
  maintained by Dependabot only. Never pin to `@main` (breaking changes land there first)
  or to the frozen `@v1`. See STD-TOOLCHAIN-001 §3 for the three-axis versioning
  model.
- **Don't duplicate checks.** If the reusable workflow checks phpcs,
  don't also run phpcs separately in another workflow. One source of
  enforcement.
- **Don't override reusable workflow behavior.** If a check needs to
  work differently for your repo, file a request in the coding-standards
  repo — don't fork the workflow locally.
