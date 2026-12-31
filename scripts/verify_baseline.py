"""Verify exact Rune and component sources in all baseline workspaces."""
import argparse
import json
import pathlib
import re
import subprocess
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUNE = ("rune", "rune-kit-core")
OPTIONAL_RUNE = ("rune-theme-opencode",)
COMPONENTS = {"rune-components": "components", "rune-component-contracts": "contracts"}
PROBES = ("siftivra", "roamsend", "candidate-siftivra", "candidate-roamsend")


def expected_source(url, rev):
    if not isinstance(rev, str) or not re.fullmatch(r"[0-9a-f]{40}", rev):
        raise ValueError("Git revision must be a full 40-character commit")
    if not isinstance(url, str) or not url.startswith("https://"):
        raise ValueError("Git URL must be an HTTPS source")
    return f"git+{url}?rev={rev}#{rev}"


def component_identity(policy, candidate):
    if candidate is None:
        return policy["rune_components_version"], None
    if candidate.get("status") != "unreleased-candidate" or candidate.get("production_eligible") is not False:
        raise ValueError("expected an unreleased, non-production candidate")
    source = expected_source(policy["rune_components_git_url"], candidate["component_commit"])
    return candidate["component_version"], source


def dependency_tables(manifest, workspace):
    yield manifest["workspace"]["dependencies"] if workspace else manifest["dependencies"]
    if not workspace:
        for section in ("dev-dependencies", "build-dependencies"):
            yield manifest.get(section, {})
        for target in manifest.get("target", {}).values():
            for section in ("dependencies", "dev-dependencies", "build-dependencies"):
                yield target.get(section, {})


def validate_manifest(manifest, policy, directory, candidate):
    expected_source(policy["rune_git_url"], policy["rune_commit"])
    version, component_source = component_identity(policy, candidate)
    tables = list(dependency_tables(manifest, directory == ROOT))
    direct_rune = (*RUNE, *(name for name in OPTIONAL_RUNE if name in tables[0]))
    for name in (*direct_rune, *COMPONENTS):
        dep = tables[0].get(name)
        if not isinstance(dep, dict) or "package" in dep:
            raise ValueError(f"{name}: expected a direct, unaliased dependency")
        if name in direct_rune:
            if (dep.get("git"), dep.get("rev")) != (policy["rune_git_url"], policy["rune_commit"]):
                raise ValueError(f"{name}: expected the exact Rune Git pin")
            if any(key in dep for key in ("path", "branch", "tag", "registry", "workspace")):
                raise ValueError(f"{name}: conflicting Rune source")
            if name in OPTIONAL_RUNE and dep.get("version") != "=" + policy["rune_version"]:
                raise ValueError(f"{name}: expected exact Rune version")
        elif component_source:
            if (dep.get("git"), dep.get("rev")) != (
                policy["rune_components_git_url"], candidate["component_commit"]
            ) or any(key in dep for key in ("path", "branch", "tag", "registry", "workspace")):
                raise ValueError(f"{name}: expected the historical candidate Git pin")
        else:
            path = dep.get("path")
            if not isinstance(path, str) or (directory / path).resolve() != (ROOT / "crates" / COMPONENTS[name]).resolve():
                raise ValueError(f"{name}: unexpected local component path")
            if any(key in dep for key in ("git", "rev", "branch", "tag", "registry", "workspace")):
                raise ValueError(f"{name}: conflicting local component source")
        if name in COMPONENTS and dep.get("version") != "=" + version:
            raise ValueError(f"{name}: expected exact component version")
    for table in tables:
        for name, dep in table.items():
            if isinstance(dep, dict) and dep.get("package") in (*RUNE, *OPTIONAL_RUNE):
                raise ValueError(f"{name}: aliased Rune dependency")
            if table is not tables[0] and name in (*RUNE, *OPTIONAL_RUNE):
                raise ValueError(f"{name}: duplicate Rune declaration")


def validate_lock(lock, policy, candidate, root=False, theme=False):
    rune_source = expected_source(policy["rune_git_url"], policy["rune_commit"])
    version, component_source = component_identity(policy, candidate)
    expected = {
        **{name: (policy["rune_version"], rune_source) for name in RUNE},
        **{name: (version, component_source) for name in COMPONENTS},
    }
    if theme:
        expected.update({name: (policy["rune_version"], rune_source) for name in OPTIONAL_RUNE})
    seen = set()
    for package in lock["package"]:
        name, source = package["name"], package.get("source")
        if name in expected:
            if (package["version"], source) != expected[name]:
                raise ValueError(f"{name}: locked version or source mismatch")
        elif root and name == "rune-components-gallery":
            if (package["version"], source) != (version, None):
                raise ValueError(f"{name}: unexpected Gallery source")
        elif name.startswith("rune-") or name == "rune":
            if source != rune_source:
                raise ValueError(f"{name}: unexpected Rune source")
        if name == "rune" or name.startswith("rune-"):
            if name in seen:
                raise ValueError(f"{name}: duplicate Rune package")
            seen.add(name)
        if source and source.startswith("git+") and source not in (rune_source, component_source):
            raise ValueError(f"{name}: unexpected Git source")
    missing = set(expected) - seen
    if missing:
        raise ValueError(f"missing locked packages: {', '.join(sorted(missing))}")


def validate_workspaces(policy, candidate):
    directories = [ROOT, *(ROOT / "integration" / name for name in PROBES)]
    for directory in directories:
        historical = candidate if directory.name.startswith("candidate-") else None
        try:
            manifest = tomllib.loads((directory / "Cargo.toml").read_text())
            lock = tomllib.loads((directory / "Cargo.lock").read_text())
            validate_manifest(manifest, policy, directory, historical)
            dependencies = next(dependency_tables(manifest, directory == ROOT))
            validate_lock(lock, policy, historical, root=directory == ROOT,
                          theme=any(name in dependencies for name in OPTIONAL_RUNE))
        except (ValueError, KeyError, OSError) as err:
            raise ValueError(f"{directory.relative_to(ROOT)}: {err}") from err
        print(f"{directory.relative_to(ROOT)}: PASS all-platform lock and manifest")


def validate_graph(data, policy):
    names = [*RUNE, *COMPONENTS]
    result = {}
    src = expected_source(policy["rune_git_url"], policy["rune_commit"])
    for name in names:
        matches = [p for p in data["packages"] if p["name"] == name]
        if len(matches) != 1:
            raise ValueError(f"{name}: expected one package, got {len(matches)}")
        package = matches[0]
        expected = (policy["rune_version"], src) if name in RUNE else (policy["rune_components_version"], None)
        if (package["version"], package["source"]) != expected:
            raise ValueError(f"{name}: source/version mismatch")
        if name in COMPONENTS:
            manifest = ROOT / "crates" / COMPONENTS[name] / "Cargo.toml"
            if pathlib.Path(package["manifest_path"]).resolve() != manifest.resolve():
                raise ValueError(f"{name}: unexpected local component source")
        result[name] = (package["version"], package["source"], package["manifest_path"])
    for package in data["packages"]:
        if (package["source"] or "").startswith("git+") and package["source"] != src:
            raise ValueError(f"unexpected git source: {package['name']}: {package['source']}")
    return result


def metadata(root, target, offline):
    cmd = ["cargo", "metadata", "--format-version", "1", "--locked", "--filter-platform", target]
    if offline:
        cmd.append("--offline")
    return json.loads(subprocess.check_output(cmd, cwd=root, text=True))


def toolchain_pins(policy):
    dev = policy.get("tested_rust_toolchain")
    msrv = policy.get("minimum_supported_rust_version")
    for pin in (dev, msrv):
        if not isinstance(pin, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", pin):
            raise ValueError("toolchain policy must specify exact stable development and minimum versions")
    if tuple(map(int, msrv.split("."))) > tuple(map(int, dev.split("."))):
        raise ValueError("minimum toolchain exceeds development toolchain")
    return dev, msrv


def validate_rust_declarations(policy):
    _, msrv = toolchain_pins(policy)
    workspace = tomllib.loads((ROOT / "Cargo.toml").read_text())["workspace"]
    if workspace.get("resolver") != "3":
        raise ValueError("expected workspace resolver 3 for Rust Edition 2024")
    # Historical candidates remain immutable and retain their original declarations.
    members = [*(ROOT / member for member in workspace["members"]),
               ROOT / "integration/siftivra", ROOT / "integration/roamsend"]
    for directory in members:
        package = tomllib.loads((directory / "Cargo.toml").read_text())["package"]
        if package.get("edition") != "2024" or package.get("rust-version") != msrv:
            raise ValueError(f"{directory.relative_to(ROOT)}: expected edition 2024 and MSRV {msrv}")


def validate_toolchain(policy, *, msrv=False):
    dev, minimum = toolchain_pins(policy)
    toolchain = tomllib.loads((ROOT / "rust-toolchain.toml").read_text())
    if toolchain["toolchain"]["channel"] != dev:
        raise ValueError("development toolchain declaration differs from policy")
    pin = minimum if msrv else dev
    version = subprocess.check_output(["rustc", "-vV"], cwd=ROOT, text=True)
    releases = [line.removeprefix("release: ") for line in version.splitlines() if line.startswith("release: ")]
    if releases != [pin]:
        raise ValueError(f"rustc release differs from toolchain policy {pin}")
    cargo = subprocess.check_output(["cargo", "-V"], cwd=ROOT, text=True).split()
    if len(cargo) < 2 or cargo[:2] != ["cargo", pin]:
        raise ValueError(f"cargo release differs from toolchain policy {pin}")
    return version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--consumers", action="store_true")
    parser.add_argument("--msrv", action="store_true",
                        help="require the exact minimum toolchain instead of the development toolchain")
    args = parser.parse_args()
    policy = json.loads((ROOT / "compatibility-policy.json").read_text())
    candidate = json.loads((ROOT / "integration/candidate-policy.json").read_text())
    validate_workspaces(policy, candidate)
    validate_rust_declarations(policy)
    version = validate_toolchain(policy, msrv=args.msrv)
    print(f"PASS: {'MSRV' if args.msrv else 'development'} toolchain and Edition 2024 declarations")
    if not args.target:
        args.target = next(x.split(": ", 1)[1] for x in version.splitlines() if x.startswith("host: "))
    result = validate_graph(metadata(ROOT, args.target, args.offline), policy)
    for name, (version, source, _) in result.items():
        print(name, version, source or "workspace")
    if args.consumers:
        check_consumers(args, policy, result)
    print("PASS: immutable Rune Git revision and single local component source; no production migration")


def check_consumers(args, policy, result):
    for name, directory, source_dir in [("Siftivra", "siftivra", "siftivra"), ("RoamSend", "roamsend", "roamsend-pr9")]:
        product = ROOT.parent / "source" / source_dir
        head = subprocess.check_output(["git", "-C", str(product), "rev-parse", "HEAD"], text=True).strip()
        if head != policy["consumers"][name]["probe_source_commit"]:
            raise ValueError(f"{name}: product checkout mismatch")
        subprocess.run(["git", "-C", str(product), "diff", "--exit-code", "HEAD", "--"],
                       check=True, stdout=subprocess.DEVNULL)
        if validate_graph(metadata(ROOT / "integration" / directory, args.target, args.offline), policy) != result:
            raise ValueError(f"{name}: consumer graph mismatch")
        print(name, "PASS: same exact source graph (probe only)")


if __name__ == "__main__":
    main()
