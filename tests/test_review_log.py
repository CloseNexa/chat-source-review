import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from review_log import review

ROOT = Path(__file__).resolve().parents[1]


class ReviewLogTest(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((ROOT / "examples/pass.json").read_text())

    def test_matching_observations_pass(self):
        self.assertEqual(review(self.document), {"cases": 2, "mismatches": []})

    def test_stale_version_and_lost_handoff_are_independent_findings(self):
        result = review(json.loads((ROOT / "examples/fail.json").read_text()))
        self.assertEqual([(x["case_id"], x["field"]) for x in result["mismatches"]],
                         [("returns-01", "version"), ("exception-01", "outcome")])

    def test_different_workspace_is_detected_with_identical_source_names(self):
        self.document["cases"][0]["observed_workspace"] = "demo-store-b"
        result = review(self.document)
        self.assertEqual([x["field"] for x in result["mismatches"]], ["workspace"])

    def test_duplicate_id_is_rejected(self):
        self.document["cases"].append(copy.deepcopy(self.document["cases"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            review(self.document)

    def test_missing_and_blank_evidence_are_rejected(self):
        for invalid in (None, "", " ", 2):
            with self.subTest(invalid=invalid):
                self.document["cases"][0]["observed_version"] = invalid
                with self.assertRaisesRegex(ValueError, "observed_version"):
                    review(self.document)

    def test_unknown_outcome_is_rejected(self):
        self.document["cases"][0]["observed_outcome"] = "probably_ok"
        with self.assertRaisesRegex(ValueError, "Unknown outcome"):
            review(self.document)

    def test_empty_cases_are_rejected(self):
        with self.assertRaises(ValueError):
            review({"cases": []})

    def test_cli_exit_codes_distinguish_pass_failure_and_input_error(self):
        for name, expected in (("pass.json", 0), ("fail.json", 1), ("missing.json", 2)):
            with self.subTest(name=name):
                result = subprocess.run([sys.executable, str(ROOT / "review_log.py"),
                                         str(ROOT / "examples" / name)], capture_output=True)
                self.assertEqual(result.returncode, expected)


if __name__ == "__main__":
    unittest.main()
