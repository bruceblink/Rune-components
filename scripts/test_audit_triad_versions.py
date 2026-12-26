import copy
import pathlib
import subprocess
import tempfile
import unittest

from audit_triad_versions import (
    COMPONENT_URL, WORKSPACES, Snapshot, collect_packages, compare, direct_declarations, inspect,
)


RUNE_URL = "https://github.com/anomalyco/rune.git"
REV = "1" * 40
COMPONENT_REV = "2" * 40


def source(url, rev):
    return f"git+{url}?rev={rev}#{rev}"


def package(name, version, url, rev):
    return {"name": name, "version": version, "source": source(url, rev)}


def lock():
    return {"package": [
        package("rune", "0.0.1", RUNE_URL, REV),
        package("rune-kit-core", "0.0.1", RUNE_URL, REV),
        package("rune-el", "0.0.1", RUNE_URL, REV),
        package("rune-components", "0.1.0", COMPONENT_URL, COMPONENT_REV),
        package("rune-component-contracts", "0.1.0", COMPONENT_URL, COMPONENT_REV),
    ]}


def manifest():
    return {"dependencies": {
        "rune": {"git": RUNE_URL, "rev": REV, "features": ["text-edit", "a11y-tree"],
                 "default-features": False},
        "components": {"package": "rune-components", "git": COMPONENT_URL,
                       "rev": COMPONENT_REV, "version": "=0.1.0"},
    }}


def products():
    return {name: {"packages": collect_packages(lock()), "toolchain": "1.99.1"}
            for name in WORKSPACES}


class TriadVersions(unittest.TestCase):
    def test_aligned_locks_never_approve_release(self):
        report = compare(products())
        self.assertEqual(report["status"], "aligned_lock_identities_only")
        self.assertFalse(report["release_eligible"])

    def test_missing_consumer_rejected(self):
        data = products()
        del data["PAP"]
        with self.assertRaisesRegex(ValueError, "exactly"):
            compare(data)

    def test_missing_components_and_toolchain_detected(self):
        data = products()
        del data["Siftivra"]["packages"]["rune-components"]
        data["RoamSend"]["toolchain"] = "1.100.1"
        issues = compare(data)["issues"]
        self.assertIn({"package": "rune-components", "issue": "absent",
                       "consumers": ["Siftivra"]}, issues)
        self.assertIn({"issue": "different_toolchain"}, issues)

    def test_git_url_spelling_is_not_normalized(self):
        data = products()
        data["Siftivra"]["packages"]["rune"]["source"] = source(RUNE_URL[:-4], REV)
        self.assertIn({"package": "rune", "issue": "different_locked_identity"},
                      compare(data)["issues"])

    def test_transitive_shared_mismatch_is_reported(self):
        data = products()
        data["PAP"]["packages"]["rune-el"]["version"] = "99"
        self.assertIn({"issue": "different_shared_package_identities", "packages": ["rune-el"]},
                      compare(data)["issues"])

    def test_optional_package_set_difference_not_false_mismatch(self):
        data = products()
        del data["PAP"]["packages"]["rune-el"]
        self.assertEqual(compare(data)["issues"], [])

    def test_duplicate_packages_rejected(self):
        data = lock()
        data["package"].append(copy.deepcopy(data["package"][0]))
        with self.assertRaisesRegex(ValueError, "multiple Cargo package"):
            collect_packages(data)

    def test_unpinned_or_wrong_resolved_revision_rejected(self):
        for invalid in ("git+" + RUNE_URL + "#" + REV, source(RUNE_URL, REV)[:-1] + "2",
                        "registry+https://example.invalid"):
            with self.subTest(invalid=invalid):
                data = lock()
                data["package"][0]["source"] = invalid
                with self.assertRaisesRegex(ValueError, "immutable"):
                    collect_packages(data)

    def test_mixed_upstream_identity_rejected(self):
        data = lock()
        data["package"][1]["source"] = source(RUNE_URL, "3" * 40)
        with self.assertRaisesRegex(ValueError, "different Git identities"):
            collect_packages(data)

    def test_component_contract_version_and_presence(self):
        data = lock()
        data["package"][-1]["version"] = "0.2.0"
        with self.assertRaisesRegex(ValueError, "versions differ"):
            collect_packages(data)
        data["package"].pop()
        with self.assertRaisesRegex(ValueError, "both resolve"):
            collect_packages(data)

    def test_manifest_features_and_alias(self):
        deps = direct_declarations(manifest(), collect_packages(lock()))
        self.assertEqual(deps[0]["alias"], "components")
        self.assertEqual(deps[1]["features"], ["a11y-tree", "text-edit"])
        self.assertFalse(deps[1]["default_features"])

    def test_manifest_mutable_wrong_pin_and_version(self):
        for attribute, val, msg in (("branch", "main", "exact Git"),
                                     ("rev", "3"*40, "identities differ"),
                                     ("version", "0.1.0", "version must be exact")):
            with self.subTest(attribute=attribute):
                data = manifest()
                data["dependencies"]["components"][attribute] = val
                with self.assertRaisesRegex(ValueError, msg):
                    direct_declarations(data, collect_packages(lock()))

    def test_git_commit_blobs_not_working_tree(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = pathlib.Path(temporary)
            def git(*args):
                return subprocess.check_output(["git", "-C", temporary, *args],
                                               stderr=subprocess.PIPE).decode().strip()
            git("init", "-q")
            git("config", "user.name", "Synthetic Test")
            git("config", "user.email", "synthetic@example.invalid")
            (repo / "desktop").mkdir()
            cargo = repo / "desktop/Cargo.toml"
            cargo.write_text('[package]\nrust-version = "1.99.1"\n[dependencies]\n'
                             f'rune = {{git = "{RUNE_URL}", rev = "{REV}"}}\n')
            (repo / "desktop/Cargo.lock").write_text(
                'version = 4\n[[package]]\nname = "rune"\nversion = "0.0.1"\n'
                f'source = "{source(RUNE_URL, REV)}"\n')
            (repo / "rust-toolchain.toml").write_text('[toolchain]\nchannel = "1.99.1"\n')
            git("add", ".")
            git("commit", "-qm", "synthetic")
            commit = git("rev-parse", "HEAD")
            original = inspect(Snapshot(repo, commit), "desktop")
            cargo.write_text("invalid TOML")
            self.assertEqual(inspect(Snapshot(repo, commit), "desktop"), original)
            self.assertIn("rust-toolchain.toml", original["files"])
            with self.assertRaisesRegex(ValueError, "complete"):
                Snapshot(repo, commit[:7])
            (repo / "rust-toolchain.toml").write_text('[toolchain]\nchannel = "stable"\n')
            git("add", "rust-toolchain.toml")
            git("commit", "-qm", "floating toolchain")
            with self.assertRaisesRegex(ValueError, "fixed stable"):
                inspect(Snapshot(repo, git("rev-parse", "HEAD")), "desktop")


if __name__ == "__main__":
    unittest.main()
