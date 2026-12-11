"""Mechanical workspace, evidence, and bounded routing support for Poteto roles."""

import argparse
import hashlib
import json
import shutil
import stat
import subprocess
import zipfile
from pathlib import Path, PurePosixPath

IGNORED = {".git", ".venv", "__pycache__", ".ruff_cache", ".playwright-cli"}
GROUPS = {
    "intake": ("customer_bug", "backlog_icebox", "vp_reads_post", "factory_yaml"),
    "enterprise": (
        "spec_linter",
        "orchestrator",
        "meta_architect",
        "whitespace_quota",
        "rfc_writer",
        "prompt_refiner",
        "spec_reviewer",
        "governance_gate",
        "sub_factory",
        "meta_factory",
        "eval_harness",
        "factory_dashboard",
    ),
    "governance": ("factory_sync", "qr_migration", "poteto", "actual_product"),
}
SCOPES = {stage: scope for scope, stages in GROUPS.items() for stage in stages}
ROUTES = {
    "customer_bug": ("backlog_icebox",),
    "backlog_icebox": ("end",),
    "vp_reads_post": ("factory_yaml",),
    "factory_yaml": ("spec_linter",),
    "spec_linter": ("orchestrator", "eval_harness"),
    "orchestrator": (
        "meta_architect",
        "whitespace_quota",
        "rfc_writer",
        "prompt_refiner",
    ),
    "whitespace_quota": ("factory_dashboard",),
    "rfc_writer": ("meta_architect",),
    "prompt_refiner": ("meta_architect",),
    "meta_architect": ("orchestrator", "spec_reviewer"),
    "spec_reviewer": ("meta_architect", "governance_gate"),
    "governance_gate": ("sub_factory", "eval_harness"),
    "sub_factory": ("meta_factory",),
    "meta_factory": ("orchestrator",),
    "eval_harness": ("factory_dashboard",),
    "factory_dashboard": ("orchestrator", "meta_architect", "factory_sync"),
    "factory_sync": ("actual_product", "qr_migration", "poteto"),
    "qr_migration": ("spec_linter",),
    "actual_product": ("backlog_icebox",),
    "poteto": ("end",),
}
SUPPORT = ("whitespace_quota", "rfc_writer", "prompt_refiner")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def artifact(root, relative):
    relative = PurePosixPath(relative)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError("Use a relative artifact path without traversal")
    path = Path(root) / relative
    if not path.resolve().is_relative_to(Path(root).resolve()):
        raise ValueError("Artifact escapes the workspace")
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlink artifacts are not supported")
    return path


def files(root):
    root = Path(root)
    result = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in IGNORED for part in relative.parts):
            continue
        artifact(root, relative.as_posix())
        if path.is_file():
            result[relative.as_posix()] = sha(path.read_bytes())
    return result


def fingerprint(path):
    if path.is_dir():
        return sha(json.dumps(files(path), sort_keys=True).encode())
    return sha(path.read_bytes())


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    if path.is_symlink() or temporary.is_symlink():
        raise ValueError("Refusing a symlink JSON destination")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def workspace(path):
    path = Path(path)
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Use a workspace without symlink ancestors")
    path = path.resolve()
    if any((p / ".git").exists() for p in (path, *path.parents)):
        raise ValueError("Use a workspace outside every Git repository")
    return path


def load(root):
    state = json.loads(artifact(root, "manifest.json").read_text("utf-8"))
    if fingerprint(artifact(root, "baseline")) != state["baseline_hash"]:
        raise ValueError("The immutable baseline changed")
    return state


def init(directory, source, task_id, mode, request):
    root = workspace(directory)
    if not task_id or mode not in ("normal", "bug", "product"):
        raise ValueError("Supply the task ID and a supported mode")
    if (root / "manifest.json").exists():
        state = load(root)
        if (state["task_id"], state["mode"], state["request"]) != (
            task_id,
            mode,
            request,
        ):
            raise ValueError("This workspace belongs to another task or request")
        return state
    if root.exists() and any(root.iterdir()):
        raise ValueError("A new workspace must be empty")
    source = Path(source).resolve()
    if not (source / "factory.yaml").is_file():
        raise ValueError("Source must be the actual factory definition root")
    if root.is_relative_to(source) or source.is_relative_to(root):
        raise ValueError("Source and workspace must be separate")
    git = ["git", "-C", str(source)]
    dirty = subprocess.check_output(
        git + ["status", "--porcelain", "--untracked-files=no", "--", "."]
    )
    if dirty:
        raise ValueError("Commit or explicitly reconcile tracked source changes first")
    names = (
        subprocess.check_output(git + ["ls-files", "-z", "--", "."])
        .decode()
        .split("\0")
    )
    baseline = root / "baseline"
    for name in filter(None, names):
        path = artifact(source, name)
        target = artifact(baseline, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    shutil.copytree(baseline, root / "proposal")
    state = {
        "task_id": task_id,
        "mode": mode,
        "request": request,
        "source_commit": subprocess.check_output(git + ["rev-parse", "HEAD"])
        .decode()
        .strip(),
        "baseline_hash": fingerprint(baseline),
        "next_stage": "customer_bug" if mode == "bug" else "vp_reads_post",
        "counts": {"recursion": 0, "revision": 0, "drift": 0, "qr": 0},
        "results": {},
        "history": [],
    }
    write_json(root / "manifest.json", state)
    return state


def current(root, state, stage):
    result = state["results"].get(stage)
    if not result or result["report"]["status"] == "blocked":
        return False
    if stage in ("spec_reviewer", "governance_gate", "eval_harness"):
        if result["proposal_hash"] != fingerprint(root / "proposal"):
            return False
    return all(
        artifact(root, name).exists() and fingerprint(artifact(root, name)) == digest
        for name, digest in result["hashes"].items()
    )


def require_current(root, state, *stages):
    for stage in stages:
        if not current(root, state, stage):
            raise ValueError(f"Missing or stale evidence: {stage}")


def require_validation(root, report, tree):
    validation = json.loads(artifact(root, report["validation"]).read_text("utf-8"))
    if validation.get("valid") is not True or validation.get("diagnostics") != []:
        raise ValueError("The candidate did not pass server validation")
    if validation.get("source_sha256") != fingerprint(artifact(root, tree)):
        raise ValueError("Parser evidence belongs to a different candidate")


def guard(root, state, stage, report):
    target = report["next_stage"]
    if target not in ROUTES[stage]:
        raise ValueError(f"Illegal route: {stage} -> {target}")
    if stage == "orchestrator" and target == "meta_architect":
        require_current(root, state, *SUPPORT)
    if stage == "orchestrator" and target in SUPPORT and current(root, state, target):
        raise ValueError("Do not repeat a supporting job with current evidence")
    if stage == "meta_architect" and target == "spec_reviewer":
        require_current(root, state, *SUPPORT)
    if stage == "meta_architect" and target == "orchestrator":
        if all(current(root, state, s) for s in SUPPORT):
            raise ValueError("No supporting evidence is missing")
    if stage == "spec_reviewer":
        if target == "governance_gate":
            if report.get("verdict") != "accepted" or report.get("findings") != []:
                raise ValueError(
                    "Acceptance requires an authored review without findings"
                )
            require_validation(root, report, "proposal")
        elif report.get("verdict") != "revision_needed" or not report.get("findings"):
            raise ValueError("A correction route requires actual review findings")
    if stage == "governance_gate":
        require_current(root, state, "spec_reviewer")
        if state["results"]["spec_reviewer"]["report"].get("verdict") != "accepted":
            raise ValueError("Governance needs an accepted advisory review")
        if target == "sub_factory" and not report.get("capability_gap"):
            raise ValueError("Child generation requires an identified capability gap")
    if stage == "eval_harness":
        require_current(root, state, "spec_reviewer", "governance_gate")
    if stage == "sub_factory":
        require_validation(root, report, "sub-factory")
    if stage == "factory_dashboard" and target == "factory_sync":
        require_current(root, state, "spec_reviewer", "governance_gate", "eval_harness")
    if stage == "factory_dashboard" and target == "meta_architect":
        if not all(s in state["results"] for s in ("spec_reviewer", "eval_harness")):
            raise ValueError("Missing initial results are not drift")
        if all(current(root, state, s) for s in ("spec_reviewer", "eval_harness")):
            raise ValueError("Do not invent drift for a current candidate")
    if stage == "spec_linter" and target == "eval_harness":
        if not state["counts"]["qr"]:
            raise ValueError("The direct evaluation route is only for the QR return")
        require_current(root, state, "spec_reviewer", "governance_gate", "qr_migration")
    if stage == "factory_sync":
        require_current(root, state, "spec_reviewer", "eval_harness")
        if (target == "actual_product") != (state["mode"] == "product"):
            raise ValueError("Actual Product requires explicit product mode")
        if target == "poteto":
            require_current(root, state, "qr_migration")
        if target == "qr_migration" and state["counts"]["qr"]:
            raise ValueError("The QR return already completed")
    if stage == "poteto":
        require_current(root, state, "spec_reviewer", "eval_harness", "qr_migration")
        if artifact(root, "poteto.txt").read_bytes() != b"poteto\n":
            raise ValueError("Expected exactly one poteto.txt containing poteto")
        if len(list(root.rglob("poteto.txt"))) != 1:
            raise ValueError("Duplicate terminal output")
    if stage == "qr_migration":
        require_current(root, state, "spec_reviewer", "eval_harness")
        proof = json.loads(artifact(root, report["roundtrip"]).read_text("utf-8"))
        if proof.get("byte_equal") is not True or proof.get("sha256") != fingerprint(
            root / "proposal/factory.yaml"
        ):
            raise ValueError("QR evidence does not match the current proposed YAML")
    loop = {
        ("sub_factory", "meta_factory"): "recursion",
        ("spec_reviewer", "meta_architect"): "revision",
        ("factory_dashboard", "meta_architect"): "drift",
        ("qr_migration", "spec_linter"): "qr",
    }.get((stage, target))
    if loop:
        if state["counts"][loop]:
            raise ValueError(f"The {loop} loop budget is exhausted")
        state["counts"][loop] += 1


def record(directory, stage, report_path):
    root = workspace(directory)
    state = load(root)
    report = json.loads(artifact(root, report_path).read_text("utf-8"))
    report_hash = fingerprint(artifact(root, report_path))
    if state["history"] and state["history"][-1]["stage"] == stage:
        last = state["history"][-1]
        if last["report_hash"] == report_hash and current(root, state, stage):
            return state
    if state["next_stage"] != stage:
        raise ValueError(f"Expected {state['next_stage']}, not {stage}")
    if report.get("stage") != stage or report.get("status") not in (
        "pass",
        "noop",
        "blocked",
    ):
        raise ValueError("Report needs its assigned stage and pass/noop/blocked status")
    if not report.get("reason") or not isinstance(report.get("checks"), list):
        raise ValueError("Report needs an evidence-backed reason and check results")
    if not report.get("inputs") or not report.get("artifacts"):
        raise ValueError(
            "Report must identify inspected inputs and actual output artifacts"
        )
    hashes = {
        name: fingerprint(artifact(root, name))
        for name in report["inputs"] + report["artifacts"]
    }
    hashes[report_path] = report_hash
    for field in ("validation", "roundtrip"):
        if field in report:
            hashes[report[field]] = fingerprint(artifact(root, report[field]))
    if stage == "qr_migration":
        hashes["proposal/factory.yaml"] = fingerprint(root / "proposal/factory.yaml")
    if report["status"] != "blocked":
        if any(c.get("status") != "pass" for c in report["checks"]):
            raise ValueError("A failed or unavailable required check cannot pass")
        guard(root, state, stage, report)
    state["results"][stage] = {
        "report": report,
        "hashes": hashes,
        "proposal_hash": fingerprint(root / "proposal"),
    }
    if report["status"] != "blocked":
        state["history"].append({"stage": stage, "report_hash": report_hash})
        state["next_stage"] = report["next_stage"]
    write_json(root / "manifest.json", state)
    return state


def status(directory):
    root = workspace(directory)
    state = load(root)
    return {
        **state,
        "next_scope": SCOPES.get(state["next_stage"], "end"),
        "proposal_hash": fingerprint(root / "proposal"),
        "current_results": {s: current(root, state, s) for s in state["results"]},
    }


def pack(directory, destination):
    root = workspace(directory)
    load(root)
    destination = Path(destination).resolve()
    if destination.is_relative_to(root):
        raise ValueError("Store bundles outside the workspace")
    write_json(
        root / "bundle-index.json",
        {
            name: digest
            for name, digest in files(root).items()
            if name != "bundle-index.json"
        },
    )
    with zipfile.ZipFile(destination, "x", zipfile.ZIP_DEFLATED) as archive:
        for name in files(root):
            archive.write(root / name, name)
    return {"bundle": str(destination), "sha256": sha(destination.read_bytes())}


def restore(bundle, directory, expected_hash):
    bundle = Path(bundle)
    if sha(bundle.read_bytes()) != expected_hash:
        raise ValueError("Bundle SHA-256 mismatch")
    root = workspace(directory)
    if root.exists() and any(root.iterdir()):
        raise ValueError("Restore into an empty workspace")
    with zipfile.ZipFile(bundle) as archive:
        entries = archive.infolist()
        if len(entries) > 10000 or sum(e.file_size for e in entries) > 100_000_000:
            raise ValueError("Bundle exceeds recovery limits")
        names = set()
        for entry in entries:
            artifact(root, entry.filename)
            relative = PurePosixPath(entry.filename)
            if any(part in IGNORED for part in relative.parts):
                raise ValueError("Unexpected repository or cache metadata in bundle")
            if relative.as_posix() in names or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError("Duplicate or symlink bundle entry")
            names.add(relative.as_posix())
        archive.extractall(root)
    expected = json.loads((root / "bundle-index.json").read_text("utf-8"))
    actual = {
        name: digest
        for name, digest in files(root).items()
        if name != "bundle-index.json"
    }
    if actual != expected:
        raise ValueError("Recovered artifact hashes do not match")
    return status(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "status", "record", "pack", "restore"):
        item = commands.add_parser(command)
        item.add_argument("--directory", required=True)
        if command == "init":
            item.add_argument("--source", required=True)
            item.add_argument("--task-id", required=True)
            item.add_argument(
                "--mode", choices=("normal", "bug", "product"), default="normal"
            )
            item.add_argument("--request-file", required=True)
        elif command == "record":
            item.add_argument("--stage", choices=tuple(ROUTES), required=True)
            item.add_argument("--report", required=True)
        elif command == "pack":
            item.add_argument("--output", required=True)
        elif command == "restore":
            item.add_argument("--bundle", required=True)
            item.add_argument("--sha256", required=True)
    args = parser.parse_args()
    try:
        if args.command == "init":
            result = init(
                args.directory,
                args.source,
                args.task_id,
                args.mode,
                Path(args.request_file).read_text("utf-8"),
            )
        elif args.command == "record":
            result = record(args.directory, args.stage, args.report)
        elif args.command == "pack":
            result = pack(args.directory, args.output)
        elif args.command == "restore":
            result = restore(args.bundle, args.directory, args.sha256)
        else:
            result = status(args.directory)
        print(json.dumps(result, indent=2))
    except (
        OSError,
        ValueError,
        KeyError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as error:
        parser.exit(1, f"Proposal stopped: {error}\n")


if __name__ == "__main__":
    main()
