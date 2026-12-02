"""Exercise the shared finalizer shell with local API fixtures, no network."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/semver-release-finalize.yml"
STEP = yaml.safe_load(WORKFLOW.read_text())["jobs"]["finalize"]["steps"][-1]["run"]
PREPARE = yaml.safe_load((WORKFLOW.parent / "semver-release.yml").read_text())
PREPARE_STEPS = PREPARE["jobs"]["release"]["steps"]
PREPARE_CONFIG = next(step["run"] for step in PREPARE_STEPS if step["name"].startswith("Require draft"))
PREPARE_VERIFY = next(step["run"] for step in PREPARE_STEPS if step["name"].startswith("Verify draft"))
PREPARE_WRITE = next(step["run"] for step in PREPARE_STEPS if step.get("id") == "rp")
SHA = "a" * 40
DIGEST = "sha256:" + hashlib.sha256(b"zip fixture").hexdigest()
ZIP = "plugin.zip"

MOCK = r'''#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys

args = sys.argv[1:]
case = json.loads(Path(os.environ["FIXTURE"]).read_text())
state = Path(os.environ["STATE"])
assets = json.loads(state.read_text())
sha, digest = case["sha"], case["digest"]
draft = case.get("draft", True)
with open(os.environ["CALLS"], "a") as log:
    print(" ".join(args), file=log)
output = None
if args[0] == "api":
    if "/git/ref/tags/" in args[1]:
        output = {"type": "tag", "sha": "b" * 40}
    elif "/git/tags/" in args[1]:
        calls = Path(os.environ["CALLS"]).read_text().count("/git/tags/")
        moved = case.get("moved_tag") and calls > 1
        output = {"type": "commit", "sha": "c" * 40 if moved else case.get("tag_sha", sha)}
    elif args[1] == "--paginate" and "/actions/runs/" in args[-1]:
        output = [{"jobs": [{"name": "plugin", "conclusion": case.get("producer", "success")},
                            {"name": "finalize / finalize", "conclusion": "failure"}]}]
    elif "/actions/runs/" in args[1]:
        if "--jq" in args:
            print("4")
            sys.exit(0)
        source = args[1].endswith("/92")
        output = {"id": 92 if source else 91, "workflow_id": 4,
                  "head_repository": {"full_name": "example/repo"}, "head_branch": "main",
                  "event": "push" if source else "workflow_dispatch",
                  "conclusion": "failure" if source else None}
    elif args[1] == "--paginate" and "/assets?" in args[-1]:
        output = [assets]
    elif args[1] == "--paginate":
        output = [[{"tag_name": "v1.2.3", "draft": draft, "id": 12, "target_commitish": sha,
                    "immutable": case.get("immutable", True),
                    "author": {"login": case.get("author", "sparxstar-contract-sync[bot]")}}]]
    elif args[1:3] == ["--method", "PATCH"]:
        Path(os.environ["CALLS"] + ".published").touch()
        output = {"draft": False}
    elif args[1].endswith("/releases/12"):
        if "--jq" in args:
            print("true" if draft else "false")
            sys.exit(0)
        assert os.environ["GH_TOKEN"] == "fixture"
        assert Path(os.environ["CALLS"] + ".published").exists()
        output = {"tag_name": "v1.2.3", "target_commitish": sha,
                  "draft": False, "immutable": case.get("immutable", True)}
elif args[:2] == ["run", "download"]:
    if case.get("download_failure"):
        sys.exit(1)
    target = Path(args[-1])
    target.mkdir()
    (target / "plugin.zip").write_bytes(b"zip fixture")
    (target / "provenance.json").write_text(json.dumps(
        {"asset": "plugin.zip", "sha": case.get("artifact_sha", sha),
         "tag": "v1.2.3", "digest": digest}))
elif args[:2] == ["release", "upload"]:
    if not draft:
        sys.exit(1)
    name = Path(args[-1]).name
    if name == "plugin.zip":
        assets = [a for a in assets if a["name"] != name]
        assets.append({"name": name, "digest": digest, "state": "uploaded"})
        state.write_text(json.dumps(assets))
elif args[:2] == ["release", "download"]:
    if case.get("manifest_missing"):
        sys.exit(1)
    Path("release-provenance.json").write_text(json.dumps(
        {"tag": "v1.2.3", "sha": sha, "assets": {"plugin.zip": digest}}))
else:
    sys.exit(99)
if output is not None:
    print(json.dumps(output))
'''


case_count = 0


def run(case=None, *, assets="[]", images="[]", packages="[]", run_id="91",
        succeeds, publishes, asset_upload=False, step=STEP):
    global case_count
    case_count += 1
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "gh").write_text(MOCK)
        (root / "gh").chmod(0o755)
        state = root / "release-assets.json"
        (root / "docker").write_text("""#!/bin/bash
[ "${IMAGE_OK:-}" = 1 ] || exit 1
case "$1 $2" in
  "inspect --format")
    case "$3" in
      *revision*) echo "$RELEASE_SHA";;
      *version*) echo "$RELEASE_VERSION";;
      *source*) echo https://github.com/example/repo;;
      *RepoDigests*) echo 'ghcr.io/example/container@sha256:abc';;
    esac;;
  "buildx imagetools") echo '"sha256:abc"';;
esac
""")
        (root / "docker").chmod(0o755)
        (root / "npm").write_text("""#!/bin/bash
[ "${PACKAGE_OK:-}" = 1 ] || exit 1
[ "$NODE_AUTH_TOKEN" = fixture ] || exit 1
grep -Fxq '//npm.pkg.github.com/:_authToken=${NODE_AUTH_TOKEN}' "$2" || exit 1
printf '{"version":"%s","gitHead":"%s"}\n' "$RELEASE_VERSION" "$RELEASE_SHA"
""")
        (root / "npm").chmod(0o755)
        fixture = {"sha": SHA, "digest": DIGEST, **(case or {})}
        (root / "fixture.json").write_text(json.dumps(fixture))
        library = root / "release-please-library/node_modules/release-please"
        library.mkdir(parents=True)
        (library / "index.js").write_text("""
module.exports = {
  GitHub: { create: async () => ({}) },
  Manifest: { fromManifest: async () => ({
    repositoryConfig: { '.': {draft: process.env.LOADED_DRAFT === '1', forceTag: true} },
    createReleases: async () => {
      require('node:fs').appendFileSync(process.env.CALLS, 'release-please write\\n');
      return [{ sha: process.env.RELEASE_SHA, tagName: 'v1.2.3', version: '1.2.3' }];
    }
  }) }
};
""")
        deployed = [{"name": ZIP, "digest": DIGEST, "state": "uploaded"}]
        state.write_text(json.dumps(deployed if fixture.get("existing_asset") else []))
        env = {
            **os.environ, "PATH": f"{root}:{os.environ['PATH']}", "TMPDIR": tmp,
            "FIXTURE": str(root / "fixture.json"), "STATE": str(state),
            "CALLS": str(root / "calls"), "GITHUB_STEP_SUMMARY": str(root / "summary"),
            "GITHUB_REPOSITORY": "example/repo", "GITHUB_REPOSITORY_OWNER": "example",
            "GITHUB_ACTOR": "fixture", "GITHUB_SERVER_URL": "https://github.com",
            "DEFAULT_BRANCH": "main", "GITHUB_RUN_ID": "91", "ARTIFACT_RUN_ID": run_id,
            "RELEASE_TAG": "v1.2.3", "RELEASE_VERSION": "1.2.3", "RELEASE_SHA": SHA,
            "TAG": "v1.2.3", "SHA": SHA, "VERSION": "1.2.3",
            "IMAGE_OK": str(int(bool(fixture.get("image_ok")))),
            "PACKAGE_OK": str(int(bool(fixture.get("package_ok")))),
            "ARTIFACT_READ_TOKEN": "fixture",
            "RUNNER_TEMP": tmp, "GITHUB_OUTPUT": str(root / "out"),
            "LOADED_DRAFT": "0" if fixture.get("remote_not_draft") else "1",
            "EXPECTED_ASSETS": assets,
            "EXPECTED_IMAGES": images, "EXPECTED_PACKAGES": packages,
        }
        result = subprocess.run(["bash", "-c", step], env=env, capture_output=True, text=True)
        calls = (root / "calls").read_text() if (root / "calls").exists() else ""
        assert (result.returncode == 0) == succeeds, (fixture, calls, result.stderr)
        assert ("--method PATCH" in calls) == publishes, calls
        assert ("--clobber asset-plugin.zip/plugin.zip" in calls) == asset_upload, calls
        if step == PREPARE_WRITE:
            assert ("release-please write" in calls) == succeeds, calls


required = '["plugin.zip"]'
run(succeeds=True, publishes=True)  # explicitly empty
run(assets="", succeeds=False, publishes=False)
run({"tag_sha": "c" * 40}, succeeds=False, publishes=False)
run({"author": "unapproved-author"}, succeeds=False, publishes=False)
run(assets=required, succeeds=True, publishes=True, asset_upload=True)
run(assets=required, run_id="92", succeeds=True, publishes=True, asset_upload=True)
run({"download_failure": True}, assets=required, run_id="92", succeeds=False, publishes=False)
run({"producer": "failure"}, assets=required, run_id="92", succeeds=False, publishes=False)
run({"artifact_sha": "c" * 40}, assets=required, succeeds=False, publishes=False)
run({"existing_asset": True}, assets=required, succeeds=True, publishes=True)
run({"draft": False, "existing_asset": True}, assets=required, succeeds=True, publishes=False)
run({"draft": False}, assets=required, succeeds=False, publishes=False)
run({"draft": False, "immutable": False}, succeeds=False, publishes=False)
run({"immutable": False}, succeeds=False, publishes=True)
run({"moved_tag": True}, succeeds=False, publishes=False)
run(succeeds=True, publishes=False, step=PREPARE_WRITE)
run({"remote_not_draft": True}, succeeds=False, publishes=False, step=PREPARE_WRITE)
run({"draft": False, "manifest_missing": True}, assets=required, succeeds=False, publishes=False)
run(images='["ghcr.io/example/container"]', succeeds=False, publishes=False)
run(packages='["@example/package"]', succeeds=False, publishes=False)
run({"image_ok": True}, images='["ghcr.io/example/container"]', succeeds=True, publishes=True)
run({"package_ok": True}, packages='["@example/package"]', succeeds=True, publishes=True)
run({"image_ok": True, "package_ok": True}, assets=required,
    images='["ghcr.io/example/container"]', packages='["@example/package"]',
    succeeds=True, publishes=True, asset_upload=True)
run(succeeds=True, publishes=False, step=PREPARE_VERIFY)
run({"draft": False}, succeeds=False, publishes=False, step=PREPARE_VERIFY)
run({"tag_sha": "c" * 40}, succeeds=False, publishes=False, step=PREPARE_VERIFY)

with tempfile.TemporaryDirectory() as directory:
    config = Path(directory) / "config.json"
    baseline = json.loads((ROOT / "release-please-config.json").read_text())
    for key in ("draft", "force-tag-creation", None):
        case_count += 1
        candidate = json.loads(json.dumps(baseline))
        if key:
            candidate["packages"]["."][key] = False
        config.write_text(json.dumps(candidate))
        outcome = subprocess.run(["bash", "-c", PREPARE_CONFIG],
                                 env={**os.environ, "CONFIG_FILE": str(config)})
        assert (outcome.returncode == 0) == (key is None)

print(f"{case_count} draft preparation and finalization fixtures passed")
