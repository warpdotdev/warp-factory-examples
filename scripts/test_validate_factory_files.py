#!/usr/bin/env python3
"""Regression tests for the vendored server-validation helper."""
from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import validate_factory_files as validator

URL = "https://validator.example/api/v1/factory-files/validate"
VALID = b'{"schema_version":"v1alpha1","diagnostics":[]}'


def http_error(code):
    return urllib.error.HTTPError(URL, code, "test response", {}, None)


class ValidatorTest(unittest.TestCase):
    def test_rejected_forwarded_token_retries_once_without_auth(self):
        for code in (401, 403):
            with self.subTest(code=code):
                response = mock.MagicMock()
                response.__enter__.return_value.read.return_value = VALID
                with mock.patch.object(
                    validator.urllib.request, "urlopen",
                    side_effect=[http_error(code), response],
                ) as request, contextlib.redirect_stderr(io.StringIO()) as warning:
                    result = validator._request_json(URL, "synthetic-token", {"files": []})
                self.assertEqual(result["diagnostics"], [])
                first, second = [call.args[0] for call in request.call_args_list]
                self.assertEqual(first.get_header("Authorization"), "Bearer synthetic-token")
                self.assertIsNone(second.get_header("Authorization"))
                self.assertEqual(first.data, second.data)
                self.assertIn("retrying without it", warning.getvalue())

    def test_other_errors_and_unauthenticated_rejection_do_not_retry(self):
        for token, error in (
            ("synthetic-token", http_error(500)),
            (None, http_error(401)),
            ("synthetic-token", OSError("unreachable")),
        ):
            with self.subTest(token=bool(token), error=type(error).__name__):
                with mock.patch.object(
                    validator.urllib.request, "urlopen", side_effect=error,
                ) as request, self.assertRaises(validator.NotValidated):
                    validator._request_json(URL, token, {"files": []})
                self.assertEqual(request.call_count, 1)

    def test_failed_retry_remains_unvalidated(self):
        for retry_error in (http_error(403), OSError("unreachable")):
            with self.subTest(error=type(retry_error).__name__):
                with mock.patch.object(
                    validator.urllib.request, "urlopen",
                    side_effect=[http_error(401), retry_error],
                ) as request, contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(validator.NotValidated):
                        validator._request_json(URL, "synthetic-token", {"files": []})
                self.assertEqual(request.call_count, 2)

    def test_cli_distinguishes_valid_diagnostics_and_not_validated(self):
        outcomes = (
            (validator.Outcome("v1alpha1", []), 0),
            (validator.Outcome("v1alpha1", [validator.Problem("factory.yaml", "bad")]), 1),
            (validator.NotValidated("unreachable"), 2),
        )
        for outcome, code in outcomes:
            with self.subTest(code=code):
                kwargs = {"side_effect": outcome} if isinstance(outcome, Exception) else {
                    "return_value": outcome,
                }
                with mock.patch.object(validator, "validate", **kwargs), mock.patch(
                    "sys.argv", ["validate_factory_files.py", ".", "--json"],
                ), contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(validator.main(), code)
                report = json.loads(output.getvalue())
                self.assertEqual(report["validated"], code != 2)
                if code != 2:
                    self.assertEqual(report["valid"], code == 0)
                    self.assertIn("state-dependent apply checks were not run", report["disclosure"])

    def test_collects_complete_example_resource_tree(self):
        root = Path(__file__).resolve().parent.parent / "examples/sdlc-issue-to-pr"
        files, problems = validator.collect_tree(root)
        expected = {"factory.yaml"}
        for pattern in (
            "agents/*/agent.md", "workers/*/worker.md",
            "automations/*/automation.md", "runners/*.yaml", "scorers/*/scorer.md",
        ):
            expected.update(path.relative_to(root).as_posix() for path in root.glob(pattern))
        self.assertEqual(problems, [])
        self.assertEqual({file["path"] for file in files}, expected)

    def test_collects_workers_layout_and_skill_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "factory.yaml").write_text("schemaVersion: v1alpha1\n")
            (root / "workers/foreman").mkdir(parents=True)
            (root / "workers/foreman/worker.md").write_text("---\nworkerRole: FOREMAN\n---\n")
            (root / "workers/reviewer/skills/review-standards").mkdir(parents=True)
            (root / "workers/reviewer/worker.md").write_text("---\nworkerRole: REVIEW\n---\n")
            (root / "workers/reviewer/skills/shared.yaml").write_text("source: acme/skills\n")
            (root / "workers/reviewer/skills/review-standards/SKILL.md").write_text("# Skill\n")
            (root / "workers/reviewer/notes.md").write_text("ignored\n")

            files, problems = validator.collect_tree(root)
            self.assertEqual(problems, [])
            self.assertEqual(
                {file["path"] for file in files},
                {
                    "factory.yaml",
                    "workers/foreman/worker.md",
                    "workers/reviewer/worker.md",
                    "workers/reviewer/skills/shared.yaml",
                },
            )

    def test_classify_workers_and_legacy_agents(self):
        self.assertEqual(validator.classify("workers/foreman/worker.md"), ("agent", "foreman"))
        self.assertEqual(validator.classify("workers/reviewer/agent.md"), ("agent", "reviewer"))
        self.assertEqual(
            validator.classify("workers/reviewer/skills/shared.yaml"),
            ("skill_reference", "reviewer"),
        )
        self.assertEqual(
            validator.classify("workers/reviewer/skills/review/SKILL.md"),
            ("skill", ""),
        )
        self.assertEqual(validator.classify("workers/deep/nested/worker.md"), ("invalid", ""))
        self.assertEqual(validator.classify("agents/foreman/agent.md"), ("agent", "foreman"))

    def test_malformed_worker_path_is_submitted_for_server_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "factory.yaml").write_text(
                "schemaVersion: v1alpha1\nname: test\nrepositories: []\nworkerDefaults:\n  model: auto\n"
            )
            (root / "workers/foreman").mkdir(parents=True)
            (root / "workers/foreman/worker.md").write_text("---\nworkerRole: FOREMAN\n---\nRoute.\n")
            (root / "workers/deep/nested").mkdir(parents=True)
            (root / "workers/deep/nested/worker.md").write_text("---\nworkerRole: REVIEW\n---\nBad.\n")

            files, problems = validator.collect_tree(root)
            self.assertEqual(problems, [])
            paths = {file["path"] for file in files}
            self.assertIn("workers/deep/nested/worker.md", paths)

            with mock.patch.object(
                validator,
                "_request_json",
                return_value={
                    "schema_version": "v1alpha1",
                    "diagnostics": [
                        {
                            "path": "workers/deep/nested/worker.md",
                            "code": "FF_UNSUPPORTED_PATH",
                            "message": "unsupported path",
                        }
                    ],
                },
            ) as request, mock.patch.dict("os.environ", {}, clear=True):
                outcome = validator.validate(root, "https://validator.example")
            submitted = {f["path"] for f in request.call_args.kwargs["payload"]["files"]}
            self.assertIn("workers/deep/nested/worker.md", submitted)
            self.assertEqual(len(outcome.problems), 1)
            self.assertEqual(outcome.problems[0].path, "workers/deep/nested/worker.md")

    def test_resource_bytes_are_sent_verbatim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "factory.yaml").write_text("not locally parsed\n")
            with mock.patch.object(validator, "_request_json", return_value={
                "schema_version": "v1alpha1", "diagnostics": [],
            }) as request, mock.patch.dict("os.environ", {}, clear=True):
                validator.validate(root, "https://validator.example")
            self.assertEqual(request.call_args.kwargs["payload"], {
                "files": [{"path": "factory.yaml", "content": "not locally parsed\n"}],
            })


    def test_classify_imports_routers_and_namespaced_overrides(self):
        self.assertEqual(
            validator.classify("imports/platform.yaml"), ("import", "platform")
        )
        self.assertEqual(
            validator.classify("routers/by-task.yaml"), ("router", "by-task")
        )
        self.assertEqual(
            validator.classify("routers/@platform/by-task.yaml"),
            ("router", "@platform/by-task"),
        )
        self.assertEqual(
            validator.classify("workers/@platform/reviewer/worker.md"),
            ("agent", "@platform/reviewer"),
        )
        self.assertEqual(
            validator.classify("runners/@platform/linux-build.yaml"),
            ("runner", "@platform/linux-build"),
        )
        self.assertEqual(
            validator.classify("automations/@platform/review-opened-pr/automation.md"),
            ("automation", "@platform/review-opened-pr"),
        )
        self.assertEqual(
            validator.classify("scorers/@security/tests-run/scorer.md"),
            ("scorer", "@security/tests-run"),
        )

if __name__ == "__main__":
    unittest.main()
