"""Prepare an immutable development-source artifact after exact main CI.

Reads raw GitHub Actions REST receipts supplied by the release operator.
Does not authenticate, create tags, publish or approve a production release.
"""
import argparse
import gzip
import hashlib
import io
import json
import pathlib
import re
import platform
import subprocess
import zlib
import tarfile
import tomllib

from verify_baseline import toolchain_pins

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = "bruceblink/rune-components"
PLATFORMS = ("ubuntu-latest", "macos-latest", "windows-latest")
STEPS = (
    "Toolchain", "Format owned code", "Dependency and release gate tests", "Lint workspace",
    "Contract and headless runtime tests",
    "Native Gallery build (not an OS-window acceptance)", "Reference visual evidence",
    "Run actions/upload-artifact@v4",
)
MSRV_JOB = "MSRV checks (ubuntu-latest)"
MSRV_STEPS = (
    "MSRV toolchain", "MSRV dependency gate", "MSRV contract tests",
    "MSRV component check", "MSRV visual check", "MSRV OpenCode check",
    "MSRV native-perf check", "Run actions/upload-artifact@v4",
)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_ci(commit, run, jobs):
    if (run.get("head_sha"), run.get("head_branch"), run.get("event"),
        run.get("status"), run.get("conclusion"), run.get("name"),
        run.get("repository", {}).get("full_name", "").casefold(), run.get("path")) != (
        commit, "main", "push", "completed", "success", "CI", REPO, ".github/workflows/ci.yml"
    ):
        raise ValueError("expected completed successful CI push on exact remote main commit")
    expected = {f"Desktop checks ({name})" for name in PLATFORMS} | {MSRV_JOB}
    entries = jobs.get("jobs", [])
    if len(entries) != len(expected) or {job.get("name") for job in entries} != expected:
        raise ValueError("expected exactly three desktop CI jobs and one MSRV job")
    for job in entries:
        if (job.get("run_id"), job.get("head_sha"), job.get("status"),
            job.get("conclusion"), job.get("run_attempt")) != (
            run.get("id"), commit, "completed", "success", run.get("run_attempt")
        ):
            raise ValueError(f"{job['name']}: wrong CI identity or result")
        steps = {step.get("name"): step.get("conclusion") for step in job.get("steps", [])}
        required = MSRV_STEPS if job["name"] == MSRV_JOB else STEPS
        if any(steps.get(name) != "success" for name in required):
            raise ValueError(f"{job['name']}: mandatory step missing or not successful")
    return {job["name"]: job["id"] for job in entries}


def verify_policy(policy):
    toolchain_pins(policy)
    version = policy.get("rune_components_version", "")
    expected_tag = "v" + version
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+-rc\.[1-9][0-9]*", version):
        raise ValueError("expected a fixed release candidate Cargo version")
    if (policy.get("status"), policy.get("rune_components_release_status"),
        policy.get("rune_components_git_commit"), policy.get("production_integration"),
        policy.get("development_prerelease")) != (
        "development", "unreleased", None, False,
        {"tag": expected_tag, "status": "candidate", "production_eligible": False}
    ):
        raise ValueError("release candidate policy must not authorize production")
    if policy.get('production_integration') is not False or policy['development_prerelease'].get('production_eligible') is not False:
        raise ValueError('production flags must be explicit false')
    if not re.fullmatch(r'[0-9a-f]{40}', policy.get('rune_commit','')):
        raise ValueError('Rune commit must be frozen')
    return version, expected_tag


def generate(commit, run, jobs, out):
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or git("rev-parse", "HEAD").decode().strip() != commit:
        raise ValueError("expected full SHA of checked out exact commit")
    if git("status", "--porcelain"):
        raise ValueError("requires a clean checkout")
    job_ids = verify_ci(commit, run, jobs)
    policy = json.loads(git("show", f"{commit}:compatibility-policy.json"))
    version, tag = verify_policy(policy)
    manifest_paths = ["crates/components/Cargo.toml", "crates/contracts/Cargo.toml",
                      "apps/gallery/Cargo.toml"]
    hashes = {}
    for path in [*manifest_paths, "Cargo.toml", "Cargo.lock", "compatibility-policy.json",
                 "rust-toolchain.toml", "LICENSE", "NOTICE"]:
        raw = git("show", f"{commit}:{path}")
        hashes[path] = sha256(raw)
        if path in manifest_paths:
            package = tomllib.loads(raw.decode())["package"]
            if (package["version"], package.get("publish"), package["license"]) != (
                version, False, "GPL-3.0-or-later"
            ):
                raise ValueError(f"{path}: version, registry policy or license mismatch")
            if (package.get("edition"), package.get("rust-version")) != (
                "2024", policy["minimum_supported_rust_version"]
            ):
                raise ValueError(f"{path}: Edition or MSRV mismatch")
    lock = tomllib.loads(git("show", f"{commit}:Cargo.lock").decode())
    expected_rune = f"git+{policy['rune_git_url']}?rev={policy['rune_commit']}#{policy['rune_commit']}"
    for name in ("rune", "rune-kit-core"):
        entries = [package for package in lock["package"] if package["name"] == name]
        if len(entries) != 1 or (entries[0]["version"], entries[0].get("source")) != (
            policy["rune_version"], expected_rune
        ):
            raise ValueError(f"{name}: locked version or source mismatch")
    if any(package.get("source", "").startswith("git+") and package["source"] != expected_rune
           for package in lock["package"]):
        raise ValueError("unexpected locked Git source")
    toolchain = tomllib.loads(git("show", f"{commit}:rust-toolchain.toml").decode())
    if toolchain["toolchain"]["channel"] != policy["tested_rust_toolchain"]:
        raise ValueError("toolchain policy mismatch")
    for package_name in ("rune-components", "rune-component-contracts", "rune-components-gallery"):
        entries = [p for p in lock["package"] if p["name"] == package_name]
        if len(entries) != 1 or entries[0]["version"] != version or entries[0].get("source"):
            raise ValueError(f"{package_name}: local locked package version mismatch")
    prefix = f"rune-components-{version}/"
    archive_raw = git("archive", "--format=tar", "--prefix=" + prefix, commit)
    output = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=output, mtime=0) as compressed:
        compressed.write(archive_raw)
    archive = output.getvalue()
    # Verify every tracked file in the archive against its immutable Git blob.
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        files = [entry for entry in tar.getmembers() if entry.isfile()]
        paths = {entry.name.removeprefix(prefix) for entry in files}
        tracked = set(git("ls-tree", "-r", "--name-only", "-z", commit).decode().rstrip("\0").split("\0"))
        if paths != tracked:
            raise ValueError("archive does not contain exactly the tracked source files")
        for entry in files:
            if tar.extractfile(entry).read() != git("show", f"{commit}:{entry.name.removeprefix(prefix)}"):
                raise ValueError(f"{entry.name}: archive content mismatch")
    name = f"rune-components-{version}-source.tar.gz"
    manifest = {
        "schema_version": 1, "kind": "development-source-prerelease",
        "production_eligible": False, "production_integration": False,
        "formal_release": False, "native_device_acceptance": "NOT_COMPLETE",
        "consumer_production_locks": "NOT_RUN",
        "repository": REPO, "tag": tag, "component_version": version,
        "source_commit": commit, "source_tree": git("rev-parse", f"{commit}^{{tree}}").decode().strip(),
        "rune_commit": policy["rune_commit"], "rune_git_url": policy["rune_git_url"],
        "toolchain": policy["tested_rust_toolchain"],
        "minimum_supported_rust_version": policy["minimum_supported_rust_version"],
        "license": "GPL-3.0-or-later",
        "source_files_sha256": hashes,
        "source_archive": {"name": name, "sha256": sha256(archive), "bytes": len(archive),
                           "tracked_files": len(files), "compression_level": 9,
                           "python": platform.python_version(), "zlib": zlib.ZLIB_RUNTIME_VERSION,
                           "git": git("--version").decode().strip()},
        "hosted_ci": {"run_id": run["id"], "run_attempt": run["run_attempt"], "jobs": job_ids},
    }
    out.mkdir(parents=True, exist_ok=False)
    (out / name).write_bytes(archive)
    manifest_raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    (out / "prerelease-manifest.json").write_bytes(manifest_raw)
    (out / "SHA256SUMS").write_text(
        f"{sha256(archive)}  {name}\n{sha256(manifest_raw)}  prerelease-manifest.json\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--run-json", type=pathlib.Path, required=True)
    parser.add_argument("--jobs-json", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("output must be outside the source checkout")
    result = generate(args.commit, json.loads(args.run_json.read_text()),
                      json.loads(args.jobs_json.read_text()), args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
