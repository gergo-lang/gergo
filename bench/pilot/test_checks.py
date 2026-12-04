# SPDX-License-Identifier: MPL-2.0

import json
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from contracts import contract_results, load_contracts
from run import publish_checked


class PublicationTests(unittest.TestCase):
    def test_publishes_only_with_an_expected_revision(self):
        git = Mock(return_value=CompletedProcess([], 0))
        self.assertEqual(publish_checked(git, "refs/heads/test", "new", "old"), "applied")
        git.assert_called_once_with("update-ref", "refs/heads/test", "new", "old", check=False)

    def test_moved_reference_uses_the_observed_value(self):
        git = Mock(side_effect=[CompletedProcess([], 1, stderr="échec"), CompletedProcess([], 0, stdout="moved\n")])
        self.assertEqual(publish_checked(git, "test", "new", "old"), "stale_revision")
        git.assert_called_with("rev-parse", "--verify", "--quiet", "test", check=False)

    def test_removed_reference_is_stale(self):
        git = Mock(side_effect=[CompletedProcess([], 1, stderr="update failed"), CompletedProcess([], 1)])
        self.assertEqual(publish_checked(git, "test", "new", "old"), "stale_revision")

    def test_failure_on_the_same_revision_is_an_error(self):
        git = Mock(side_effect=[CompletedProcess([], 1, stderr="lock failure"), CompletedProcess([], 0, stdout="old\n")])
        with self.assertRaisesRegex(RuntimeError, "lock failure"):
            publish_checked(git, "test", "new", "old")


class ContractTests(unittest.TestCase):
    entries = [{"id": "preview", "requirement": "Preserve the interval.", "tests": ["TestPreview", "TestBounds"]}]

    def test_requires_all_named_tests_to_pass(self):
        for observed, expected in (
            ({"TestPreview": "pass", "TestBounds": "pass"}, "passed"),
            ({"TestPreview": "pass", "TestBounds": "fail"}, "failed"),
            ({"TestPreview": "skip", "TestBounds": "pass"}, "unknown"),
            ({"TestPreview": "pass"}, "unknown"),
        ):
            with self.subTest(observed=observed):
                self.assertEqual(contract_results(self.entries, observed)["preview"]["status"], expected)

    def test_loads_valid_entries_and_rejects_invalid_manifests(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "contract.json"
            path.write_text(json.dumps({"version": 1, "contracts": self.entries}), encoding="utf-8")
            self.assertEqual(load_contracts(path), self.entries)
            for entries in ([], self.entries * 2, [dict(self.entries[0], tests=["Test.*"])],
                            [dict(self.entries[0], tests=[["TestPreview"]])]):
                with self.subTest(entries=entries):
                    path.write_text(json.dumps({"version": 1, "contracts": entries}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_contracts(path)
