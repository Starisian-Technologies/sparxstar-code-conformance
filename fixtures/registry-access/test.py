#!/usr/bin/env python3
"""Self-test for verify-registry-access.yml.

Runs the workflow's own `plan` and `verify` scripts against a mock `gh`, and
checks the workflow and its caller template for what a script run cannot show:
token scope, triggers, credentials and permissions. No network, no credentials.
"""
import json
import os
import re
import stat
import subprocess
import tempfile
import unittest

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORKFLOW = f"{ROOT}/.github/workflows/verify-registry-access.yml"
TEMPLATE = f"{ROOT}/caller-templates/registry-access.yml"
OWNER = "Starisian-Technologies"
REVISION = "a" * 40
RESTRICTED = "RESTRICTED-RESPONSE-TEXT"

# Stands in for `gh api`. The token is the role name, so the mock also proves
# that each registry is read with its own token. Every reply that the workflow
# must not show carries the RESTRICTED marker.
MOCK_GH = r'''#!/usr/bin/env python3
import json, os, sys
state = json.load(open(os.environ["MOCK_STATE"]))
args = sys.argv[1:]
with open(os.environ["MOCK_CALLS"], "a") as f:
    f.write(json.dumps(args) + "\n")
print(state["restricted"], file=sys.stderr)
assert args[:3] == ["api", "--method", "GET"], args
path, rest = args[3], args[4:]
role = os.environ["GH_TOKEN"]
repo = f'{state["owner"]}/{state["slug"][role]}'
fault = state["faults"].get(role, "")
def deny():
    print(json.dumps({"message": state["restricted"]})); sys.exit(1)
if path == "installation/repositories":
    if fault == "scope-denied": deny()
    print({"scope-wide": f"2 {repo}", "scope-other": f'1 {state["owner"]}/other'}.get(fault, f"1 {repo}"))
elif path == f"repos/{repo}/commits/HEAD":
    if fault == "no-access": deny()
    print("not-a-revision" if fault == "bad-revision" else state["revision"])
elif path == f"repos/{repo}/contents/SETUP.md":
    # The default branch moves right after it was resolved: a read that does not
    # name the resolved commit finds nothing.
    if fault == "no-reference" or f'ref={state["revision"]}' not in rest: deny()
    print("dir" if fault == "not-a-file" else "file")
else:
    deny()
'''


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load(path):
    return yaml.safe_load(read(path))


def triggers(doc):
    return doc.get("on", doc.get(True))  # YAML 1.1 reads the key `on` as true


WF = load(WORKFLOW)
STEPS = WF["jobs"]["verify"]["steps"]
SCRIPT = {s["id"]: s["run"] for s in STEPS if s.get("id") in ("plan", "verify")}
MINTS = [s for s in STEPS if "uses" in s]
ROLES = ("governance", "product-specs", "contracts")
# Registry names come from the mint steps. The mock answers only for these, so
# the scripts must use the same names.
SLUG = {role: step["with"]["repositories"] for role, step in zip(ROLES, MINTS)}


class Run(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        gh = f"{self.dir}/gh"
        with open(gh, "w") as f:
            f.write(MOCK_GH)
        os.chmod(gh, os.stat(gh).st_mode | stat.S_IXUSR)

    def bash(self, step, env):
        for name in ("output", "summary", "calls"):
            open(f"{self.dir}/{name}", "w").close()
        full = {
            "PATH": f"{self.dir}:{os.environ['PATH']}",
            "GITHUB_OUTPUT": f"{self.dir}/output",
            "GITHUB_STEP_SUMMARY": f"{self.dir}/summary",
            "MOCK_CALLS": f"{self.dir}/calls",
            "MOCK_STATE": f"{self.dir}/state.json",
            **env,
        }
        done = subprocess.run(
            ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", SCRIPT[step]],
            env=full, capture_output=True, text=True, cwd=self.dir)
        files = [read(f"{self.dir}/{name}") for name in ("output", "summary", "calls")]
        return (done.returncode, done.stdout + done.stderr, *files)

    # ── plan ────────────────────────────────────────────────
    def plan(self, **over):
        env = {
            "EVENT": "workflow_dispatch", "REF": "refs/heads/main", "DEFAULT_BRANCH": "main",
            "VISIBILITY": "private", "REGISTRIES": "governance product-specs contracts",
            "RECORD_EVIDENCE": "false", "HAS_CLIENT_ID": "true", "HAS_PRIVATE_KEY": "true", **over}
        return self.bash("plan", env)

    def refused(self, expect, **over):
        code, log, out, _, _ = self.plan(**over)
        self.assertEqual(code, 1, log)
        self.assertIn(expect, log)
        self.assertEqual(out, "", "a refused run must not request any token")
        return log

    def test_plan_accepts_trusted_runs(self):
        for over in ({}, {"EVENT": "push"}, {"REGISTRIES": " contracts\n governance "}):
            code, log, out, _, _ = self.plan(**over)
            self.assertEqual(code, 0, log)
        self.assertEqual(out, "roles=contracts governance\ncontracts=true\ngovernance=true\n")

    def test_a_single_declared_registry_requests_one_token(self):
        for role in ROLES:
            code, log, out, _, _ = self.plan(REGISTRIES=role)
            self.assertEqual(code, 0, log)
            self.assertEqual(out, f"roles={role}\n{role}=true\n")

    def test_plan_refuses_untrusted_events_and_branches(self):
        for event in ("pull_request", "pull_request_target", "schedule", "workflow_run", "issue_comment", ""):
            self.refused("never on a pull request", EVENT=event)
        for ref in ("refs/heads/topic", "refs/tags/main", "refs/pull/1/merge", ""):
            self.refused("on the default branch", REF=ref)
        self.refused("on the default branch", DEFAULT_BRANCH="", REF="refs/heads/")

    def test_plan_refuses_unapproved_targets_without_echoing_them(self):
        for bad in ("private-thing", "../contracts", "contracts;id", "$(id)", "*", "Governance",
                    f"{OWNER}/private-thing"):
            log = self.refused("not approved", REGISTRIES=f"governance {bad}")
            self.assertNotIn("private-thing", log)
            self.assertNotIn("uid=", log)
        for empty in ("", "  \n "):
            self.refused("at least one", REGISTRIES=empty)
        self.refused("twice", REGISTRIES="contracts contracts")

    def test_plan_reports_each_missing_credential(self):
        log = self.refused("credential unavailable", HAS_CLIENT_ID="false", HAS_PRIVATE_KEY="false")
        self.assertIn("COMPOSER_RESOLVER_CLIENT_ID", log)
        self.assertIn("COMPOSER_RESOLVER_PRIVATE_KEY", log)
        self.assertNotIn("PRIVATE_KEY", self.refused("CLIENT_ID", HAS_CLIENT_ID="false"))
        self.assertNotIn("CLIENT_ID", self.refused("PRIVATE_KEY", HAS_PRIVATE_KEY="false"))

    def test_a_missing_credential_still_reports_every_declared_registry(self):
        for roles in (ROLES, ROLES[:1]):
            for missing in ("HAS_CLIENT_ID", "HAS_PRIVATE_KEY"):
                code, log, out, summary, _ = self.plan(**{"REGISTRIES": " ".join(roles), missing: "false"})
                self.assertEqual((code, out), (1, ""), log)
                rows = [line for line in summary.splitlines() if "| blocked |" in line]
                self.assertEqual(rows, [f"| {n} | blocked | credential unavailable |"
                                        for n in range(1, len(roles) + 1)])
                # The mask commands must carry the names; nothing else may.
                shown = [line for line in log.splitlines() if not line.startswith("::add-mask::")]
                self.assertNothingRestricted("\n".join(shown), summary)

    def test_plan_refuses_evidence_in_a_public_repository(self):
        for visibility in ("public", ""):
            self.refused("public repository", RECORD_EVIDENCE="true", VISIBILITY=visibility)
        for visibility in ("private", "internal"):
            self.assertEqual(self.plan(RECORD_EVIDENCE="true", VISIBILITY=visibility)[0], 0)

    # ── verify ──────────────────────────────────────────────
    def verify(self, faults=None, roles="governance product-specs contracts", missing=(), **over):
        with open(f"{self.dir}/state.json", "w") as f:
            json.dump({"owner": OWNER, "slug": SLUG, "revision": REVISION, "faults": faults or {},
                       "restricted": RESTRICTED}, f)
        token = lambda r: "" if r in missing else r
        env = {
            "ROLES": roles, "TOKEN_GOVERNANCE": token("governance"),
            "TOKEN_PRODUCT_SPECS": token("product-specs"), "TOKEN_CONTRACTS": token("contracts"),
            "RECORD_EVIDENCE": "false", "VISIBILITY": "private",
            "SOURCE_REPOSITORY": f"{OWNER}/fixture", "RUN_URL": "https://example.invalid/run/1", **over}
        return self.bash("verify", env)

    def assertNothingRestricted(self, *texts):
        for text in texts:
            for secret in (RESTRICTED, REVISION, *SLUG.values()):
                self.assertNotIn(secret, text)

    def test_all_registries_verified_at_the_resolved_commit(self):
        code, log, _, summary, calls = self.verify()
        self.assertEqual(code, 0, log)
        self.assertEqual(log.count(": verified"), 3)
        # Every content read names the commit resolved before it.
        reads = [c for c in calls.splitlines() if "/contents/" in c]
        self.assertEqual(len(reads), 3)
        for call in reads:
            self.assertIn(f"ref={REVISION}", call)
        self.assertNothingRestricted(log, summary)

    def test_each_failure_has_its_category_and_fails_the_run(self):
        cases = {
            "scope-denied": "token scope not verified", "scope-wide": "token scope not verified",
            "scope-other": "token scope not verified", "no-access": "revision not verified",
            "bad-revision": "revision not verified", "no-reference": "reference file not verified",
            "not-a-file": "reference file not verified"}
        for fault, category in cases.items():
            with self.subTest(fault):
                code, log, _, summary, _ = self.verify({"contracts": fault}, roles="contracts")
                self.assertEqual(code, 1, log)
                self.assertIn(f"Registry 1 of 1: blocked ({category})", log)
                self.assertIn(f"| 1 | blocked | {category} |", summary)
                self.assertNothingRestricted(log, summary)

    def test_mixed_outcomes_are_all_reported_and_fail(self):
        code, log, _, summary, _ = self.verify({"product-specs": "no-access"}, missing=("governance",))
        self.assertEqual(code, 1)
        self.assertIn("Registry 1 of 3: blocked (token unavailable)", log)
        self.assertIn("Registry 2 of 3: blocked (revision not verified)", log)
        self.assertIn("Registry 3 of 3: verified", log)
        self.assertIn("2 of 3 registries not verified", log)
        self.assertNothingRestricted(log, summary)

    def test_a_token_too_wide_is_never_used_to_read(self):
        *_, calls = self.verify({"contracts": "scope-wide"}, roles="contracts")
        self.assertNotIn("repos/", calls)

    def test_nothing_to_verify_is_not_success(self):
        self.assertEqual(self.verify(roles="")[0], 1)
        self.assertEqual(self.verify(roles="other")[0], 1)

    def test_evidence_is_opt_in_and_never_public(self):
        for over in ({}, {"RECORD_EVIDENCE": "true", "VISIBILITY": "public"}):
            code, log, _, summary, _ = self.verify(**over)
            self.assertEqual(code, 0, log)
            self.assertNotIn("Access record", summary)
            # Access is verified, but the revision evidence is not.
            for text in (log, summary):
                self.assertIn("Revision record: pending", text)
                self.assertNotIn(REVISION, text)
            self.assertNothingRestricted(summary)

    def test_evidence_keeps_revisions_out_of_the_record(self):
        code, log, _, summary, _ = self.verify({"contracts": "no-access"}, RECORD_EVIDENCE="true")
        self.assertEqual(code, 1)
        self.assertNotIn("Revision record: pending", log + summary)
        record, revisions = summary.split("### Verified revisions")
        self.assertIn("| Source | Target | Integration | Mechanism | Date | Run | Outcome | Category |", record)
        self.assertIn("| blocked | revision not verified |", record)
        self.assertNothingRestricted(record, log)
        self.assertEqual(revisions.count(REVISION), 2)  # verified registries only
        self.assertNotIn("contracts", revisions)
        self.assertNotIn(RESTRICTED, summary)


class Workflow(unittest.TestCase):
    """What the workflow and the template declare."""

    def test_each_token_reaches_one_registry_with_contents_read_only(self):
        self.assertEqual(len(MINTS), len(ROLES))
        self.assertEqual(len(set(SLUG.values())), len(ROLES))
        for role, step in zip(ROLES, MINTS):
            self.assertEqual(step["id"], f"token-{role}")
            self.assertRegex(step["uses"], r"^actions/create-github-app-token@[0-9a-f]{40}$")
            self.assertEqual(step["if"], f"steps.plan.outputs.{role} == 'true'")
            self.assertIs(step["continue-on-error"], True)
            self.assertNotRegex(step["name"], "(?i)govern|product|contract")
            self.assertEqual(step["with"], {
                "client-id": "${{ vars.COMPOSER_RESOLVER_CLIENT_ID }}",
                "private-key": "${{ secrets.COMPOSER_RESOLVER_PRIVATE_KEY }}",
                "owner": OWNER, "repositories": SLUG[role], "permission-contents": "read"})
            self.assertRegex(SLUG[role], r"^sparxstar-[a-z-]+-registry$")

    def test_context_and_list_are_checked_before_any_token(self):
        self.assertEqual(STEPS[0]["id"], "plan")
        self.assertEqual(STEPS[-1]["id"], "verify")
        self.assertNotIn("continue-on-error", STEPS[0])
        self.assertNotIn("continue-on-error", STEPS[-1])
        self.assertNotIn("continue-on-error", WF["jobs"]["verify"])

    def test_no_input_or_secret_is_interpolated_into_a_script(self):
        for step_id, script in SCRIPT.items():
            self.assertNotIn("${{", script, step_id)

    def test_the_key_never_reaches_a_shell(self):
        for step in STEPS:
            for name, value in step.get("env", {}).items():
                if "secrets." in str(value):
                    self.assertEqual(value, "${{ secrets.COMPOSER_RESOLVER_PRIVATE_KEY != '' }}", name)

    def test_only_the_approved_credentials_and_no_permissions(self):
        text = read(WORKFLOW)
        self.assertEqual(set(re.findall(r"secrets\.(\w+)", text)), {"COMPOSER_RESOLVER_PRIVATE_KEY"})
        self.assertEqual(set(re.findall(r"vars\.(\w+)", text)), {"COMPOSER_RESOLVER_CLIENT_ID"})
        self.assertEqual(WF["permissions"], {})
        self.assertNotIn("permissions", WF["jobs"]["verify"])
        self.assertEqual(list(triggers(WF)), ["workflow_call"])
        self.assertEqual(set(triggers(WF)["workflow_call"]["inputs"]), {"registries", "record_evidence"})
        self.assertIs(triggers(WF)["workflow_call"]["inputs"]["record_evidence"]["default"], False)

    def test_masks_every_registry_name(self):
        code = SCRIPT["plan"].split("case", 1)[0]
        done = subprocess.run(["bash", "-c", code], capture_output=True, text=True, check=True)
        self.assertEqual(sorted(done.stdout.split()), sorted(f"::add-mask::{s}" for s in SLUG.values()))

    def test_template_runs_only_in_trusted_contexts(self):
        doc = load(TEMPLATE)
        on = triggers(doc)
        self.assertEqual(set(on), {"workflow_dispatch", "push"})
        self.assertEqual(on["push"], {
            "branches": ["main"], "paths": [".github/workflows/registry-access.yml"]})
        self.assertIs(doc["concurrency"]["cancel-in-progress"], False)
        self.assertIn("github.run_id", doc["concurrency"]["group"])
        self.assertEqual(doc["permissions"], {})
        (job,) = doc["jobs"].values()
        self.assertEqual(job["uses"], f"{OWNER}/sparxstar-code-conformance/.github/workflows/"
                                      "verify-registry-access.yml@RELEASE_TAG")
        self.assertEqual(job["secrets"], {
            "COMPOSER_RESOLVER_PRIVATE_KEY": "${{ secrets.COMPOSER_RESOLVER_PRIVATE_KEY }}"})
        self.assertNotIn("record_evidence", job["with"])

    def test_template_selects_no_registry_until_the_adopter_does(self):
        (job,) = load(TEMPLATE)["jobs"].values()
        self.assertEqual(job["with"]["registries"], "")

    def test_documentation_template_installs_no_application_tooling(self):
        doc = load(f"{ROOT}/caller-templates/standards-docs.yml")
        used = {j["uses"].split("/")[-1].split("@")[0] for j in doc["jobs"].values()}
        self.assertEqual(used, {"changed-paths.yml", "markdownlint.yml", "credential-policy.yml",
                                "version-drift-enforcement.yml"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
