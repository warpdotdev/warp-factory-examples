#!/usr/bin/env python3
"""Regression tests for check_conventions.py.

A checker that passes but cannot fail is worthless, so every rule here gets a
fixture that violates it and must be reported. The clean fixture guards the
other direction: the rules must not fire on correct content.

Run with:
    python3 scripts/test_check_conventions.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_conventions.py"

FOREMAN = """---
description: Routes work.
agentType: FOREMAN
---
# Foreman

Route the work.
"""

RUNNER = """description: Standard runner.
instanceShape:
  vcpus: 4
  memoryGb: 8
platform:
  os: linux
  arch: x86_64
  linux:
    dockerImage: ubuntu:24.04
"""

FACTORY = """schemaVersion: v1alpha1
name: fixture
repositories:
  - owner: acme
    name: api-service
agentDefaults:
  model: auto
  runner: linux-standard
"""


def write_clean_example(root: Path) -> Path:
    example = root / "examples" / "fixture"
    (example / "agents" / "foreman").mkdir(parents=True)
    (example / "runners").mkdir(parents=True)
    (example / "factory.yaml").write_text(FACTORY)
    (example / "agents" / "foreman" / "agent.md").write_text(FOREMAN)
    (example / "runners" / "linux-standard.yaml").write_text(RUNNER)
    return example


def write_clean_workers_example(root: Path) -> Path:
    example = root / "examples" / "workers-fixture"
    (example / "workers" / "foreman").mkdir(parents=True)
    (example / "runners").mkdir(parents=True)
    (example / "factory.yaml").write_text(
        FACTORY.replace("agentDefaults:", "workerDefaults:")
    )
    (example / "workers" / "foreman" / "worker.md").write_text(
        FOREMAN.replace("agentType: FOREMAN", "workerRole: FOREMAN")
    )
    (example / "runners" / "linux-standard.yaml").write_text(RUNNER)
    return example


def run_checker(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root)],
        capture_output=True,
        text=True,
    )


class CheckConventionsTest(unittest.TestCase):
    def test_clean_tree_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Conventions OK", result.stdout)

    def test_unresolved_runner_reference_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_example(root)
            (example / "factory.yaml").write_text(
                FACTORY.replace("runner: linux-standard", "runner: does-not-exist")
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("does-not-exist", result.stdout)

    def test_scorer_naming_a_missing_agent_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_example(root)
            scorer = example / "scorers" / "quality"
            scorer.mkdir(parents=True)
            (scorer / "scorer.md").write_text(
                "---\nagents:\n  - ghost\nlabels:\n  - value: ok\n    score: 1\n"
                "passingScore: 1\nmodel: claude-4-5-haiku\n---\nRubric.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("ghost", result.stdout)

    def test_missing_and_duplicate_foreman_are_caught(self):
        for agent_type, expected in (("IMPLEMENT", "found 0"), ("FOREMAN", "found 2")):
            with self.subTest(agent_type=agent_type):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    example = write_clean_example(root)
                    second = example / "agents" / "other"
                    second.mkdir(parents=True)
                    if agent_type == "IMPLEMENT":
                        # Demote the only foreman.
                        (example / "agents" / "foreman" / "agent.md").write_text(
                            FOREMAN.replace("agentType: FOREMAN", "agentType: IMPLEMENT")
                        )
                        (second / "agent.md").write_text(
                            FOREMAN.replace("agentType: FOREMAN", "agentType: REVIEW")
                        )
                    else:
                        (second / "agent.md").write_text(FOREMAN)
                    result = run_checker(root)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn(expected, result.stdout)

    def test_dangling_example_link_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            (root / "README.md").write_text("See examples/99-does-not-exist for more.\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("99-does-not-exist", result.stdout)

    def test_retired_terminology_is_caught(self):
        cases = {
            "roster": "The default agents roster is fixed.\n",
            "agent set": "This mirrors the default agent set.\n",
            "Oz": "The Oz harness runs this agent.\n",
            "Warp Factory": "# Warp Factory examples\n",
            "bare Factory": "Each Factory declares a foreman mid-sentence.\n",
        }
        for label, text in cases.items():
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    write_clean_example(root)
                    (root / "README.md").write_text(text)
                    result = run_checker(root)
                    self.assertEqual(result.returncode, 1, f"{label}: {result.stdout}")

    def test_clean_workers_tree_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_workers_example(root)
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Conventions OK", result.stdout)

    def test_mixed_agents_and_workers_roots_are_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_workers_example(root)
            (example / "agents" / "other").mkdir(parents=True)
            (example / "agents" / "other" / "agent.md").write_text(
                FOREMAN.replace("agentType: FOREMAN", "agentType: REVIEW")
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("cannot combine agents/ and workers/", result.stdout)

    def test_numeric_prefix_example_directory_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root).rename(root / "examples" / "01-numbered")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("numeric prefix", result.stdout)

    def test_numeric_prefix_readme_h1_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_example(root)
            (example / "README.md").write_text("# 01: Numbered heading\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("README.md:1", result.stdout)
            self.assertIn("numeric prefix", result.stdout)

    def test_blueprint_example_missing_blueprint_block_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_workers_example(root).rename(
                root / "examples" / "blueprint-linear"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("blueprint:", result.stdout)

    def test_blueprint_example_using_legacy_agents_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_example(root).rename(
                root / "examples" / "blueprint-linear"
            )
            (example / "factory.yaml").write_text(
                FACTORY + "blueprint:\n  start: implement\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("workers/", result.stdout)

    def test_github_snapshot_exemption_is_limited_to_exact_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_example(root).rename(
                root / "examples" / "github-skill"
            )
            snapshot = example / "skills" / "github" / "SKILL.md"
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text("Each Factory uses this historical skill.\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            sibling = example / "skills" / "custom" / "SKILL.md"
            sibling.parent.mkdir()
            sibling.write_text(snapshot.read_text())
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(str(sibling.relative_to(root)), result.stdout)
            self.assertNotIn(str(snapshot.relative_to(root)), result.stdout)

    def test_github_snapshot_still_gets_structure_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_example(root).rename(
                root / "examples" / "github-skill"
            )
            snapshot = example / "skills" / "github" / "SKILL.md"
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text("runner: missing-runner\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("missing-runner", result.stdout)

    def test_allowed_oz_usages_do_not_fire(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            (root / "README.md").write_text(
                "Create the secret:\n\n```bash\noz secret create claude api-key KEY\n```\n\n"
                "The harness value is `type: oz` in YAML.\n"
                "Warp Factories is the product; your factory is an instance.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_terminology_fence_suppresses_within_its_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            (root / "README.md").write_text(
                "<!-- terminology-allow-begin -->\n"
                'Never say "roster"; the term is "the default agents".\n'
                "<!-- terminology-allow-end -->\n"
            )
            self.assertEqual(run_checker(root).returncode, 0)

            # ...and stops suppressing after the fence closes.
            (root / "README.md").write_text(
                "<!-- terminology-allow-begin -->\n"
                'Never say "roster".\n'
                "<!-- terminology-allow-end -->\n"
                "The agent roster is fixed.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("README.md:4", result.stdout)

    def test_verbatim_example_labels_are_limited_to_their_strings_and_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_workers_example(root).rename(
                root / "examples" / "poteto-factory"
            )
            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:").replace(
                    "name: fixture", "name: Poteto Factory"
                )
                + "blueprint:\n  worker: foreman\n"
            )
            skill = example / "skills" / "governance" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(
                "Send the dashboard to Factory Sync, not to Meta-Factory v2.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            skill.write_text(
                "Send the dashboard to Factory Sync.\n"
                "Each Factory must still be caught here.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(f"{skill.relative_to(root)}:2", result.stdout)
            self.assertNotIn(f"{skill.relative_to(root)}:1", result.stdout)

            skill.write_text("Send the dashboard to Factory Sync.\n")
            other = write_clean_example(root) / "notes.md"
            other.write_text("Send the dashboard to Factory Sync.\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(f"{other.relative_to(root)}:1", result.stdout)

    def test_warp_default_blueprint_vendored_exemption_keeps_readme_and_factory_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_workers_example(root).rename(
                root / "examples" / "warp-default-blueprint"
            )
            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:")
                + "blueprint:\n  extends: warp/core@^1\n"
            )
            skill = example / "skills" / "github" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("Each Factory uses this seeded skill.\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:")
                + "blueprint:\n  extends: warp/core@^1\n  # Each Factory must be caught.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("examples/warp-default-blueprint/factory.yaml:", result.stdout)

            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:")
                + "blueprint:\n  extends: warp/core@^1\n"
            )
            (example / "README.md").write_text("Each Factory must still be caught here.\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("examples/warp-default-blueprint/README.md:1", result.stdout)

    def test_root_blueprint_extends_allows_zero_local_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = root / "examples" / "core-blueprint-minimal"
            (example / "runners").mkdir(parents=True)
            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:")
                + "blueprint:\n  extends: warp/core@^1\n"
            )
            (example / "runners" / "linux-standard.yaml").write_text(RUNNER)
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_hosted_foreman_extends_satisfies_single_foreman_check(self):
        hosted_foreman = "---\nextends: warp/core/foreman@^1\n---\n"
        for blueprint_block in (
            "blueprint:\n  worker: foreman\n  start:\n    to: end\n",
            "blueprint:\n  extends: warp/core@^1\n",
        ):
            with self.subTest(blueprint_block=blueprint_block):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    example = write_clean_workers_example(root).rename(
                        root / "examples" / "custom-blueprint-shared-workers"
                    )
                    (example / "factory.yaml").write_text(
                        FACTORY.replace("agentDefaults:", "workerDefaults:")
                        + blueprint_block
                    )
                    (example / "workers" / "foreman" / "worker.md").write_text(
                        hosted_foreman
                    )
                    result = run_checker(root)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_duplicate_hosted_foreman_overlays_are_caught(self):
        hosted_foreman = "---\nextends: warp/core/foreman@^1\n---\n"
        for blueprint_block in (
            "blueprint:\n  worker: foreman\n  start:\n    to: end\n",
            "blueprint:\n  extends: warp/core@^1\n",
        ):
            with self.subTest(blueprint_block=blueprint_block):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    example = write_clean_workers_example(root).rename(
                        root / "examples" / "core-blueprint-params"
                    )
                    (example / "factory.yaml").write_text(
                        FACTORY.replace("agentDefaults:", "workerDefaults:")
                        + blueprint_block
                    )
                    (example / "workers" / "foreman" / "worker.md").write_text(
                        hosted_foreman
                    )
                    second = example / "workers" / "second-foreman"
                    second.mkdir(parents=True)
                    (second / "worker.md").write_text(hosted_foreman)
                    result = run_checker(root)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn("found 2", result.stdout)

    def test_open_factory_spec_proper_name_is_allowed_without_hiding_bare_factory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            (root / "README.md").write_text(
                "Warp's format implements the Open Factory Spec.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            (root / "README.md").write_text(
                "Warp's format implements the Open Factory Spec for your Factory.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("README.md:1", result.stdout)


    def test_factory_components_proper_name_allowed_without_hiding_bare_factory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            (root / "README.md").write_text(
                "Factory Components give you reusable workflows via Factory MCP.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            (root / "README.md").write_text(
                "Factory Components configure your Factory.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("README.md:1", result.stdout)

    def test_imported_runner_reference_checks_declared_import_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_workers_example(root)
            (example / "imports").mkdir()
            (example / "imports" / "platform.yaml").write_text(
                "source: github.com:acme/factory-components@main\nrunners:\n  include: [linux-build]\n"
            )
            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:")
                + "  runner: platform/linux-build\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            (example / "factory.yaml").write_text(
                FACTORY.replace("agentDefaults:", "workerDefaults:")
                + "  runner: missing/linux-build\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("undeclared import alias 'missing'", result.stdout)

    def test_shared_source_directory_recognized_and_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            source = root / "examples" / "shared-components-source"
            source.mkdir(parents=True)
            (source / "warp-factory-component-exports.yaml").write_text(
                "schemaVersion: v1alpha1\ndisplayName: Acme Components\n"
            )
            (source / "README.md").write_text("# Shared components source\n")
            (root / "README.md").write_text(
                "See examples/shared-components-source for shared components.\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            (source / "factory.yaml").write_text("schemaVersion: v1alpha1\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("must not contain both", result.stdout)

    def test_shared_source_manifest_catches_invalid_export_and_forbidden_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_clean_example(root)
            source = root / "examples" / "shared-components-source"
            (source / "settings").mkdir(parents=True)
            (source / "README.md").write_text("# Shared components source\n")
            (source / "settings" / "org-defaults.yaml").write_text(
                "workerDefaults:\n  model: auto\n"
            )
            (source / "warp-factory-component-exports.yaml").write_text(
                "schemaVersion: v1alpha1\n"
                "bundles:\n"
                "  base:\n"
                "    settings:\n"
                "      - missing-settings\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("exports missing settings member 'missing-settings'", result.stdout)

            (source / "warp-factory-component-exports.yaml").write_text(
                "schemaVersion: v1alpha1\n"
                "bundles:\n"
                "  base:\n"
                "    settings:\n"
                "      - org-defaults\n"
            )
            (source / "settings" / "org-defaults.yaml").write_text(
                "name: forbidden-factory-name\nworkerDefaults:\n  model: auto\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("shared settings block cannot set 'name'", result.stdout)

    def test_shared_source_and_import_reject_invalid_yaml_shapes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            example = write_clean_workers_example(root)
            source = root / "examples" / "shared-components-source"
            (source / "settings").mkdir(parents=True)
            (source / "README.md").write_text("# Shared components source\n")
            (source / "settings" / "org-defaults.yaml").write_text(
                "workerDefaults:\n  model: auto\n"
            )

            # 1. bundles: invalid (non-mapping bundles)
            (source / "warp-factory-component-exports.yaml").write_text(
                "schemaVersion: v1alpha1\nbundles: invalid\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("'bundles' must be a mapping", result.stdout)

            # 2. scalar bundle member field instead of list
            (source / "warp-factory-component-exports.yaml").write_text(
                "schemaVersion: v1alpha1\nbundles:\n  base:\n    settings: org-defaults\n"
            )
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("must be a non-empty list of strings", result.stdout)

            # Fix shared source so only import shape failure is tested next
            (source / "warp-factory-component-exports.yaml").write_text(
                "schemaVersion: v1alpha1\nbundles:\n  base:\n    settings: [org-defaults]\n"
            )

            # 3. source: with null value in imports/<alias>.yaml
            (example / "imports").mkdir()
            (example / "imports" / "platform.yaml").write_text("source:\n")
            result = run_checker(root)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("'source' must be a non-empty string or mapping", result.stdout)

if __name__ == "__main__":
    unittest.main()
