import copy
import unittest
from prepare_prerelease import MSRV_JOB, MSRV_STEPS, PLATFORMS, REPO, STEPS, verify_ci, verify_policy

COMMIT = "a" * 40
RUN = {
    "id": 1, "run_attempt": 2, "head_sha": COMMIT, "head_branch": "main", "event": "push",
    "status": "completed", "conclusion": "success", "name": "CI",
    "repository": {"full_name": REPO}, "path": ".github/workflows/ci.yml",
}
JOBS = {"jobs": [
    {"name": f"Desktop checks ({name})", "id": i, "run_id": 1, "run_attempt": 2,
     "head_sha": COMMIT, "status": "completed", "conclusion": "success",
     "steps": [{"name": step, "conclusion": "success"} for step in STEPS]}
    for i, name in enumerate(PLATFORMS, start=2)
] + [
    {"name": MSRV_JOB, "id": 5, "run_id": 1, "run_attempt": 2,
     "head_sha": COMMIT, "status": "completed", "conclusion": "success",
     "steps": [{"name": step, "conclusion": "success"} for step in MSRV_STEPS]}
]}
POLICY = {
    "tested_rust_toolchain": "1.101.0", "minimum_supported_rust_version": "1.99.1",
    "rune_components_version": "0.1.0-rc.1", "status": "development",
    "rune_commit": "b" * 40,
    "rune_components_release_status": "unreleased",
    "rune_components_git_commit": None, "production_integration": False,
    "development_prerelease": {
        "tag": "v0.1.0-rc.1", "status": "candidate", "production_eligible": False
    },
}


class Prerelease(unittest.TestCase):
    def test_exact_identity(self):
        self.assertEqual(len(verify_ci(COMMIT, RUN, JOBS)), 4)
        self.assertEqual(verify_policy(POLICY), ("0.1.0-rc.1", "v0.1.0-rc.1"))

    def test_github_repository_casing(self):
        run = {**RUN, "repository": {"full_name": "bruceblink/Rune-components"}}
        self.assertEqual(len(verify_ci(COMMIT, run, JOBS)), 4)

    def test_wrong_source(self):
        with self.assertRaises(ValueError):
            verify_ci("b" * 40, RUN, JOBS)

    def test_pull_request_is_not_main_push(self):
        with self.assertRaises(ValueError):
            verify_ci(COMMIT, {**RUN, "event": "pull_request"}, JOBS)

    def test_wrong_workflow(self):
        with self.assertRaises(ValueError):
            verify_ci(COMMIT, {**RUN, "path": ".github/workflows/other.yml"}, JOBS)

    def test_missing_platform(self):
        with self.assertRaises(ValueError):
            verify_ci(COMMIT, RUN, {"jobs": JOBS["jobs"][:2]})

    def test_missing_msrv_job(self):
        with self.assertRaisesRegex(ValueError, "MSRV"):
            verify_ci(COMMIT, RUN, {"jobs": JOBS["jobs"][:-1]})

    def test_msrv_job_requires_every_step(self):
        for step in MSRV_STEPS:
            with self.subTest(step=step):
                jobs = copy.deepcopy(JOBS)
                entries = jobs["jobs"][-1]["steps"]
                for entry in entries:
                    if entry["name"] == step:
                        entry["conclusion"] = "skipped"
                with self.assertRaisesRegex(ValueError, "MSRV"):
                    verify_ci(COMMIT, RUN, jobs)

    def test_msrv_policy_is_required(self):
        policy = copy.deepcopy(POLICY)
        del policy["minimum_supported_rust_version"]
        with self.assertRaisesRegex(ValueError, "toolchain"):
            verify_policy(policy)

    def test_cancelled_job(self):
        jobs = copy.deepcopy(JOBS)
        jobs["jobs"][0]["conclusion"] = "cancelled"
        with self.assertRaises(ValueError):
            verify_ci(COMMIT, RUN, jobs)

    def test_step_skipped(self):
        jobs = copy.deepcopy(JOBS)
        jobs["jobs"][0]["steps"][0]["conclusion"] = "skipped"
        with self.assertRaises(ValueError):
            verify_ci(COMMIT, RUN, jobs)

    def test_stale_attempt(self):
        jobs = copy.deepcopy(JOBS)
        jobs["jobs"][0]["run_attempt"] = 1
        with self.assertRaises(ValueError):
            verify_ci(COMMIT, RUN, jobs)

    def test_no_production_promotion(self):
        with self.assertRaises(ValueError):
            verify_policy({**POLICY, "production_integration": True})
        with self.assertRaises(ValueError):
            verify_policy({**POLICY, "rune_components_release_status": "released"})

    def test_short_rune_commit(self):
        with self.assertRaises(ValueError):
            verify_policy({**POLICY, "rune_commit": "b" * 8})

    def test_wrong_tag(self):
        policy = copy.deepcopy(POLICY)
        policy["development_prerelease"]["tag"] = "v0.1.0"
        with self.assertRaises(ValueError):
            verify_policy(policy)


if __name__ == "__main__":
    unittest.main()
