"""Read immutable consumer Git blobs; never modify a checkout or approve a release."""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tomllib

WORKSPACES = {
    "Siftivra": "apps/desktop",
    "RoamSend": "experiments/rune-r0",
    "PAP": "apps/desktop/rune-du0",
}
RUNE_URLS = {"https://github.com/anomalyco/rune.git", "https://github.com/anomalyco/rune"}
COMPONENT_URL = "https://github.com/bruceblink/rune-components.git"
COMPONENTS = {"rune-components", "rune-component-contracts"}
SHA = re.compile(r"[0-9a-f]{40}")
PIN = re.compile(r"git\+([^?#]+)\?rev=([0-9a-f]{40})#([0-9a-f]{40})")


def immutable_source(name, source):
    match = PIN.fullmatch(source or "")
    if not match or match[2] != match[3]:
        raise ValueError(f"{name}: not an immutable Git source")
    urls = {COMPONENT_URL} if name in COMPONENTS else RUNE_URLS
    if match[1] not in urls:
        raise ValueError(f"{name}: unexpected Git source")
    return match[1], match[2]


def collect_packages(lock):
    result = {}
    for package in lock["package"]:
        name = package["name"]
        if name != "rune" and not name.startswith("rune-"):
            continue
        if name in result:
            raise ValueError(f"{name}: multiple Cargo package identities")
        source = package.get("source")
        immutable_source(name, source)
        result[name] = {"version": package["version"], "source": source}
    if "rune" not in result:
        raise ValueError("Rune missing from Cargo.lock")
    for group in (set(result) - COMPONENTS, set(result) & COMPONENTS):
        if len({result[name]["source"] for name in group}) > 1:
            raise ValueError("different Git identities within one dependency family")
    if set(result) & COMPONENTS and not COMPONENTS <= set(result):
        raise ValueError("component and contracts must both resolve")
    if COMPONENTS <= set(result) and len({result[name]["version"] for name in COMPONENTS}) != 1:
        raise ValueError("component and contracts versions differ")
    return result


def direct_declarations(manifest, packages):
    # The three recorded workspaces are single-package roots. Do not pretend
    # to interpret an arbitrary Cargo workspace or patch registry.
    if "patch" in manifest or "replace" in manifest:
        raise ValueError("manifest overrides require separate review")
    if manifest.get("workspace", {}).get("members"):
        raise ValueError("multi-package workspace requires separate review")
    result = []
    groups = ([(str(), manifest)] +
              [(f"target.{name}.", data) for name, data in manifest.get("target", {}).items()])
    for prefix, section in groups:
        for kind in ("dependencies", "dev-dependencies", "build-dependencies"):
            for alias, dependency in section.get(kind, {}).items():
                dep = dependency if isinstance(dependency, dict) else {}
                name = dep.get("package", alias)
                if name not in packages:
                    if name == "rune" or name.startswith("rune-"):
                        raise ValueError(f"{name}: declared but missing from lock")
                    continue
                if dep.get("workspace"):
                    raise ValueError(f"{name}: inherited declaration requires separate review")
                if any(key in dep for key in ("path", "branch", "tag", "registry", "registry-index")):
                    raise ValueError(f"{name}: declaration is not an exact Git pin")
                url, rev = immutable_source(name, packages[name]["source"])
                if (dep.get("git"), dep.get("rev")) != (url, rev):
                    raise ValueError(f"{name}: manifest and lock Git identities differ")
                if name in COMPONENTS and dep.get("version") != "=" + packages[name]["version"]:
                    raise ValueError(f"{name}: component version must be exact")
                result.append({"section": prefix + kind, "alias": alias, "name": name,
                               "git": url, "rev": rev, "version": dep.get("version"),
                               "default_features": dep.get("default-features", True),
                               "features": sorted(dep.get("features", [])),
                               "optional": dep.get("optional", False)})
    if not any(item["name"] == "rune" for item in result):
        raise ValueError("direct Rune declaration missing")
    return sorted(result, key=lambda item: (item["section"], item["alias"]))


class Snapshot:
    def __init__(self, repo, commit):
        self.repo = repo
        self.commit = commit
        if not SHA.fullmatch(commit):
            raise ValueError("consumer commit must be a complete 40-digit SHA")
        resolved = self.git("rev-parse", "--verify", commit + "^{commit}").decode().strip()
        if resolved != commit:
            raise ValueError("consumer commit does not identify the requested Git commit")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], stderr=subprocess.PIPE)

    def blob(self, path):
        return self.git("show", f"{self.commit}:{path}")

    def exists(self, path):
        return bool(self.git("ls-tree", self.commit, "--", path))

    def toolchain(self, workspace):
        for parent in [workspace, *workspace.parents]:
            path = (parent / "rust-toolchain.toml").as_posix()
            if self.exists(path):
                raw = self.blob(path)
                channel = tomllib.loads(raw.decode())["toolchain"]["channel"]
                if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", channel):
                    raise ValueError("toolchain channel is not a fixed stable version")
                return path, raw, channel
        raise ValueError("no tracked rust-toolchain.toml found")


def inspect(snapshot, workspace):
    directory = pathlib.PurePosixPath(workspace)
    manifest_path = (directory / "Cargo.toml").as_posix()
    lock_path = (directory / "Cargo.lock").as_posix()
    manifest_bytes, lock_bytes = snapshot.blob(manifest_path), snapshot.blob(lock_path)
    manifest, lock = map(lambda raw: tomllib.loads(raw.decode()), (manifest_bytes, lock_bytes))
    packages = collect_packages(lock)
    toolchain_path, toolchain_bytes, channel = snapshot.toolchain(directory)
    return {
        "commit": snapshot.commit, "workspace": workspace,
        "files": {path: hashlib.sha256(raw).hexdigest() for path, raw in
                  ((manifest_path, manifest_bytes), (lock_path, lock_bytes),
                   (toolchain_path, toolchain_bytes))},
        "rust_version": manifest["package"].get("rust-version"),
        "toolchain": channel, "direct_dependencies": direct_declarations(manifest, packages),
        "packages": packages,
    }


def compare(products):
    if set(products) != set(WORKSPACES):
        raise ValueError("exactly Siftivra, RoamSend and PAP are required")
    issues = []
    required = ("rune", "rune-kit-core", "rune-components", "rune-component-contracts")
    for name in required:
        identities = [p["packages"].get(name) for p in products.values()]
        absent = [label for label, p in products.items() if name not in p["packages"]]
        if absent:
            issues.append({"package": name, "issue": "absent", "consumers": absent})
        present = [item for item in identities if item is not None]
        if present and any(item != present[0] for item in present[1:]):
            issues.append({"package": name, "issue": "different_locked_identity"})
    # Package presence can legitimately vary with features. Shared package
    # identities cannot silently diverge, even for transitive Rune crates.
    all_names = set().union(*(p["packages"] for p in products.values()))
    different = []
    for name in sorted(all_names - set(required)):
        shared = [p["packages"][name] for p in products.values() if name in p["packages"]]
        if any(item != shared[0] for item in shared[1:]):
            different.append(name)
    if different:
        issues.append({"issue": "different_shared_package_identities", "packages": different})
    if len({p["toolchain"] for p in products.values()}) != 1:
        issues.append({"issue": "different_toolchain"})
    return {"status": "mismatch" if issues else "aligned_lock_identities_only",
            "release_eligible": False, "issues": issues, "products": products}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in WORKSPACES:
        parser.add_argument("--" + name.lower(), nargs=2, required=True, metavar=("REPO", "SHA"))
    args = parser.parse_args()
    try:
        products = {name: inspect(Snapshot(*getattr(args, name.lower())), workspace)
                    for name, workspace in WORKSPACES.items()}
        report = compare(products)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as err:
        print(f"Audit input invalid: {err}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if report["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
