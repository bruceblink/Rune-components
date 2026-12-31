"""Regression tests for the raw, all-platform baseline gate."""
import copy
import json
import pathlib
import shutil
import tempfile
import tomllib
import unittest
from unittest.mock import call, patch

import verify_baseline as baseline


ROOT = pathlib.Path(__file__).resolve().parents[1]


class BaselinePins(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((ROOT / "compatibility-policy.json").read_text())
        self.candidate = json.loads((ROOT / "integration/candidate-policy.json").read_text())
        self.directory = ROOT / "integration/candidate-siftivra"
        self.manifest = tomllib.loads((self.directory / "Cargo.toml").read_text())
        self.lock = tomllib.loads((self.directory / "Cargo.lock").read_text())

    def validate(self):
        baseline.validate_manifest(self.manifest, self.policy, self.directory, self.candidate)
        baseline.validate_lock(self.lock, self.policy, self.candidate,
                               theme="rune-theme-opencode" in self.manifest["dependencies"])

    def test_all_real_workspaces(self):
        for directory in [ROOT, *sorted((ROOT / "integration").glob("*/"))]:
            if not (directory / "Cargo.toml").exists():
                continue
            with self.subTest(directory=directory):
                candidate = self.candidate if directory.name.startswith("candidate-") else None
                manifest = tomllib.loads((directory / "Cargo.toml").read_text())
                lock = tomllib.loads((directory / "Cargo.lock").read_text())
                baseline.validate_manifest(manifest, self.policy, directory, candidate)
                baseline.validate_lock(lock, self.policy, candidate, root=directory == ROOT)

    def test_manifest_rejects_non_exact_sources(self):
        for change in (
            {"rev": self.policy["rune_commit"][:12]},
            {"branch": "main"}, {"tag": "v1"}, {"path": "../rune"},
            {"package": "another-package"},
            {"git": self.policy["rune_git_url"].removesuffix(".git")},
        ):
            with self.subTest(change=change):
                original = copy.deepcopy(self.manifest)
                self.manifest["dependencies"]["rune"].update(change)
                with self.assertRaises(ValueError):
                    self.validate()
                self.manifest = original

    def test_manifest_rejects_alias_of_rune(self):
        self.manifest["dependencies"]["alias"] = {
            "package": "rune", "git": self.policy["rune_git_url"],
            "rev": self.policy["rune_commit"],
        }
        with self.assertRaises(ValueError):
            self.validate()

    def test_optional_theme_must_use_the_same_pin(self):
        theme = {
            "git": self.policy["rune_git_url"], "rev": self.policy["rune_commit"],
            "version": "=" + self.policy["rune_version"],
        }
        self.manifest["dependencies"]["rune-theme-opencode"] = theme
        self.lock["package"].append({
            "name": "rune-theme-opencode", "version": self.policy["rune_version"],
            "source": baseline.expected_source(self.policy["rune_git_url"], self.policy["rune_commit"]),
        })
        self.validate()
        theme["rev"] = "f" * 40
        with self.assertRaises(ValueError):
            self.validate()

    def test_declared_theme_requires_correct_locked_version(self):
        self.manifest["dependencies"]["rune-theme-opencode"] = {
            "git": self.policy["rune_git_url"], "rev": self.policy["rune_commit"],
            "version": "=" + self.policy["rune_version"],
        }
        with self.assertRaisesRegex(ValueError, "missing locked packages.*rune-theme-opencode"):
            self.validate()
        self.lock["package"].append({
            "name": "rune-theme-opencode", "version": "99",
            "source": baseline.expected_source(self.policy["rune_git_url"], self.policy["rune_commit"]),
        })
        with self.assertRaisesRegex(ValueError, "rune-theme-opencode.*version"):
            self.validate()

    def test_default_command_checks_frozen_candidate_lock_before_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            for name in ("compatibility-policy.json", "rust-toolchain.toml", "Cargo.toml", "Cargo.lock",
                         "integration/candidate-policy.json"):
                destination = root / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, destination)
            for name in baseline.PROBES:
                destination = root / "integration" / name
                destination.mkdir()
                for filename in ("Cargo.toml", "Cargo.lock"):
                    shutil.copyfile(ROOT / "integration" / name / filename, destination / filename)
            lock = root / "integration/candidate-roamsend/Cargo.lock"
            with lock.open("a") as stream:
                stream.write('\n[[package]]\nname = "rune-platform-only"\nversion = "0.0.1"\n'
                             'source = "registry+https://example.invalid/index"\n')
            with patch.object(baseline, "ROOT", root), patch("sys.argv", ["verify_baseline.py"]):
                with self.assertRaisesRegex(ValueError, "candidate-roamsend.*rune-platform-only"):
                    baseline.main()

    def test_policy_rejects_short_revision(self):
        self.policy["rune_commit"] = self.policy["rune_commit"][:12]
        with self.assertRaises(ValueError):
            self.validate()

    def test_toolchain_pin_matches_policy_and_compiler(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            dev = self.policy["tested_rust_toolchain"]
            msrv = self.policy["minimum_supported_rust_version"]
            toolchain = root / "rust-toolchain.toml"
            toolchain.write_text(f'[toolchain]\nchannel = "{dev}"\n')
            with patch.object(baseline, "ROOT", root):
                for minimum, pin in ((False, dev), (True, msrv)):
                    with self.subTest(msrv=minimum), patch.object(
                        baseline.subprocess, "check_output",
                        side_effect=[f"release: {pin}\nhost: test-host\n", f"cargo {pin} (test)\n"],
                    ) as runner:
                        baseline.validate_toolchain(self.policy, msrv=minimum)
                        self.assertEqual(runner.call_args_list, [
                            call(["rustc", "-vV"], cwd=root, text=True),
                            call(["cargo", "-V"], cwd=root, text=True),
                        ])
                for minimum, wrong in ((False, msrv), (True, dev)):
                    with self.subTest(msrv=minimum), patch.object(
                        baseline.subprocess, "check_output", return_value=f"release: {wrong}\n"
                    ):
                        with self.assertRaisesRegex(ValueError, "rustc"):
                            baseline.validate_toolchain(self.policy, msrv=minimum)
                with patch.object(baseline.subprocess, "check_output",
                                  side_effect=[f"release: {msrv}\n", f"cargo {dev} (test)\n"]):
                    with self.assertRaisesRegex(ValueError, "cargo"):
                        baseline.validate_toolchain(self.policy, msrv=True)
                for bad_policy in (
                    {**self.policy, "tested_rust_toolchain": "stable"},
                    {**self.policy, "minimum_supported_rust_version": "1.99"},
                    {**self.policy, "minimum_supported_rust_version": "1.102.0"},
                ):
                    with self.assertRaisesRegex(ValueError, "toolchain"):
                        baseline.validate_toolchain(bad_policy)
                # Selecting the minimum compiler must never change the checked-in dev pin.
                toolchain.write_text(f'[toolchain]\nchannel = "{msrv}"\n')
                with self.assertRaisesRegex(ValueError, "toolchain declaration"):
                    baseline.validate_toolchain(self.policy, msrv=True)

    def test_rust_declarations_match_policy(self):
        baseline.validate_rust_declarations(self.policy)
        with self.assertRaisesRegex(ValueError, "MSRV"):
            baseline.validate_rust_declarations({
                **self.policy, "minimum_supported_rust_version": "1.98.0"
            })

    def test_msrv_preserves_frozen_lock_validation_before_metadata(self):
        with patch.object(baseline, "validate_workspaces",
                          side_effect=ValueError("frozen lock mismatch")), patch.object(
            baseline, "validate_toolchain"
        ) as toolchain, patch.object(baseline, "metadata") as metadata:
            with patch("sys.argv", ["verify_baseline.py", "--msrv"]):
                with self.assertRaisesRegex(ValueError, "frozen lock mismatch"):
                    baseline.main()
            toolchain.assert_not_called()
            metadata.assert_not_called()

    def test_lock_rejects_other_platform_source(self):
        self.lock["package"].append({
            "name": "rune-platform-only", "version": "0.0.1",
            "source": "registry+https://example.invalid/index",
        })
        with self.assertRaises(ValueError):
            self.validate()

    def test_lock_rejects_duplicate_transitive_source(self):
        package = next(p for p in self.lock["package"] if p["name"] == "rune-el")
        self.lock["package"].append(copy.deepcopy(package))
        with self.assertRaises(ValueError):
            self.validate()

    def test_candidate_version_and_source_are_historical(self):
        package = next(p for p in self.lock["package"] if p["name"] == "rune-components")
        package["version"] = self.policy["rune_components_version"]
        with self.assertRaises(ValueError):
            self.validate()

    def test_local_component_cannot_use_remote_or_other_path(self):
        directory = ROOT / "integration/siftivra"
        manifest = tomllib.loads((directory / "Cargo.toml").read_text())
        manifest["dependencies"]["rune-components"]["path"] = "../../crates/contracts"
        with self.assertRaises(ValueError):
            baseline.validate_manifest(manifest, self.policy, directory, None)


if __name__ == "__main__":
    unittest.main()
