# SETUP — consuming the Code Conformance workflows

**What this repo is.** The platform's reusable enforcement workflows — pnpm,
PHP, CSS, React, Node, media, formatting, version drift and the full quality
gate. Your repo *calls* them; it never copies them. A standards fix lands once
here and reaches every repo that moves its pin.

**Access.** Public — no auth needed to call the workflows. The workflows
themselves mint tokens to reach private dependencies, so consumers still pass
`COMPOSER_RESOLVER_PRIVATE_KEY`.

> **This file is a router, not a manual.** The detail already exists in this
> repo and is maintained beside the code. Do not read a summary of it here —
> that is how copies drift.

---

## Where to go

| You want to | Read |
|---|---|
| **Adopt these workflows in a repo** (repo types, caller templates, pin policy, advisory→gate, worked examples) | [`REUSABLE-WORKFLOWS.md`](../../REUSABLE-WORKFLOWS.md) — **start here** |
| **Upgrade a repo that already uses them** | [`REUSABLE-WORKFLOWS.md`, "Upgrading a product repository to v4"](../../REUSABLE-WORKFLOWS.md#upgrading-a-product-repository-to-v4) |
| Copy a ready-made caller | [`caller-templates/`](../../caller-templates/) — the maintained originals |
| Wire a repo into the *whole* platform (all five governance repos, propose-back flow) | [Governance initialization checklist](GOVERNANCE-INITIALIZATION.md) |
| Understand the version-drift gate specifically | [`docs/setup-and-install.md`](../setup-and-install.md) |
| Know which rule IDs a gate enforces | [`CI-Enforcement-Matrix.md`](../../CI-Enforcement-Matrix.md) |
| Read the standards themselves | [`docs/standards-catalog.md`](../standards-catalog.md) |
| Wire a **brand-new** repo end to end | `starisian-technologies-proprietary-license` → `GOVERNANCE-SETUP.md` — *landing on that repo's open governance-wiring PR; not yet on its default branch* |
| Prove a repo can read the registries it depends on | [Verify registry access](../../cross-repo/cross-repo-access-and-installation.md#verify-registry-access) |
| Authenticate to another repo (Apps, secret and variable names, where private repos keep them) | [`cross-repo/cross-repo-access-and-installation.md`](../../cross-repo/cross-repo-access-and-installation.md) — the canonical home |

---

## The three things people get wrong

Everything else is in the documents above. These three cause most of the
failures, so they are stated once, here, at the point of use.

**1. Copy the caller template; do not hand-write the caller.**
`caller-templates/` has one file per repo type — `standards-php-wordpress.yml`,
`standards-react.yml`, `standards-node.yml`, `standards-docs.yml` (documentation
only), plus `dependabot.yml`. They sit
beside the workflows they call, so they are correct by construction. A
hand-written caller is how a repo ends up passing a secret the pinned tag does
not declare.

**2. Pin an exact release tag, and move `contract_ref` with it.**
Pin the latest `vX.Y.Z` release tag, looked up (`REUSABLE-WORKFLOWS.md`, "Pin an
exact release tag") — never `@main`, never the frozen `@v1` alias.
The `version-check` job's `contract_ref` **must equal** the `@vX.Y.Z` your
other jobs pin; bare `v1` is rejected at validation. Bump both in one commit.
`caller-templates/dependabot.yml` (required; REUSABLE-WORKFLOWS.md "CI cost rules") opens the PRs that move them.

**3. Advisory first; gate when clean.**
Every new gate starts `enforcement_mode: advisory` — violations warn, nothing
blocks. Flip to `gate` once the job reports zero violations. Wiring a gate must
never stall a team, and leaving it advisory forever must never become normal.

---

## Two known sharp edges

- **`react-enforcement.yml` and `node-enforcement.yml` declare no
  `workflow_call` secrets** and set up no git auth, although they run
  `pnpm install`. Do **not** add a `secrets:` block to those jobs unless the
  tag you pin declares one —
  workflow validation rejects a secret the callee does not declare, and the
  call fails at startup. A repo with private GitHub-hosted JS dependencies will
  fail in those jobs even when the `pnpm` job passes. Known platform gap; check
  this repo's tags for a release that ships the fix rather than working around
  it.
- **The `mode:` input is deprecated** in favour of `enforcement_mode`, with
  removal dated 2027-01-01. New callers set `enforcement_mode` only.

---

## Editing a workflow in this repo

**A change reaches consumers only through a release.** Nobody tags by hand
(ADR-053). Merge the change with a Conventional Commit message; release-please
opens or updates the release pull request, and merging that creates the new
`vX.Y.Z` tag and GitHub Release. Never move an existing tag. Then verify the
new tag exists:

```bash
git ls-remote --tags --refs origin | sed 's#.*refs/tags/##' | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -n1
```

Verify from that command, never from memory. A consumer pinned to a tag that
still points at the old commit sees no change and reports the workflow as
broken.

**Declare before callers pass.** A secret must appear in the callee's
`on.workflow_call.secrets` *and* be inside the tag a caller pins, before that
caller can pass it. Order is always: declare → release (merge the release
pull request) → callers bump their pin and pass.

**Mint steps use the canonical pattern.** Every `create-github-app-token`
step in this repo is SHA-pinned to a v3 release with a `# v3` comment and passes
`client-id:` (owner ruling 2026-11-04, resolving OD-2). The variable and secret
names are unchanged. Don't reintroduce `app-id:`, which v3.1.0 and later
deprecate. Outside an owner-approved change, never re-cut a green mint step to
match a document.
