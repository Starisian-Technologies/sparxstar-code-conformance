# SPARXSTAR — Cross-Repo Access & Private Package Installation

**This is the only document for this topic.** It supersedes and replaces:

- CROSS-REPO-ACCESS.md (Drive)
- The "Org-Level Infrastructure" and "Composer auth" sections of governance-repo-setup-instructions.md (Drive, all three copies)
- The "Composer auth for PHP repos" section of adopting-reusable-workflows.md (Drive)

Repo-level agent instructions must LINK here, never restate the blocks below. A restated copy is where stale patterns survive.

---

## The two GitHub Apps

| App | Direction | Use it to… |
| --- | --- | --- |
| sparxstar-composer-resolver | READ | check out / read another private repo; install private Composer packages |
| sparxstar-contract-sync | WRITE | push commits/files into another repo |

There is no third app. Never create a PAT to solve cross-repo access.

### Drift records (owner ruling, 2026-11-04)

`version-drift-enforcement` writes one JSON record per consuming repo to the approved private governance registry at `drift/<owner>-<repo>.json` on `main`. Drift records are **internal**: they name private repos, so they are never committed to `sparxstar-code-conformance`, which is public. The workflow mints its contract-sync token scoped to the registry only.

> **From `v1.0.4`.** This destination ships in `version-drift-enforcement` `v1.0.4` (Starisian-Technologies/sparxstar-code-conformance#41). Tags up to and including `v1.0.3` still mint for, and push to, `sparxstar-code-conformance`. Their drift-record write fails, and it would target the wrong repo even if it didn't. **Do not turn the drift record on while pinned to `v1.0.3` or earlier.**

**No concurrency group needed (from `v1.0.6`).** Each caller writes only its own `drift/<owner>-<repo>.json`, so writes from different repos never conflict on content, only on push timing. From `v1.0.6`, a rejected push refetches the registry's `main`, regenerates the record on top of it, and pushes again: up to 5 attempts with a short backoff, then the step fails with an explicit error. Two runs from the same repo simply write the same up-to-date record, and the last one wins. Callers therefore need **no** `concurrency:` group on their `version-check` job for the drift record. A caller that added one as a stop-gap on `v1.0.4` can remove it when it moves to `v1.0.6`. (`v1.0.5` was cut before this change and does not retry.)

**Turning the drift record on in a caller.** The maintained caller templates (`caller-templates/standards-*.yml`) carry a `RELEASE_TAG` placeholder for the latest release (looked up, and always at least `v1.0.6`), set `write_drift_record: true`, and pass `CONTRACT_SYNC_PRIVATE_KEY` by name (owner ruling, 2026-11-04). A caller copied from an earlier template still sets `write_drift_record: false` and passes only `COMPOSER_RESOLVER_PRIVATE_KEY`, so setting the credentials alone records nothing there. To turn it on in such a caller:

1. Set the contract-sync values in the repo (table below, including the Dependabot copy where Dependabot runs).
2. Pin every `sparxstar-code-conformance` workflow **and** `contract_ref` to `v1.0.6` or later. `v1.0.4` is the first release that writes to the registry; `v1.0.6` adds the push retry, so go straight to it.
3. Remove the `write_drift_record: false` override, and pass `CONTRACT_SYNC_PRIVATE_KEY: ${{ secrets.CONTRACT_SYNC_PRIVATE_KEY }}` by name in the job's `secrets:` block.

### Scope write access

The contract-sync App must be installed on every repository a workflow writes to. Confirm each workflow’s declared destination and scope the installation token to that destination. Keep repository-specific assignments in restricted records.

## Secrets and variables: names, and where each repo reads them

| Name | Type | App |
| --- | --- | --- |
| `COMPOSER_RESOLVER_CLIENT_ID` | Variable | composer-resolver |
| `COMPOSER_RESOLVER_PRIVATE_KEY` | Secret | composer-resolver |
| `CONTRACT_SYNC_CLIENT_ID` | Variable | contract-sync |
| `CONTRACT_SYNC_PRIVATE_KEY` | Secret | contract-sync |

These names can be provisioned at organization or repository scope. ADR-056
keeps AI provider keys in the approved private review execution repository.
Consumer workflows may not reference them.

Verify the organization's current plan, each Actions secret and variable's
visibility and selected repositories, repository-level overrides, and the
actual caller event. On GitHub Free, private repositories cannot consume
organization Actions secrets or variables. On a plan that supports private
repository access, the organization policy must permit the repository.
An existing repository-level value can override a same-named organization
value. A successful run verifies use in that context; it does not identify
which store supplied the value. Use name and visibility metadata where
authorized. Do not display values, replace working credentials, change
visibility or change App settings to diagnose access.

Repository-level configuration can be used where required and authorized:

| Name | Type | Where it is set | Needed when |
| --- | --- | --- | --- |
| `COMPOSER_RESOLVER_CLIENT_ID` | Variable | Actions, repository level | always |
| `COMPOSER_RESOLVER_PRIVATE_KEY` | Secret | Actions, repository level | always |
| `COMPOSER_RESOLVER_PRIVATE_KEY` *(second copy, Dependabot store)* | Secret | **Dependabot**, repository level | Dependabot runs in the repo |
| `CONTRACT_SYNC_CLIENT_ID` | Variable | Actions, repository level | always |
| `CONTRACT_SYNC_PRIVATE_KEY` | Secret | Actions, repository level | always |
| `CONTRACT_SYNC_PRIVATE_KEY` *(second copy, Dependabot store)* | Secret | **Dependabot**, repository level | Dependabot runs in the repo **and** the repo writes a drift record |

**Contract-sync:** repositories needing the write integration use `CONTRACT_SYNC_CLIENT_ID` and `CONTRACT_SYNC_PRIVATE_KEY` alongside the composer-resolver values. `version-drift-enforcement`'s `write_drift_record` defaults to true, and the caller templates leave it on. Callers copied from earlier templates override it to false; see the caller steps under "Drift records" above.

**Dependabot (owner rulings, 2026-11-04).** Dependabot-triggered runs do not receive Actions secrets; they read Dependabot secrets. So verify the applicable Dependabot store:

- Where Dependabot runs, it must have access to `COMPOSER_RESOLVER_PRIVATE_KEY`.
- Where Dependabot runs **and** the repo writes a drift record, it also needs access to `CONTRACT_SYNC_PRIVATE_KEY`.

Without these copies, every credential-gated job skips or fails on Dependabot PRs.

The failure reads as a broken credential but is not one. *Variables* do reach a
Dependabot run, so the client id resolves normally while the private key beside
it arrives empty, and the mint step fails on the key alone. Do not rotate or
re-issue anything on the strength of that: the key is fine, the run is reading a
different store. Check **Settings → Secrets and variables → Dependabot** for a
copy under the identical name before diagnosing anything else.

### Provisioning a repository

1. Verify name presence and policy in Actions and the separate Dependabot
   store for the actual workflow events. Keep working repository overrides.
2. Verify that the read and write Apps are installed on their respective
   source and destination repositories, with only the applicable documented
   permissions. An org-level credential and App installation scope are
   separate. Verify using an approved workflow and its exact results.
3. Follow [Access failure reporting and escalation](#access-failure-reporting-and-escalation)
   for missing credentials, permission failures and other unresolved access.

### Access failure reporting and escalation

This is the canonical procedure for humans and agents in all repository
visibility classes and execution contexts. ADR-057 §2.1, ADR-073
Decisions 1–2, ADR-074, ADR-075 and INV-019 govern this procedure.
The authoritative decisions take precedence over conflicting guidance.

1. **Stop dependent work.** Determine which applicable integration is
   unavailable. Verify the approved access mechanism and its permitted scope
   using this guide. Do not request secret values or App settings from the
   owner, create credentials, or change access configuration to bypass a
   failure. Coding and implementation agents must not use administrative
   repository connectors directly or indirectly.
2. **Use the approved fallback when applicable.** If coding-agent session
   access is unavailable, use the reusable Actions procedure
   ([Verify registry access](#verify-registry-access)) when published and
   applicable; until then use existing approved authentication
   assignments. Preserve existing snapshot controls until ADR-075 cutover is
   authorized. A fallback does not excuse escalation of unresolved failures.
3. **Record only approved fields.** Use an approved access-controlled record,
   accessible only to authorized roles:

   | Field | Content |
   | --- | --- |
   | Affected source repository and target | Authorized source and target identifiers |
   | Integration | The affected integration |
   | Approved mechanism | The approved access mechanism, without credentials |
   | Execution date | Date of the attempted verification |
   | Access-controlled workflow link | Link only if an authorized run exists |
   | Outcome | Non-sensitive result, including blocked or successful |
   | Sanitized error category | Controlled category, not original error text |

   If no run exists, leave its link absent; never invent evidence. Category
   examples include credential unavailable, access denied, target unavailable,
   or verification failed. Do not infer a cause that has not been verified.
   Do not copy raw commands, logs, error text, credentials, restricted content
   or additional diagnostic fields. Redaction alone is not an allowlist.
4. **Escalate unresolved access failures.** Route the protected record to
   the authorized governance role assigned to that integration, regardless of
   fallback availability. Assignment is based on role and execution context,
   never the AI provider or model. If the authorized recipient or record
   location is unverified, report only non-sensitive blocked status through
   the approved escalation boundary and request routing, not credentials.
5. **Publish only non-sensitive status.** Do not publish restricted repository
   names, targets, run links or detailed evidence in public issues, PRs,
   logs, artifacts or transcripts.
6. **Verify recovery before resuming dependent work.** Record successful
   execution for each applicable integration with the approved mechanism.
   Assess authentication, distribution, freshness and conformance separately.
   A configured caller, skipped check or successful authentication alone
   does not establish conformance.

Repository instructions, templates, and checklists link to this section
rather than reproduce it. Do not edit generated governance files to work
around access failures. This procedure is documented; it does not claim
that every step is automated or authorize the ADR-075 cutover.

### Verify registry access

`verify-registry-access.yml` is the reusable Actions procedure for proving that
a repository can read the platform registries (ADR-073 Decision 2, ADR-075).
It uses only the composer-resolver App.

> **Not active yet.** It becomes the mandatory fallback (ADR-073 Decision 2)
> only when all of these are recorded:
>
> 1. a release containing it is published;
> 2. a run has verified a real registry;
> 3. controlled runs with missing access and a failed token request have shown
>    that publicly readable output holds only permitted status (ADR-057 §2.1).
>    If the token action cannot meet that, the governance role decides; masking
>    alone does not satisfy it.
>
> Until then keep the existing approved authentication assignments. A
> release does not authorize the ADR-075 snapshot cutover. A
> repository whose own verification workflow already works keeps it; do not
> replace it for consistency alone.

**Set it up.** Copy `caller-templates/registry-access.yml` to
`.github/workflows/registry-access.yml`, set the release tag, and list only the
registries the repository is authorized to read. The template's list is empty,
and an empty list fails without minting a token. The list is visible in the
file and in the run log, so in a public repository ask the owner before adding
it. Merging the file to `main` starts the first run. Run it again by hand after
a failure is fixed or a registry is added.

**What it does.** For each declared registry it mints a token for that one
registry with `contents: read`, confirms that the token reaches nothing else,
resolves the current commit, and checks that the registry's reference file
exists at that commit. It does not download the file. Registries, reference
path and permission are fixed in the workflow; a caller cannot name others. It
refuses pull requests and any branch other than the default.

**Read the result.**

| Outcome | Meaning | Next step |
| --- | --- | --- |
| `verified` for every registry | Reading works from this repository's Actions | Record the access evidence |
| `Revision record: pending` | The run did not keep the commits it read | Leave revision evidence pending; see below |
| `blocked (credential unavailable)` | The variable or secret did not reach this run | Check its name, its visibility to this repository and the caller's `secrets:` line |
| `blocked (token unavailable)` | No token was issued | Escalate; the cause is not established by this result |
| `blocked (token scope not verified)` | The token's repository list was unreadable or not exactly the one registry | Escalate |
| `blocked (revision not verified)` or `blocked (reference file not verified)` | The registry could not be read as expected | Escalate |
| Skipped, cancelled or never run | Not evidence | Leave the integration pending |

Escalate with [Access failure reporting and escalation](#access-failure-reporting-and-escalation).
Any blocked registry fails the run; the others are still reported.

**Record the evidence.** The run shows only each registry's position in the
list, its outcome and its category. In a private or internal repository,
`record_evidence: true` also writes the record's fields and, separately, the
verified commits to the job summary. Turn it on only where the governance role
has approved the job summary as the access-controlled record; being private or
internal is not approval. It is refused in public repositories.

Without it, the run proves access but not which commit was read. Leave the
revision evidence pending and ask the governance role for an approved record.
Do not look the commit up afterwards: a later lookup is not evidence of the
earlier read.

The setup actions print their own messages, which the workflow cannot suppress;
registry names in them are masked. Do not copy those messages anywhere.

**What it does not prove.** Success covers reading, from GitHub Actions, in this
repository, on that date. It says nothing about:

- coding-agent session access, which is a separate path: verify it in the
  session, and never give a session App signing credentials (Block D);
- Dependabot runs, which read a different secret store;
- write access (next section);
- snapshot distribution, freshness or conformance.

### Verify write access without writing

The contract-sync App is verified separately from reading, one destination at a
time, and without changing the destination.

1. Use a workflow already on the default branch, started by `workflow_dispatch`.
   Never use a pull request.
2. Mint with [the canonical mint block](#the-canonical-mint-block), using
   `CONTRACT_SYNC_CLIENT_ID` and `CONTRACT_SYNC_PRIVATE_KEY`, exactly one
   approved destination in `repositories:`, and `permission-contents: write`.
   Add `permission-pull-requests: write` only if the integration opens pull
   requests.
3. Add no step that uses the token. Do not push a test commit, branch or file.
4. Record the outcome with the fields in
   [Access failure reporting and escalation](#access-failure-reporting-and-escalation).

A token is issued only if the App is installed on that destination and holds
the requested permissions, so an issued token verifies those two things. It
does not prove that branch rules admit the write. The write integration is
verified once its first authorized run succeeds at the destination; until then
report it as pending. No shared workflow automates this check.

### Repository-level provisioning tool

`cross-repo/set-repo-credentials.sh` is for an authorized operator who has
already determined repository-level provisioning is needed. It does not
assess plan or org visibility and must not be used as a diagnostic or to
replace working credentials. Keep private operational inventories in the
approved restricted record.

```bash
cross-repo/set-repo-credentials.sh [--dry-run] \
  [--no-dependabot] [--no-contract-sync-dependabot] \
  --composer-resolver-client-id <CLIENT_ID> \
  --composer-resolver-key <path/to/composer-resolver.pem> \
  --contract-sync-client-id <CLIENT_ID> \
  --contract-sync-key <path/to/contract-sync.pem> \
  <repo> [<repo> ...]
```

- **Repos:** a bare name defaults to owner `Starisian-Technologies`; `OWNER/NAME` also works. Public repos are skipped with a warning, because they read the org-level values.
- **Client IDs:** the Client ID strings (`Iv23…`), never the numeric App ID. A numeric value is rejected.
- **Private keys:** read from the `.pem` files you hold and passed to `gh` on standard input. They never go on a command line, to the terminal, a log or a file, and are never read back.
- **Default:** both Client ID variables, both private keys as Actions secrets, and both private keys as Dependabot secrets.
- **`--no-dependabot`:** skips both Dependabot copies, for repos where Dependabot doesn't run. **`--no-contract-sync-dependabot`:** skips only the contract-sync Dependabot copy, for repos that write no drift record. The script notes when a repo has `.github/dependabot.yml`, or a workflow that sets `write_drift_record: false`, so you can tell which applies.
- **`--dry-run`:** checks the inputs, the `gh` login and each repo's visibility, shows what would be set, and lists which expected names are already there. It changes nothing and does not prompt for the Anthropic key.
- **Re-checking a repo wired by hand:** run with `--dry-run`. Every `MISSING` line is a row still to set.
- **Exit status:** 0 when every expected name is present (or on a dry run); non-zero if `gh` isn't logged in, an input is invalid, a repo is skipped, a set fails, or a name is still missing afterwards.

**Phantom names — these do NOT exist. If you see one in any workflow or instruction file, it was fabricated. Delete it:** `ADR_REGISTRY_READ_TOKEN`, `REGISTRY_READ_TOKEN`, `STANDARDS_READ_TOKEN`

---

## Central review migration (owner instruction, 2026-11-21)

Block C below describes the **retired legacy consumer-executed reviewer**. Under ADR-056 no consumer may hold an AI provider key, and the shared credential check (`credential-policy.yml`) fails any consumer that still does. A
consumer is migrated when its agent instructions contain the central-review
pointer and its request relay is on the default branch.

Migrated consumers MUST NOT provision or pass AI provider keys. Their existing
contract-sync App credentials dispatch reference-only requests to private
execution. The execution repository alone holds provider keys and uses the
existing read App for source/governance access and the existing write App for
PR comments. No new App or PAT is introduced.

Private reusable-workflow sharing and the App's actual repository scopes and
permissions must be verified before activation. A successful dispatch, skipped
job or billing rejection is not a completed review. Retain legacy review until
the consumer's first successful central result, then remove its provider key
and legacy job. The agent pointer identifies the service's cost-tier,
draft-to-ready, budget and two-hour unavailability rules; those rules are not
duplicated here. Other governance App credentials are still required.

## The canonical mint block

Pattern verified 2026-09-10 against live workflows in the registry, contracts-registry, and claude-pr-review — all use `@v3` / `client-id:`. The enforcement workflows in code-conformance now use this pattern too: a SHA-pinned v3 release with `client-id:` (owner ruling 2026-11-04, resolving OD-2). SHA-pinning is still preferred over the bare `@v3` shown below; the pinned SHA lives in the workflow files. The Drive docs' unpinned `@v1` / `app-id:` block matches neither live pattern and is retired.

```yaml
- name: Mint read token
  uses: actions/create-github-app-token@v3
  id: read-token
  with:
    client-id: ${{ vars.COMPOSER_RESOLVER_CLIENT_ID }}
    private-key: ${{ secrets.COMPOSER_RESOLVER_PRIVATE_KEY }}
    owner: Starisian-Technologies
    repositories: <REPO-TO-READ>
```

The input pairs with the **Client ID variable** (the Iv23… string), never the numeric App ID, and never an input named `app-id` unless the green workflow says so. When the action's major version changes, this block is updated HERE and nowhere else.

---

## Decision tree

Does your workflow touch a repo OTHER than the one it runs in?

- **No** → the default `GITHUB_TOKEN` is enough. Stop.
- **Yes, reading only** → Block A.
- **Yes, writing/pushing** → Block B.
- **You want an AI PR review** → Block C: request it from central review. Your repo holds no AI provider key.
- **An authorized coding-agent session needs to read a repo it is not cloned into** → Block D.
- **Publishing or installing a private npm package** → Block E. It uses each workflow's own `GITHUB_TOKEN`, no App.

**Scope every token to the minimum the run needs** — only the repositories it touches (`repositories:`) and only the access it uses. A read-only workflow mints a read token (composer-resolver); it never mints or receives a write token (contract-sync). *(Moved here from the product-spec registry's cross-repo standard, AC-002.)*

### Block A — Read another private repo / install private packages

Mint block above, then either:

**Checkout:**

```yaml
- name: Check out that repo
  uses: actions/checkout@v5
  with:
    repository: Starisian-Technologies/<REPO-TO-READ>
    token: ${{ steps.read-token.outputs.token }}
    path: <REPO-TO-READ>
```

**Composer auth (private packages — Ouroboros, pre-sync Helios contracts):**

```yaml
- name: Configure Composer auth
  run: composer config --global github-oauth.github.com ${{ steps.read-token.outputs.token }}
```

Run this before `composer install`.

**Ouroboros specifically:** `sparxstar-ouroboros-integrity` is a published, complete package. Never treat it as unpublished or pending. Any `packages/` stub directory in a consumer repo is obsolete scaffolding — delete it and install the real package through this auth path.

### Block B — Write to another repo

Same shape as Block A but mint with `CONTRACT_SYNC_CLIENT_ID` / `CONTRACT_SYNC_PRIVATE_KEY`, then:

```yaml
- name: Commit and push
  working-directory: target
  run: |
    git config user.name "sparxstar-contract-sync[bot]"
    git config user.email "contract-sync@starisian.com"
    git add -A
    git diff --cached --quiet || git commit -m "chore: sync from ${{ github.repository }}@${{ github.sha }}"
    git push
```

### Block C — PR review (central review only)

AI provider keys live only in the approved private review execution repository (ADR-048, ADR-056). A consumer repo holds no provider key, passes none, and runs no reviewer job. It requests reviews from the central review service, whose relay dispatches with the consumer's existing contract-sync credentials (Block B's App). Follow the service's own guide, `docs/central-review.md` in the approved private review execution repository, for the request commands and the relay workflow; it is not restated here.

The legacy caller of `claude-pr-review.yml`, which passed `ANTHROPIC_API_KEY` and `COMPOSER_RESOLVER_PRIVATE_KEY`, is retired. Remove the job and the repo's provider-key secret. The shared credential check fails a repo that still references the key.

### Block D — Read token for an authorized coding-agent session

Use this only in an approved, trusted workflow context when a coding-agent session must read a repository it is not cloned into. Apply ADR-057, ADR-073 and INV-019; never provide administrative connector access or App signing credentials to the session. Mint with the canonical mint block above (composer-resolver, read), with `repositories:` set to the repo the agent reads. Then pass `${{ steps.read-token.outputs.token }}` to the agent session through an environment variable (for example `SPECS_TOKEN`). The agent reads; it does not write, so it never gets a contract-sync token. *(Moved here from the product-spec registry's cross-repo standard, REQ-004.)*

This is not Block C. Block C is a request to the central review service; Block D is for a workflow that runs an agent session itself.

### Block E — Private npm packages (GitHub Packages)

*Owner ruling, 2026-11-18.* A repository that ships an npm package other repositories install publishes it **privately** to GitHub Packages' npm registry, `https://npm.pkg.github.com`, from its own release workflow. Consumers' CI installs it with the consumer's **own** `GITHUB_TOKEN`, after a one-time read grant. No App token and no personal access token are involved.

**Publish (the package's own repository).**

- **`package.json`:**
  - `name` is scoped with the organisation, in lower case: `@starisian-technologies/<package>`. GitHub Packages accepts only scoped packages, and scopes are lower case.
  - `repository` is the repository's URL, which links the package to its repository.
  - `publishConfig.registry` is `https://npm.pkg.github.com`, so nothing can reach the public npm registry by accident.
- **The workflow:**
  - runs only for a release tag, never for a branch;
  - declares `permissions: contents: read, packages: write`;
  - sets up Node with `registry-url: 'https://npm.pkg.github.com'` and `scope: '@starisian-technologies'`, which writes the project `.npmrc`;
  - publishes with `NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}`.
- **A first publish is private.** Keep it that way.

**Grant each consumer read access (organisation owner, once per consumer, after the first publish).**

1. Open the package's settings, then **Manage Actions access**.
2. Choose **Add Repository** and add the consuming repository with the **Read** role.

Without this grant, the consumer's `GITHUB_TOKEN` cannot see the package.

**Install (the consuming repository's CI).** Declare `permissions: packages: read` on the job and map the scope to the registry. Either use the setup-node step with the same `registry-url` and `scope` inputs, or write the project `.npmrc` yourself:

```text
@starisian-technologies:registry=https://npm.pkg.github.com
//npm.pkg.github.com/:_authToken=${NODE_AUTH_TOKEN}
```

Run the install with `NODE_AUTH_TOKEN: ${{ secrets.GITHUB_TOKEN }}`. Never commit a token into `.npmrc`. Pin an exact version in the lockfile, as for any dependency.

**Not covered: installing on a developer's own machine.** GitHub's documentation requires a personal access token (classic) with `read:packages` to install a private package outside Actions. This document forbids personal access tokens for cross-repo access ("Never" below). Until the owner rules otherwise, a developer builds the package from a checkout of its repository, using Block A's access, and installs it as a local path dependency.

---

## Reusable-workflow sequencing rules (violating these looks like an auth failure)

1. **Registry declares first.** A caller passing a secret the pinned reusable workflow doesn't declare in `on.workflow_call.secrets` fails at startup. Order is always: callee declares → callee releases (its release pull request is merged) → caller bumps its pin and passes.
2. **New edit, new release.** An edit to a reusable workflow reaches callers only through a release. Releases are cut by release-please through `semver-release.yml` (ADR-053); nobody tags by hand, and no tag is ever moved. In `sparxstar-code-conformance` the floating `v1` alias is frozen at its last position. Verify the new tag exists with `git ls-remote --tags --refs origin` — never from memory.
3. **Names must match by reading, not recall.** When a secret-passing failure occurs, open the caller and the callee's `on.workflow_call.secrets` block in the same turn and compare the exact names. A mismatch there IS the bug.

## Governance snapshots

Verify snapshot eligibility and delivery using the [canonical initialization checklist](../docs/platform-setup/GOVERNANCE-INITIALIZATION.md). Snapshot distribution uses the approved App installation and one repository-scoped write token per eligible destination.

## Troubleshooting: opaque `repository not found` at checkout

An App being installed org-wide is NOT the same as being scoped to the repo being read. If a mint succeeds but checkout of an internal registry fails with `repository not found`, check: org Settings → GitHub Apps → composer-resolver → Repository access — the App must be scoped to include every repo the workflow reads (in particular both internal registries for the PR-review gate). This is the documented most-common misconfiguration.

## Checked in CI: the credential policy (ADR-056)

Every repo runs `credential-policy.yml` from this repo (caller: `caller-templates/credential-policy.yml`, or the `credentials` job in the `standards-*.yml` templates). It fails on any credential reference other than:

- `GITHUB_TOKEN` (`secrets.GITHUB_TOKEN`, `github.token`);
- the composer-resolver and contract-sync names in the table above;
- `COPILOT_MCP_*` secrets, only in `.github/workflows/copilot-setup-steps.yml` (owner ruling, 2026-11-25). These are the Copilot coding agent's own Agents secrets; its MCP configuration lives in repository settings. A workflow that uses one for cross-repo access switches to the Apps;
- service deploy secrets the repo declares in `.github/credential-policy.yml`, one line each, saying which service the secret deploys to. An npm token that publishes to npmjs.com is a deploy secret and is declared. One that reads private org packages is replaced by `GITHUB_TOKEN` (Block E) or the composer-resolver App (owner ruling, 2026-11-25):

```yaml
deploy_secrets:
  EXAMPLE_DEPLOY_TOKEN: which service it deploys to
```

It also fails on:

- any personal access token or ad-hoc GitHub token name, or a GitHub token committed in a file;
- an AI provider key outside the approved private review execution repository;
- `secrets: inherit`;
- a dynamic secret lookup;
- a key held in a variable.

Each failure names the App to use instead.

## Never

- Never `secrets: inherit`. Pass only named secrets.
- Never an AI provider key outside the approved private review execution repository (ADR-056).
- Never a PAT for cross-repo access.
- Never publish a private package to the public npm registry. Pin `publishConfig.registry` to GitHub Packages (Block E).
- Never grant a package's read access to more repositories than install it.
- Never an API key in Variables — keys are Secrets.
- Never define a token a workflow doesn't use.
- Never pass a write token to a read-only workflow. Scope every token to the minimum needed.
- Never restate the mint block in a repo's own instructions — link here.
