import importlib.util
import random
import shutil
import subprocess
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

import qrcode
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def script(name):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / f"skills/demo-artifacts/scripts/{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


demo, qr, yaml_checks = (script(name) for name in ("demo", "qr", "yaml_checks"))


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="poteto-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = self.base / "source"
        self.source.mkdir()
        (self.source / "factory.yaml").write_text(
            "schemaVersion: v1alpha1\nname: Fixture\nworkerDefaults:\n    model: auto-genius\n"
        )
        worker = self.source / "workers/Foreman/worker.md"
        worker.parent.mkdir(parents=True)
        worker.write_text("---\nworkerRole: FOREMAN\n---\nReport the actual output.\n")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "Fixture source")
        self.root = self.base / "artifacts"

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.source), *args], stderr=subprocess.PIPE
        )

    def initialize(self, mode="normal"):
        return demo.init(
            self.root, self.source, "test-task", mode, "Improve the real contract"
        )

    def position(self, stage):
        state = demo.load(self.root)
        state["next_stage"] = stage
        demo.write_json(self.root / "manifest.json", state)
        return state

    def report(self, stage, target, **extra):
        index = len(demo.load(self.root)["history"])
        output = f"outputs/{stage}-{index}.txt"
        path = self.root / output
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"Mechanical test evidence for {stage}\n")
        result = {
            "stage": stage,
            "status": "pass",
            "reason": "Fixture route under test",
            "inputs": ["baseline/factory.yaml"],
            "artifacts": [output],
            "checks": [{"name": "fixture", "status": "pass", "evidence": output}],
            "next_stage": target,
            **extra,
        }
        relative = f"reports/{stage}-{index}.json"
        demo.write_json(self.root / relative, result)
        return relative

    def advance(self, stage, target, **extra):
        path = self.report(stage, target, **extra)
        return demo.record(self.root, stage, path)

    def validation(self):
        relative = "validation.json"
        demo.write_json(
            self.root / relative,
            {
                "valid": True,
                "diagnostics": [],
                "source_sha256": demo.fingerprint(self.root / "proposal"),
            },
        )
        return relative

    def reviewed(self):
        self.position("spec_reviewer")
        return self.advance(
            "spec_reviewer",
            "governance_gate",
            verdict="accepted",
            findings=[],
            validation=self.validation(),
        )

    def evaluated(self):
        self.reviewed()
        self.advance("governance_gate", "eval_harness")
        return self.advance("eval_harness", "factory_dashboard")

    def test_snapshot_is_exact_excludes_untracked_and_isolates_proposal(self):
        (self.source / "private-untracked.txt").write_text("not part of the definition")
        self.initialize()
        self.assertEqual(
            demo.files(self.root / "baseline"),
            {
                name: digest
                for name, digest in demo.files(self.source).items()
                if name != "private-untracked.txt"
            },
        )
        self.assertEqual(
            demo.files(self.root / "baseline"), demo.files(self.root / "proposal")
        )
        (self.root / "proposal/factory.yaml").write_text("name: Proposed\n")
        self.assertIn("name: Fixture", (self.source / "factory.yaml").read_text())
        self.assertEqual(demo.status(self.root)["next_stage"], "vp_reads_post")
        (self.root / "baseline/factory.yaml").write_text("name: Tampered\n")
        with self.assertRaisesRegex(ValueError, "baseline changed"):
            demo.status(self.root)

    def test_dirty_source_and_cross_task_reuse_are_rejected(self):
        (self.source / "factory.yaml").write_text("name: Uncommitted\n")
        with self.assertRaisesRegex(ValueError, "tracked source changes"):
            self.initialize()
        self.git("restore", "factory.yaml")
        self.initialize()
        with self.assertRaisesRegex(ValueError, "another task"):
            demo.init(self.root, self.source, "other-task", "normal", "Different")
        with self.assertRaisesRegex(ValueError, "outside every Git"):
            demo.workspace(self.source / "output")

    def test_blocked_failed_and_out_of_order_reports_do_not_advance(self):
        self.initialize()
        with self.assertRaisesRegex(ValueError, "Expected vp_reads_post"):
            demo.record(self.root, "poteto", self.report("poteto", "end"))
        blocked = self.report("vp_reads_post", "factory_yaml", status="blocked")
        demo.record(self.root, "vp_reads_post", blocked)
        self.assertEqual(demo.status(self.root)["next_stage"], "vp_reads_post")
        failed = self.report(
            "vp_reads_post", "factory_yaml", checks=[{"status": "fail"}]
        )
        with self.assertRaisesRegex(ValueError, "cannot pass"):
            demo.record(self.root, "vp_reads_post", failed)
        self.assertEqual(demo.status(self.root)["history"], [])

    def test_parser_evidence_must_match_and_review_expires_on_change(self):
        self.initialize()
        self.position("spec_reviewer")
        validation = self.validation()
        (self.root / "proposal/factory.yaml").write_text("name: Different\n")
        path = self.report(
            "spec_reviewer",
            "governance_gate",
            verdict="accepted",
            findings=[],
            validation=validation,
        )
        with self.assertRaisesRegex(ValueError, "different candidate"):
            demo.record(self.root, "spec_reviewer", path)
        self.evaluated()
        (self.root / "proposal/factory.yaml").write_text("name: Changed again\n")
        self.assertFalse(demo.status(self.root)["current_results"]["spec_reviewer"])
        with self.assertRaisesRegex(ValueError, "stale evidence"):
            self.advance("factory_dashboard", "factory_sync")

    def test_normal_and_product_routes_use_evidence_without_forced_loops(self):
        for mode in ("normal", "product"):
            with self.subTest(mode=mode):
                self.root = self.base / mode
                self.initialize(mode)
                for stage, target in (
                    ("vp_reads_post", "factory_yaml"),
                    ("factory_yaml", "spec_linter"),
                    ("spec_linter", "orchestrator"),
                    ("orchestrator", "rfc_writer"),
                    ("rfc_writer", "meta_architect"),
                    ("meta_architect", "orchestrator"),
                    ("orchestrator", "prompt_refiner"),
                    ("prompt_refiner", "meta_architect"),
                    ("meta_architect", "orchestrator"),
                    ("orchestrator", "whitespace_quota"),
                    ("whitespace_quota", "factory_dashboard"),
                    ("factory_dashboard", "orchestrator"),
                    ("orchestrator", "meta_architect"),
                    ("meta_architect", "spec_reviewer"),
                ):
                    self.advance(stage, target)
                self.evaluated()
                self.advance("factory_dashboard", "factory_sync")
                if mode == "product":
                    self.advance("factory_sync", "actual_product")
                    self.advance("actual_product", "backlog_icebox")
                    self.advance("backlog_icebox", "end")
                    self.assertFalse((self.root / "poteto.txt").exists())
                else:
                    self.advance("factory_sync", "qr_migration")
                    proof = qr.encode(
                        (self.root / "proposal/factory.yaml").read_bytes(),
                        self.root / "factory.qr.png",
                    )
                    demo.write_json(self.root / "qr.json", proof)
                    self.advance("qr_migration", "spec_linter", roundtrip="qr.json")
                    self.advance("spec_linter", "eval_harness")
                    self.advance("eval_harness", "factory_dashboard")
                    self.advance("factory_dashboard", "factory_sync")
                    self.advance("factory_sync", "poteto")
                    (self.root / "poteto.txt").write_bytes(b"poteto\n")
                    path = self.report("poteto", "end")
                    demo.record(self.root, "poteto", path)
                    before = (self.root / "manifest.json").read_bytes()
                    demo.record(self.root, "poteto", path)
                    self.assertEqual((self.root / "manifest.json").read_bytes(), before)
                    self.assertEqual(
                        list(self.root.rglob("poteto.txt")), [self.root / "poteto.txt"]
                    )
                state = demo.status(self.root)
                self.assertEqual(state["next_stage"], "end")
                self.assertEqual(
                    state["counts"],
                    {
                        "recursion": 0,
                        "revision": 0,
                        "drift": 0,
                        "qr": int(mode == "normal"),
                    },
                )

    def test_bug_route_and_bundle_recovery_preserve_identity_and_progress(self):
        self.initialize("bug")
        self.advance("customer_bug", "backlog_icebox")
        self.advance("backlog_icebox", "end")
        packed = demo.pack(self.root, self.base / "recovery.zip")
        restored = demo.restore(
            packed["bundle"], self.base / "restored", packed["sha256"]
        )
        self.assertEqual(restored, demo.status(self.root))
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            demo.restore(packed["bundle"], self.base / "wrong", "0" * 64)
        bad = self.base / "bad.zip"
        with zipfile.ZipFile(bad, "w") as archive:
            archive.writestr("../escaped.txt", "bad")
        with self.assertRaisesRegex(ValueError, "traversal"):
            demo.restore(bad, self.base / "unsafe", demo.sha(bad.read_bytes()))
        self.assertFalse((self.base / "escaped.txt").exists())

    def test_feedback_budgets_reject_repetition_and_false_drift(self):
        self.initialize()
        state = self.evaluated()
        shutil.copytree(self.root / "proposal", self.root / "sub-factory")
        with self.assertRaisesRegex(ValueError, "invent drift"):
            demo.guard(
                self.root, state, "factory_dashboard", {"next_stage": "meta_architect"}
            )
        for stage, target, extra in (
            ("sub_factory", "meta_factory", {"validation": "validation.json"}),
            (
                "spec_reviewer",
                "meta_architect",
                {
                    "verdict": "revision_needed",
                    "findings": [{"problem": "actual defect"}],
                },
            ),
        ):
            report = {"next_stage": target, **extra}
            demo.guard(self.root, state, stage, report)
            with self.assertRaisesRegex(ValueError, "budget is exhausted"):
                demo.guard(self.root, state, stage, report)
        demo.write_json(
            self.root / "qr.json",
            {
                "byte_equal": True,
                "sha256": demo.fingerprint(self.root / "proposal/factory.yaml"),
            },
        )
        qr_report = {"next_stage": "spec_linter", "roundtrip": "qr.json"}
        demo.guard(self.root, state, "qr_migration", qr_report)
        with self.assertRaisesRegex(ValueError, "qr loop budget"):
            demo.guard(self.root, state, "qr_migration", qr_report)
        (self.root / "proposal/factory.yaml").write_text("name: Drift\n")
        drift = {"next_stage": "meta_architect"}
        demo.guard(self.root, state, "factory_dashboard", drift)
        with self.assertRaisesRegex(ValueError, "drift loop budget"):
            demo.guard(self.root, state, "factory_dashboard", drift)

    def test_symlinks_cannot_escape_artifact_paths(self):
        self.initialize()
        (self.root / "escape").symlink_to(self.source, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "escapes"):
            demo.artifact(self.root, "escape/factory.yaml")


class FormattingAndQRTests(unittest.TestCase):
    def test_scalar_contents_are_preserved_but_following_structure_is_checked(self):
        text = "root:\n    prompt: |\n      odd text  \n       another line\n    next: yes  \n"
        report = yaml_checks.formatting(text)
        self.assertTrue(report["checks"]["indentation"])
        self.assertEqual(report["trailing_lines"], [5])
        self.assertTrue(
            yaml_checks.whitespace_patch(text, text.replace("next: yes  ", "next: yes"))
        )
        with self.assertRaisesRegex(ValueError, "Parsed YAML"):
            yaml_checks.whitespace_patch(text, text.replace("odd text  ", "odd text"))

    def test_qr_roundtrip_single_multiple_and_damaged_tiles(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, source in (
                ("single", b"name: Actual\n"),
                ("multiple", random.Random(7).randbytes(4000)),
            ):
                proof = qr.encode(source, root / f"{name}.png")
                with Image.open(root / f"{name}.png") as image:
                    self.assertEqual(qr.decode(image), source)
                    if name == "multiple":
                        self.assertGreater(proof["tiles"], 1)
                        size = image.width // 3
                        with self.assertRaisesRegex(ValueError, "Incomplete"):
                            qr.decode(image.crop((0, 0, size, size)))
            qr.encode(b"name: Different\n", root / "other.png")
            with (
                Image.open(root / "single.png") as first,
                Image.open(root / "other.png") as other,
            ):
                mixed = Image.new(
                    "RGB",
                    (first.width + other.width, max(first.height, other.height)),
                    "white",
                )
                mixed.paste(first, (0, 0))
                mixed.paste(other, (first.width, 0))
                with self.assertRaisesRegex(ValueError, "Mixed-source"):
                    qr.decode(mixed)
            corrupt = qrcode.make(b"POTETO1:" + b"0" * 64 + b":1:0:invalid-zlib")
            with self.assertRaises((ValueError, zlib.error)):
                qr.decode(corrupt.get_image().convert("RGB"))

    def test_blueprint_routes_match_helper_and_legacy_automations_remain_disabled(self):
        scopes = yaml.safe_load((ROOT / "factory.yaml").read_text())["blueprint"][
            "stages"
        ]
        self.assertEqual(len(scopes), 3)
        self.assertEqual(sum(len(scope["stages"]) for scope in scopes.values()), 20)
        for stage, destinations in demo.ROUTES.items():
            scope = scopes[demo.SCOPES[stage]]
            edges = scope["stages"][stage]["to"]
            local = {edges} if isinstance(edges, str) else {e["stage"] for e in edges}
            expected = {
                d if demo.SCOPES.get(d) == demo.SCOPES[stage] else "end"
                for d in destinations
            }
            self.assertEqual(local, expected, stage)
        for path in (ROOT / "automations").glob("*/automation.md"):
            metadata = yaml.safe_load(path.read_text().split("---", 2)[1])
            self.assertIs(metadata["enabled"], False)
            self.assertNotIn("stage", metadata)


if __name__ == "__main__":
    unittest.main()
