#!/usr/bin/env python3
"""Check this repository's own conventions, which the schema can't.

`validate_factory_files.py` asks warp-server whether a tree is a valid
Factory definition. That is the important check, and this script deliberately
does not duplicate any of it. This one checks the things that are true of
*this repository* rather than of the format:

Structure
  - every example directory uses a descriptive name without a numeric prefix,
    and its README.md uses an unnumbered H1 heading
  - every `runner:` reference resolves to a runner file in the same example
  - every Scorer's `workers:`/`agents:` entry names a worker/agent directory
    that exists
  - every example has exactly one FOREMAN (or its MAIN alias)
  - every blueprint example declares a top-level `blueprint:` block in
    `factory.yaml` and uses `workers/` rather than legacy `agents/`
  - every `examples/<name>` path named in Markdown actually exists, so a
    directory rename can't leave dangling links behind

Terminology (see CONTRIBUTING.md)
  - "roster" and "agent set" are not product terms; refer to the three workers
    in "the default blueprint" instead
  - "Oz" appears only as the `oz` CLI binary in commands and the literal
    `type: oz` schema value, never in prose
  - "Warp Factories" is the infrastructure platform, written in full; an individual "factory"
    is lowercase; a bare capitalized "Factory" is never a proper noun

Files listed in VENDORED are exempt from the terminology rules: they are
verbatim copies of upstream files, and this repository's rule is to update
them by re-copying rather than editing.

Prose that has to name a banned term in order to ban it (CONTRIBUTING's own
terminology section, for instance) can fence itself off:

    <!-- terminology-allow-begin -->
    ...prose naming "roster", "Oz", or a bare "Factory"...
    <!-- terminology-allow-end -->

The fence is an HTML comment, so it does not render. Keep the fenced region
as small as the exception requires.

An example that quotes proper names verbatim (its own factory name, or labels
reproduced from a published diagram) lists those exact strings in
VERBATIM_EXAMPLE_LABELS. Only the listed strings are exempt from the bare
"Factory" rule, and only inside that example; its other prose stays checked.

Exit codes:
    0  no problems found
    1  at least one problem found
"""
from __future__ import annotations

import argparse
import re
import sys
import yaml
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

# Verbatim copies of upstream files. Exempt from terminology rules; see
# CONTRIBUTING.md ("Before opening a PR").
VENDORED = {
    "scripts/validate_factory_files.py",
    "examples/github-skill/skills/github/SKILL.md",
}

# Directory/file prefixes copied verbatim from warp-server's default blueprint
# seeds. Exempt from terminology rules; README.md stays checked.
VENDORED_PREFIXES = (
    "examples/warp-default-blueprint/skills/",
    "examples/warp-default-blueprint/automations/",
    "examples/warp-default-blueprint/scorers/",
)

# This checker and its tests have to name the banned terms in order to ban
# them and to prove the rules fire, so they are exempt from the terminology
# rules. Nothing else should be added here: use the terminology-allow fence.
SELF_REFERENTIAL = {
    "scripts/check_conventions.py",
    "scripts/test_check_conventions.py",
}

# Verbatim product strings quoted as they ship. The docs' terminology rule
# says to quote these even when they break the capitalization rule.
VERBATIM_PRODUCT_STRINGS = ("<Factory name>",)

# Proper names that contain "Factory" and are allowed anywhere in the repo.
# Masked in `scan` (rather than skipping the whole line) so a bare "Factory"
# elsewhere on the same line is still caught.
ALLOWED_PROPER_NAMES = (
    "Open Factory Spec",
    "Factory Components",
    "Factory Blueprints",
    "Factory Workers",
    "Factory Skills",
    "Factory Automations",
    "Factory MCP",
)

# Proper names an example quotes verbatim, keyed by the example's path prefix.
# examples/poteto-factory reproduces a published diagram, so its factory name
# and that diagram's node labels keep their capitals. Only these exact strings
# are exempt, and only under that prefix.
VERBATIM_EXAMPLE_LABELS = {
    "examples/poteto-factory/": (
        "Poteto Factory",
        "Enterprise Software Factory",
        "Factory Dashboard",
        "Factory Sync",
        "Meta-Factory",
        "Sub-Factory",
    ),
}

BLUEPRINT_EXAMPLES = {
    "warp-default-blueprint",
    "core-blueprint-minimal",
    "core-blueprint-params",
    "embedded-core-blueprint",
    "custom-blueprint-shared-workers",
    "slack-to-pr",
    "linear-to-pr",
    "jira-to-pr",
    "github-assigned-issue",
    "self-hosted-worker",
    "blueprint-linear",
    "blueprint-revision-loop",
    "blueprint-human-gate",
    "sdlc-issue-to-pr",
    "multi-harness",
    "monorepo-product",
    "related-services",
    "product-change-implementation",
    "pqc-migration",
    "cve-remediation",
    "poteto-factory",
    "self-hosted-components-consumer",
    "hybrid-warp-and-self-hosted-components",
}

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---(?:\n|$)", re.DOTALL)
HOSTED_FOREMAN_EXTENDS_RE = re.compile(r"^warp/[^/\s]+/foreman@")


def uses_root_blueprint_extends(factory_yaml_text: str) -> bool:
    in_blueprint = False
    child_indent: int | None = None
    for line in factory_yaml_text.splitlines():
        stripped = line.lstrip(" ")
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(stripped)
        if indent == 0:
            in_blueprint = stripped.startswith("blueprint:")
            child_indent = None
            continue
        if not in_blueprint:
            continue
        if child_indent is None:
            child_indent = indent
        if indent == child_indent and re.match(r"^extends:\s*\S+", stripped):
            return True
    return False


def frontmatter_of(path: Path) -> dict[str, str]:
    match = FRONTMATTER_RE.match(path.read_text())
    if not match:
        return {}
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        # Only top-level scalars matter here; nested blocks are ignored.
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


def example_dirs(root: Path) -> list[Path]:
    examples = root / "examples"
    if not examples.is_dir():
        return []
    return sorted(d for d in examples.iterdir() if (d / "factory.yaml").is_file())


def shared_source_dirs(root: Path) -> list[Path]:
    examples = root / "examples"
    if not examples.is_dir():
        return []
    return sorted(
        d
        for d in examples.iterdir()
        if (d / "warp-factory-component-exports.yaml").is_file()
    )



SHARED_EXPORT_TOP_KEYS = {"schemaVersion", "displayName", "bundles"}
SHARED_OBJECT_KINDS = {
    "blueprints",
    "workers",
    "settings",
    "runners",
    "automations",
    "scorers",
    "routers",
    "skills",
}
SETTINGS_FORBIDDEN_KEYS = {
    "schemaVersion",
    "name",
    "alias",
    "repositories",
    "codeForges",
    "blueprint",
    "coordinatorAgent",
}


def _shared_object_exists(source: Path, kind: str, name: str) -> bool:
    if kind == "blueprints":
        return (source / "blueprints" / name / "blueprint.yaml").is_file()
    if kind == "workers":
        return (
            (source / "workers" / name / "worker.md").is_file()
            or (source / "agents" / name / "agent.md").is_file()
        )
    if kind == "settings":
        return (source / "settings" / f"{name}.yaml").is_file()
    if kind == "runners":
        return (source / "runners" / f"{name}.yaml").is_file()
    if kind == "automations":
        return (
            (source / "automations" / name / "automation.md").is_file()
            or (source / "automations" / f"{name}.md").is_file()
        )
    if kind == "scorers":
        return (source / "scorers" / name / "scorer.md").is_file()
    if kind == "routers":
        return (source / "routers" / f"{name}.yaml").is_file()
    if kind == "skills":
        return (source / "skills" / name / "SKILL.md").is_file()
    return False


SHARED_IMPORT_TOP_KEYS = {"source", "path", "bundles"} | SHARED_OBJECT_KINDS
SHARED_IMPORT_SOURCE_KEYS = {"owner", "repo", "codeForge", "ref"}
SHARED_SELECTOR_KEYS = {"include", "exclude"}


def _load_yaml_mapping(path: Path, root: Path, problems: list[str]) -> dict | None:
    rel = path.relative_to(root)
    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as err:
        problems.append(f"{rel}: invalid YAML: {err}")
        return None
    if not isinstance(data, dict):
        problems.append(f"{rel}: expected a YAML mapping, got {type(data).__name__}")
        return None
    return data


def _is_non_empty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def check_import_file(imp_file: Path, root: Path, problems: list[str]) -> None:
    rel = imp_file.relative_to(root)
    data = _load_yaml_mapping(imp_file, root, problems)
    if data is None:
        return

    for key in data:
        if key not in SHARED_IMPORT_TOP_KEYS:
            problems.append(
                f"{rel}: unknown top-level field {key!r} (allowed: {sorted(SHARED_IMPORT_TOP_KEYS)})"
            )

    if "source" not in data:
        problems.append(f"{rel}: import file must declare required field 'source'")
    else:
        source = data["source"]
        if isinstance(source, str):
            if not source.strip() or "/" not in source:
                problems.append(
                    f"{rel}: 'source' shorthand must be a non-empty '<owner>/<repo>' reference"
                )
        elif isinstance(source, dict):
            for key in source:
                if key not in SHARED_IMPORT_SOURCE_KEYS:
                    problems.append(
                        f"{rel}: source has unknown field {key!r} "
                        f"(allowed: {sorted(SHARED_IMPORT_SOURCE_KEYS)})"
                    )
            for req in ("owner", "repo"):
                if not _is_non_empty_str(source.get(req)):
                    problems.append(f"{rel}: source.{req} must be a non-empty string")
            for opt in ("codeForge", "ref"):
                if opt in source and not _is_non_empty_str(source[opt]):
                    problems.append(f"{rel}: source.{opt} must be a non-empty string")
        else:
            problems.append(
                f"{rel}: 'source' must be a non-empty string or mapping, got {type(source).__name__}"
            )

    if "path" in data and not _is_non_empty_str(data["path"]):
        problems.append(f"{rel}: 'path' must be a non-empty string")

    if "bundles" in data:
        bundles = data["bundles"]
        if not isinstance(bundles, list) or not bundles or not all(_is_non_empty_str(b) for b in bundles):
            problems.append(f"{rel}: 'bundles' must be a non-empty list of strings")

    for kind in SHARED_OBJECT_KINDS:
        if kind not in data:
            continue
        selector = data[kind]
        if not isinstance(selector, dict):
            problems.append(f"{rel}: {kind!r} selector must be a mapping")
            continue
        for key in selector:
            if key not in SHARED_SELECTOR_KEYS:
                problems.append(
                    f"{rel}: {kind}.{key} is unknown (allowed: {sorted(SHARED_SELECTOR_KEYS)})"
                )
        inc = selector.get("include")
        if not isinstance(inc, list) or not inc or not all(_is_non_empty_str(x) for x in inc):
            problems.append(f"{rel}: {kind}.include must be a non-empty list of strings")
        if "exclude" in selector:
            exc = selector["exclude"]
            if not isinstance(exc, list) or not all(_is_non_empty_str(x) for x in exc):
                problems.append(f"{rel}: {kind}.exclude must be a list of strings")


def check_shared_source_manifest(source: Path, root: Path, problems: list[str]) -> None:
    manifest = source / "warp-factory-component-exports.yaml"
    rel_manifest = manifest.relative_to(root)
    data = _load_yaml_mapping(manifest, root, problems)
    if data is None:
        return

    for key in data:
        if key not in SHARED_EXPORT_TOP_KEYS:
            problems.append(
                f"{rel_manifest}: unknown top-level field {key!r} "
                f"(allowed: {sorted(SHARED_EXPORT_TOP_KEYS)})"
            )

    schema_version = data.get("schemaVersion")
    if schema_version != "v1alpha1":
        problems.append(
            f"{rel_manifest}: schemaVersion must be 'v1alpha1' (found {schema_version!r})"
        )

    if "displayName" in data and not _is_non_empty_str(data["displayName"]):
        problems.append(f"{rel_manifest}: displayName must be a non-empty string")

    if "bundles" in data:
        bundles = data["bundles"]
        if not isinstance(bundles, dict):
            problems.append(
                f"{rel_manifest}: 'bundles' must be a mapping, got {type(bundles).__name__}"
            )
        else:
            for bundle_name, bundle_spec in bundles.items():
                if not _is_non_empty_str(bundle_name):
                    problems.append(f"{rel_manifest}: bundle name must be a non-empty string")
                    continue
                if not isinstance(bundle_spec, dict) or not bundle_spec:
                    problems.append(
                        f"{rel_manifest}: bundle {bundle_name!r} must be a non-empty mapping"
                    )
                    continue
                for kind, members in bundle_spec.items():
                    if kind not in SHARED_OBJECT_KINDS:
                        problems.append(
                            f"{rel_manifest}: bundle {bundle_name!r} has unknown kind {kind!r} "
                            f"(allowed: {sorted(SHARED_OBJECT_KINDS)})"
                        )
                        continue
                    if not isinstance(members, list) or not members or not all(_is_non_empty_str(m) for m in members):
                        problems.append(
                            f"{rel_manifest}: bundle {bundle_name!r} field {kind!r} must be a non-empty list of strings"
                        )
                        continue
                    for item in members:
                        if not _shared_object_exists(source, kind, item):
                            problems.append(
                                f"{rel_manifest}: bundle {bundle_name!r} exports missing {kind} member {item!r}"
                            )

    # Validate settings/*.yaml parse cleanly and do not set forbidden factory-identity keys.
    for settings_file in sorted((source / "settings").glob("*.yaml")):
        settings_data = _load_yaml_mapping(settings_file, root, problems)
        if settings_data is None:
            continue
        for key in settings_data:
            if key in SETTINGS_FORBIDDEN_KEYS:
                problems.append(
                    f"{settings_file.relative_to(root)}: shared settings block cannot set {key!r}"
                )

    # Validate blueprint prompt file references exist.
    for bp_file in sorted((source / "blueprints").glob("*/blueprint.yaml")):
        bp_dir = bp_file.parent
        for match in re.finditer(r"^\s*file:\s*(\S+)\s*$", bp_file.read_text(), re.M):
            target = match.group(1).strip("\"'")
            if not (bp_dir / target).is_file():
                problems.append(
                    f"{bp_file.relative_to(root)}: prompt file {target!r} does not exist under {bp_dir.relative_to(root)}"
                )

    # Validate local runner: references and scorer worker references inside the shared source.
    runners = {p.stem for p in (source / "runners").glob("*.yaml")}
    worker_root = source / "workers" if (source / "workers").is_dir() else source / "agents"
    workers = (
        {p.name for p in worker_root.iterdir() if p.is_dir()}
        if worker_root.is_dir()
        else set()
    )
    for path in list(source.rglob("*.yaml")) + list(source.rglob("*.md")):
        if path.name.endswith(".yaml") and path.parent.name == "runners":
            continue
        for match in re.finditer(r"^\s*runner:\s*(\S+)\s*$", path.read_text(), re.M):
            name = match.group(1).strip("\"'")
            if name in ("null", "~") or name.startswith("{"):
                continue
            if name not in runners:
                problems.append(
                    f"{path.relative_to(root)}: runner {name!r} has no "
                    f"runners/{name}.yaml (have: {sorted(runners) or 'none'})"
                )
    for scorer in (source / "scorers").glob("*/scorer.md"):
        body = scorer.read_text()
        block = re.search(r"^(?:workers|agents):\n((?:\s*-\s*\S+\n)+)", body, re.M)
        if not block:
            continue
        for name in re.findall(r"-\s*(\S+)", block.group(1)):
            if name not in workers:
                problems.append(
                    f"{scorer.relative_to(root)}: scores worker {name!r}, "
                    f"which is not a declared directory under {worker_root.name}/ "
                    f"(have: {sorted(workers)})"
                )

def check_structure(root: Path, problems: list[str]) -> None:
    for example in example_dirs(root):
        rel = example.relative_to(root)
        if re.match(r"^[0-9]+-", example.name):
            problems.append(
                f"{rel}: example directory must use a descriptive name without a numeric prefix"
            )

        readme = example / "README.md"
        if readme.is_file():
            in_fence = False
            for lineno, line in enumerate(readme.read_text().splitlines(), start=1):
                if line.lstrip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if not in_fence and re.match(r"^#\s+[0-9]+:", line):
                    problems.append(
                        f"{readme.relative_to(root)}:{lineno}: example README H1 must not have a numeric prefix"
                    )

        runners = {p.stem for p in (example / "runners").glob("*.yaml")}
        has_agents = (example / "agents").is_dir()
        has_workers = (example / "workers").is_dir()
        if has_agents and has_workers:
            problems.append(
                f"{rel}: cannot combine agents/ and workers/ in the same factory definition"
            )
            continue

        factory_yaml = example / "factory.yaml"
        factory_yaml_text = factory_yaml.read_text()
        has_root_blueprint_extends = uses_root_blueprint_extends(factory_yaml_text)

        if example.name in BLUEPRINT_EXAMPLES:
            if not re.search(r"^blueprint:", factory_yaml_text, re.M):
                problems.append(
                    f"{factory_yaml.relative_to(root)}: blueprint example must declare a top-level blueprint: block"
                )
            if has_agents or (not has_workers and not has_root_blueprint_extends):
                problems.append(
                    f"{rel}: blueprint example must use workers/ rather than legacy agents/"
                )

        if has_workers:
            worker_root, worker_file = example / "workers", "worker.md"
        else:
            worker_root, worker_file = example / "agents", "agent.md"
        workers = (
            {p.name for p in worker_root.iterdir() if p.is_dir()}
            if worker_root.is_dir()
            else set()
        )

        imported_aliases: set[str] = set()
        if (example / "imports").is_dir():
            for imp_file in sorted((example / "imports").glob("*.yaml")):
                alias = imp_file.stem
                if alias in ("warp", "team"):
                    problems.append(
                        f"{imp_file.relative_to(root)}: import alias {alias!r} is reserved"
                    )
                else:
                    imported_aliases.add(alias)
                check_import_file(imp_file, root, problems)
            for subdir in ("workers", "runners", "automations", "scorers", "routers"):
                sub_path = example / subdir
                if not sub_path.is_dir():
                    continue
                for entry in sorted(sub_path.iterdir()):
                    if entry.name.startswith("@"):
                        ref_alias = entry.name[1:]
                        if ref_alias not in imported_aliases:
                            problems.append(
                                f"{entry.relative_to(root)}: override directory '@{ref_alias}' references "
                                f"undeclared import alias {ref_alias!r}"
                            )

        # runner: references resolve to a local runner or a declared imports/<alias>.yaml.
        for path in list(example.rglob("*.yaml")) + list(example.rglob("*.md")):
            if path.name.endswith(".yaml") and path.parent.name == "runners":
                continue
            for match in re.finditer(r"^\s*runner:\s*(\S+)\s*$", path.read_text(), re.M):
                name = match.group(1).strip("\"'")
                if name in ("null", "~"):
                    continue
                if "/" in name:
                    alias, _, _ = name.partition("/")
                    if alias not in imported_aliases:
                        problems.append(
                            f"{path.relative_to(root)}: imported runner {name!r} references "
                            f"undeclared import alias {alias!r} "
                            f"(have: {sorted(imported_aliases) or 'none'})"
                        )
                    continue
                if name not in runners:
                    problems.append(
                        f"{path.relative_to(root)}: runner {name!r} has no "
                        f"runners/{name}.yaml (have: {sorted(runners) or 'none'})"
                    )

        # Scorer workers:/agents: entries resolve.
        for scorer in (example / "scorers").glob("*/scorer.md"):
            body = scorer.read_text()
            block = re.search(r"^(?:workers|agents):\n((?:\s*-\s*\S+\n)+)", body, re.M)
            if not block:
                continue
            for name in re.findall(r"-\s*(\S+)", block.group(1)):
                if name not in workers:
                    problems.append(
                        f"{scorer.relative_to(root)}: scores worker {name!r}, "
                        f"which is not a declared directory under {worker_root.name}/ "
                        f"(have: {sorted(workers)})"
                    )

        # Exactly one foreman (or 0..1 local foreman when inheriting a hosted blueprint).
        foremen = []
        for name in sorted(workers):
            path = worker_root / name / worker_file
            if not path.is_file():
                continue
            fm = frontmatter_of(path)
            role = fm.get("workerRole") or fm.get("agentType")
            extends = fm.get("extends", "").strip("\"'")
            if role in ("FOREMAN", "MAIN") or HOSTED_FOREMAN_EXTENDS_RE.match(extends):
                foremen.append(name)
        if has_root_blueprint_extends:
            if len(foremen) > 1:
                problems.append(
                    f"{rel}: expected at most one local FOREMAN/MAIN worker when "
                    f"extending a shared blueprint, found {len(foremen)} ({foremen})"
                )
        elif len(foremen) != 1:
            problems.append(
                f"{rel}: expected exactly one FOREMAN/MAIN worker, found "
                f"{len(foremen)} ({foremen or 'none'})"
            )

    for source in shared_source_dirs(root):
        rel = source.relative_to(root)
        if re.match(r"^[0-9]+-", source.name):
            problems.append(
                f"{rel}: example directory must use a descriptive name without a numeric prefix"
            )
        if (source / "factory.yaml").is_file():
            problems.append(
                f"{rel}: shared-source directory must not contain both "
                "warp-factory-component-exports.yaml and factory.yaml"
            )
        if (source / "agents").is_dir() and (source / "workers").is_dir():
            problems.append(
                f"{rel}: cannot combine agents/ and workers/ in the same shared-source directory"
            )
        readme = source / "README.md"
        if readme.is_file():
            in_fence = False
            for lineno, line in enumerate(readme.read_text().splitlines(), start=1):
                if line.lstrip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if not in_fence and re.match(r"^#\s+[0-9]+:", line):
                    problems.append(
                        f"{readme.relative_to(root)}:{lineno}: example README H1 must not have a numeric prefix"
                    )
        check_shared_source_manifest(source, root, problems)


def markdown_files(root: Path) -> list[Path]:
    return [
        p
        for p in root.rglob("*.md")
        if ".git" not in p.parts and "node_modules" not in p.parts
    ]


def check_example_links(root: Path, problems: list[str]) -> None:
    known = {d.name for d in example_dirs(root)} | {d.name for d in shared_source_dirs(root)}
    for path in markdown_files(root):
        for match in re.finditer(r"(?<![a-z0-9-])examples/([a-z0-9][a-z0-9-]*)", path.read_text()):
            name = match.group(1)
            if name not in known:
                problems.append(
                    f"{path.relative_to(root)}: references examples/{name}, "
                    f"which does not exist"
                )


def is_vendored(rel_posix: str) -> bool:
    return rel_posix in VENDORED or any(
        rel_posix == prefix or rel_posix.startswith(prefix)
        for prefix in VENDORED_PREFIXES
    )


def verbatim_labels_for(rel_posix: str) -> tuple[str, ...]:
    for prefix, labels in VERBATIM_EXAMPLE_LABELS.items():
        if rel_posix.startswith(prefix):
            return labels
    return ()


def checkable_text_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for pattern in ("*.md", "*.yaml", "*.yml", "*.py"):
        for path in root.rglob(pattern):
            if ".git" in path.parts or "node_modules" in path.parts:
                continue
            if is_vendored(path.relative_to(root).as_posix()):
                continue
            files.append(path)
    return files


def check_terminology(root: Path, problems: list[str]) -> None:
    for path in checkable_text_files(root):
        rel = path.relative_to(root)
        if str(rel) in SELF_REFERENTIAL:
            continue
        labels = verbatim_labels_for(rel.as_posix())
        allowed = False
        for lineno, line in enumerate(path.read_text().splitlines(), start=1):
            where = f"{rel}:{lineno}"
            if "terminology-allow-begin" in line:
                allowed = True
                continue
            if "terminology-allow-end" in line:
                allowed = False
                continue
            if allowed:
                continue

            if re.search(r"\broster\b", line, re.I):
                problems.append(
                    f'{where}: says "roster"; the product term is "the default agents"'
                )
            if re.search(r"\bagent set\b", line, re.I):
                problems.append(
                    f'{where}: says "agent set"; the product term is "the default agents"'
                )

            # "Oz" is allowed only as the `oz` CLI binary or the type: oz value.
            for match in re.finditer(r"\bOz\b", line):
                problems.append(
                    f'{where}: says "Oz"; use "the Warp Agent harness" '
                    f"(the `oz` CLI binary and `type: oz` stay lowercase)"
                )
                break
            if re.search(r"\boz\b", line) and not re.search(
                r"(`|\$ |^\s*[-*]?\s*)oz [a-z]|type:\s*oz|`oz`|oz\.warp\.dev", line
            ):
                problems.append(
                    f'{where}: bare "oz" outside a command or the type: oz value'
                )

            # Bare capitalized "Factory" is never a proper noun.
            if any(s in line for s in VERBATIM_PRODUCT_STRINGS):
                continue
            # Lowercasing a listed label keeps every offset, so the positional
            # checks below still read the right prefix.
            scan = line
            for name in ALLOWED_PROPER_NAMES:
                scan = scan.replace(name, name.lower())
            for label in labels:
                scan = scan.replace(label, label.lower())
            for match in re.finditer(r"\bFactory\b", scan):
                start = match.start()
                if scan[:start].rstrip().endswith("Warp"):
                    continue  # "Warp Factory ..." is caught by the Factories rule below
                if start == 0 or scan[:start].strip() in ("#", "##", "###", "-", "*"):
                    continue  # sentence-initial capitals are positional
                problems.append(
                    f'{where}: bare "Factory"; write "Warp Factories" for the '
                    f'product or lowercase "factory" for an instance'
                )
                break
            if re.search(r"\bWarp Factory\b", line):
                problems.append(
                    f'{where}: "Warp Factory"; the product is "Warp Factories", '
                    f"always written in full"
                )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--root",
        default=None,
        help="Repository root to check (default: this script's repository).",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve() if args.root else DEFAULT_ROOT

    problems: list[str] = []
    check_structure(root, problems)
    check_example_links(root, problems)
    check_terminology(root, problems)

    if problems:
        print(f"{len(problems)} problem(s):")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("Conventions OK: structure, example links, and terminology.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
