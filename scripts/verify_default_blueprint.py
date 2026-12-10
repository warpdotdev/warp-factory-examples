#!/usr/bin/env python3
"""Verify examples/warp-default-blueprint against warp-server's canonical seeds.

examples/warp-default-blueprint is a snapshot of Warp's shipped default
blueprint for GitHub + Linear + Slack (with short worker slugs and inline stage
prompts). `scripts/validate_factory_files.py` checks schema validity, while
this script checks that the committed tree still matches warp-server's own
seed definitions under `logic/factorysource/defaults/`.

warp-server is private, so this is a local, on-demand check for Warp
maintainers, not a CI step.

Usage:
    python3 scripts/verify_default_blueprint.py --warp-server /path/to/warp-server
    python3 scripts/verify_default_blueprint.py --ref <sha>   # fetches via `gh api`

Exit codes:
    0  reconstructed the default blueprint and found no divergence.
    1  reconstructed the default blueprint and found at least one divergence.
    2  could not reconstruct the default blueprint (source unavailable). Not a pass.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any

PINNED_REF = "9812e3ae236bae8d8f88360b333c79b7f70b5f5d"
DEFAULT_REPO = "warpdotdev/warp-server"
DEFAULTS_ROOT = "logic/factorysource/defaults"

# (Go BlueprintWorkerKey, local directory slug, expected workerRole or None, template filename)
WORKERS = [
    ("BlueprintForeman", "foreman", "FOREMAN", "foreman.md"),
    ("BlueprintWorker", "task-worker", None, "worker.md"),
    ("BlueprintResearcher", "researcher", None, "researcher.md"),
]

WORKER_SLUG_BY_GO_VAR = {
    "foreman": "foreman",
    "worker": "task-worker",
    "researcher": "researcher",
}

EXPECTED_SKILL_FILES = [
    ("code-quality/SKILL.md", False),
    ("code-review/SKILL.md", False),
    ("github/SKILL.md", False),
    ("github/scripts/resolve-threads", True),
    ("linear/SKILL.md", False),
    ("pre-work-checks/SKILL.md", False),
    ("slack/SKILL.md", False),
    ("ui-verification/SKILL.md", False),
]

# (automation dir name, expected stage or None, prompt file relative to DEFAULTS_ROOT or None)
EXPECTED_AUTOMATIONS = [
    ("Slack DMs", None, None),
    ("Slack app mentions", None, None),
    ("Linear agent sessions", None, None),
    ("GitHub mentions and assignments", None, None),
    ("GitHub PR closed or merged", None, "automations/github-pr-closed-or-merged.md"),
    ("GitHub PR labeled", "review", "blueprint/automations/github-pr-labeled.md"),
    ("GitHub issue labeled", None, None),
    ("GitHub PR review submitted", "implement", "automations/github-pr-review-submitted.md"),
]

# (scorer name, target_key, target_values, rubric path relative to DEFAULTS_ROOT)
EXPECTED_SCORERS = [
    ("Code Quality", "stages", ["implement"], "scorers/code-quality.md"),
    ("Efficiency", "workers", ["task-worker", "foreman"], "blueprint/scorers/efficiency.md"),
    ("Task Compliance", "workers", ["task-worker", "foreman"], "blueprint/scorers/task-compliance.md"),
    ("Procedure Compliance", "workers", ["task-worker", "foreman"], "scorers/procedure-compliance.md"),
    ("Verbosity", "workers", ["task-worker", "foreman"], "scorers/verbosity-compliance.md"),
    ("Stage Transition Compliance", "workers", ["task-worker", "foreman"], "blueprint/scorers/stage-transition-compliance.md"),
]

# Default scorer model from warp-server's model/types/ai/types.go (GPT56LunaExtraHighReasoning).
EXPECTED_SCORER_MODEL = "gpt-5-6-luna-xhigh"


class SourceUnavailable(Exception):
    """Raised when a canonical source file cannot be read at all."""


def read_local_bytes(warp_server_root: Path, rel_path: str) -> bytes:
    path = warp_server_root / rel_path
    try:
        return path.read_bytes()
    except OSError as exc:
        raise SourceUnavailable(f"could not read {path}: {exc}") from exc


def read_via_gh_bytes(repo: str, ref: str, rel_path: str) -> bytes:
    api_path = f"repos/{repo}/contents/{rel_path}?ref={ref}"
    try:
        proc = subprocess.run(
            ["gh", "api", api_path],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise SourceUnavailable("`gh` CLI not found on PATH") from exc
    if proc.returncode != 0:
        raise SourceUnavailable(
            f"gh api {api_path} (ref={ref}) failed: {proc.stderr.strip() or '(no stderr)'}"
        )
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise SourceUnavailable(f"unexpected non-JSON response for {rel_path}: {exc}") from exc
    content = payload.get("content")
    if content is None or payload.get("encoding") != "base64":
        raise SourceUnavailable(f"unexpected response shape for {rel_path}: {payload!r}")
    return base64.b64decode(content)


def resolve_git_head(root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise SourceUnavailable("`git` CLI not found on PATH") from exc
    if proc.returncode != 0:
        raise SourceUnavailable(
            f"{root} is not a git checkout (git rev-parse HEAD failed): "
            f"{proc.stderr.strip() or '(no stderr)'}"
        )
    return proc.stdout.strip()


def resolve_git_ref(root: Path, ref: str) -> str | None:
    proc = subprocess.run(
        ["git", "-C", str(root), "rev-parse", ref],
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip() if proc.returncode == 0 else None


def make_loader(args: argparse.Namespace):
    """Returns (load_bytes, load_text, resolved_ref)."""
    if args.warp_server:
        root = Path(args.warp_server)
        if not (root / DEFAULTS_ROOT / "blueprint.go").is_file():
            raise SourceUnavailable(f"{root / DEFAULTS_ROOT / 'blueprint.go'} does not exist")
        head_sha = resolve_git_head(root)
        if head_sha != args.ref and resolve_git_ref(root, args.ref) != head_sha:
            raise SourceUnavailable(
                f"{root} is checked out at {head_sha}, not the requested ref "
                f"{args.ref!r}. Check out the requested ref there, or pass "
                f"--ref to match what's actually checked out."
            )
        load_bytes = lambda rel: read_local_bytes(root, rel)
        return load_bytes, (lambda rel: load_bytes(rel).decode("utf-8")), head_sha
    load_bytes = lambda rel: read_via_gh_bytes(args.repo, args.ref, rel)
    return load_bytes, (lambda rel: load_bytes(rel).decode("utf-8")), args.ref


# --- Minimal stdlib YAML parser for factory.yaml and frontmatter ---

def _unescape_double_quoted(text: str) -> str:
    return json.loads(text)


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if not s:
        return ""
    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        return _unescape_double_quoted(s)
    if s.startswith("'") and s.endswith("'") and len(s) >= 2:
        return s[1:-1].replace("''", "'")
    if s == "true":
        return True
    if s == "false":
        return False
    if s in ("null", "~"):
        return None
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part) for part in inner.split(",")]
    return s


def _strip_blank_and_comments(lines: list[str], idx: int) -> int:
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        break
    return idx


def _parse_block_scalar(lines: list[str], idx: int, parent_indent: int, style: str) -> tuple[str, int]:
    chomping = "clip"
    if style.endswith("-"):
        chomping = "strip"
    elif style.endswith("+"):
        chomping = "keep"
    folded = style.startswith(">")

    block_lines: list[str] = []
    content_indent: int | None = None
    while idx < len(lines):
        line = lines[idx]
        if not line.strip():
            block_lines.append("")
            idx += 1
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent <= parent_indent:
            break
        if content_indent is None:
            content_indent = indent
        block_lines.append(line[content_indent:])
        idx += 1

    trailing_blanks = 0
    while block_lines and block_lines[-1] == "":
        block_lines.pop()
        trailing_blanks += 1

    if folded:
        out_parts: list[str] = []
        for i, line in enumerate(block_lines):
            if i > 0:
                out_parts.append("\n" if line == "" or block_lines[i - 1] == "" else " ")
            out_parts.append(line)
        result = "".join(out_parts)
    else:
        result = "\n".join(block_lines)

    if chomping == "clip":
        if block_lines:
            result += "\n"
    elif chomping == "keep":
        if block_lines:
            result += "\n" * (1 + trailing_blanks)
    return result, idx


def _split_key_value(content: str) -> tuple[str, str]:
    in_quote: str | None = None
    i = 0
    while i < len(content):
        ch = content[i]
        if in_quote:
            if ch == "\\" and in_quote == '"':
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
        else:
            if ch in ('"', "'"):
                in_quote = ch
            elif ch == ":" and (i + 1 == len(content) or content[i + 1] == " "):
                return content[:i].strip(), content[i + 1:].strip()
        i += 1
    raise ValueError(f"expected key: value pair in YAML line: {content!r}")


def _parse_yaml_node(lines: list[str], idx: int, min_indent: int) -> tuple[Any, int]:
    idx = _strip_blank_and_comments(lines, idx)
    if idx >= len(lines):
        return None, idx
    line = lines[idx]
    indent = len(line) - len(line.lstrip(" "))
    if indent < min_indent:
        return None, idx
    if line[indent:].startswith("- ") or line[indent:] == "-":
        return _parse_yaml_list(lines, idx, indent)
    return _parse_yaml_map(lines, idx, indent)


def _parse_yaml_list(lines: list[str], idx: int, list_indent: int) -> tuple[list[Any], int]:
    items: list[Any] = []
    while idx < len(lines):
        idx = _strip_blank_and_comments(lines, idx)
        if idx >= len(lines):
            break
        line = lines[idx]
        indent = len(line) - len(line.lstrip(" "))
        if indent < list_indent:
            break
        if indent != list_indent or not (line[indent:].startswith("- ") or line[indent:] == "-"):
            break
        rest = line[indent + 2:] if line[indent:].startswith("- ") else ""
        if not rest.strip():
            idx += 1
            val, idx = _parse_yaml_node(lines, idx, list_indent + 1)
            items.append(val)
            continue
        # Check if this list item is an inline mapping entry (`- key: val`).
        try:
            key, val_str = _split_key_value(rest)
        except ValueError:
            items.append(_parse_scalar(rest))
            idx += 1
            continue
        item_indent = list_indent + 2
        mapping: dict[str, Any] = {}
        idx += 1
        if val_str in ("|", "|-", "|+", ">", ">-", ">+"):
            mapping[key], idx = _parse_block_scalar(lines, idx, item_indent, val_str)
        elif val_str == "":
            mapping[key], idx = _parse_yaml_node(lines, idx, item_indent + 1)
        else:
            mapping[key] = _parse_scalar(val_str)
        # Continue reading sibling keys of this list-item mapping.
        while idx < len(lines):
            idx = _strip_blank_and_comments(lines, idx)
            if idx >= len(lines):
                break
            nxt = lines[idx]
            nxt_indent = len(nxt) - len(nxt.lstrip(" "))
            if nxt_indent < item_indent:
                break
            if nxt_indent != item_indent:
                break
            k2, v2 = _split_key_value(nxt[nxt_indent:])
            idx += 1
            if v2 in ("|", "|-", "|+", ">", ">-", ">+"):
                mapping[k2], idx = _parse_block_scalar(lines, idx, item_indent, v2)
            elif v2 == "":
                mapping[k2], idx = _parse_yaml_node(lines, idx, item_indent + 1)
            else:
                mapping[k2] = _parse_scalar(v2)
        items.append(mapping)
    return items, idx


def _parse_yaml_map(lines: list[str], idx: int, map_indent: int) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    while idx < len(lines):
        idx = _strip_blank_and_comments(lines, idx)
        if idx >= len(lines):
            break
        line = lines[idx]
        indent = len(line) - len(line.lstrip(" "))
        if indent < map_indent:
            break
        if indent != map_indent:
            break
        key, val_str = _split_key_value(line[indent:])
        idx += 1
        if val_str in ("|", "|-", "|+", ">", ">-", ">+"):
            mapping[key], idx = _parse_block_scalar(lines, idx, map_indent, val_str)
        elif val_str == "":
            mapping[key], idx = _parse_yaml_node(lines, idx, map_indent + 1)
        else:
            mapping[key] = _parse_scalar(val_str)
    return mapping, idx


def parse_yaml(text: str) -> dict[str, Any]:
    lines = text.splitlines()
    result, _ = _parse_yaml_node(lines, 0, 0)
    if not isinstance(result, dict):
        raise ValueError("expected top-level YAML mapping")
    return result


FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)


def parse_frontmatter_file(content: str) -> tuple[dict[str, Any], str]:
    match = FRONTMATTER_RE.match(content)
    if not match:
        raise ValueError("file does not start with a --- frontmatter block")
    fm_block, body = match.groups()
    return parse_yaml(fm_block), body


# --- Go source parsers ---

def parse_seed_model_consts(seeds_go: str) -> dict[str, str]:
    models: dict[str, str] = {}
    for m in re.finditer(r'(\w+SeedModel)\s*=\s*"([^"]+)"', seeds_go):
        models[m.group(1)] = m.group(2)
    return models


def parse_blueprint_workers(blueprint_go: str, model_consts: dict[str, str]) -> dict[str, tuple[str, str, str]]:
    """Returns {BlueprintWorkerKey: (role_prefix, description, model)}."""
    pattern = re.compile(
        r'Role:\s*enums\.(\w+?)AgentType,\s*'
        r'Description:\s*"((?:[^"\\]|\\.)*)",\s*'
        r'Model:\s*(\w+|"[^"]+"),\s*'
        r'Prompt:\s*\w+,\s*\},\s*'
        r'Key:\s*(\w+),',
        re.DOTALL,
    )
    workers: dict[str, tuple[str, str, str]] = {}
    for m in pattern.finditer(blueprint_go):
        role, desc, model_expr, key = m.groups()
        model = model_expr.strip('"') if model_expr.startswith('"') else model_consts.get(model_expr, model_expr)
        workers[key] = (role, json.loads(f'"{desc}"'), model)
    return workers


def _go_string_consts(go_src: str) -> dict[str, str]:
    consts: dict[str, str] = {}
    for m in re.finditer(r'(\w+)\s*=\s*"((?:[^"\\]|\\.)*)"', go_src):
        consts[m.group(1)] = json.loads(f'"{m.group(2)}"')
    for m in re.finditer(r'(\w+)\s*=\s*`([^`]*)`', go_src):
        consts[m.group(1)] = m.group(2)
    return consts


def _eval_go_str(expr: str, consts: dict[str, str]) -> str:
    expr = expr.strip()
    if expr.startswith('"') and expr.endswith('"'):
        return json.loads(expr)
    if expr.startswith("`") and expr.endswith("`"):
        return expr[1:-1]
    if expr == "factoryfile.BlueprintEndStage":
        return "end"
    if expr in consts:
        return consts[expr]
    raise ValueError(f"cannot evaluate Go string expression: {expr!r}")


def _extract_brace_block(src: str, open_idx: int) -> tuple[str, int]:
    depth = 0
    in_str: str | None = None
    i = open_idx
    while i < len(src):
        ch = src[i]
        if in_str:
            if ch == "\\" and in_str == '"':
                i += 2
                continue
            if ch == in_str:
                in_str = None
        else:
            if ch in ('"', '`'):
                in_str = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return src[open_idx + 1:i], i + 1
        i += 1
    raise ValueError("unclosed brace block in Go source")


def _parse_go_edges(block: str, consts: dict[str, str]) -> list[dict[str, str]]:
    edges: list[dict[str, str]] = []
    for m in re.finditer(r'\{Stage:\s*([^,]+),\s*When:\s*("((?:[^"\\]|\\.)*)"|`([^`]*)`)\}', block):
        stage_expr = m.group(1).strip()
        when_expr = m.group(2).strip()
        edges.append({
            "stage": _eval_go_str(stage_expr, consts),
            "when": _eval_go_str(when_expr, consts),
        })
    return edges


def _parse_go_contract(block: str, field: str, consts: dict[str, str]) -> str | None:
    m = re.search(rf'\b{field}:\s*blueprintContract\((.*?)\),', block, re.DOTALL)
    if m:
        lines = [json.loads(s) for s in re.findall(r'"(?:[^"\\]|\\.)*"', m.group(1))]
        return "\n".join(lines)
    m2 = re.search(rf'\b{field}:\s*("(?:[^"\\]|\\.)*"|`[^`]*`|\w+),', block)
    if m2:
        return _eval_go_str(m2.group(1), consts)
    return None


def _parse_go_loopins(block: str, consts: dict[str, str], direct_scoping: dict[str, str]) -> dict[str, dict[str, str]]:
    m = re.search(r'\bLoopIns:\s*\[\]factoryfile\.BlueprintLoopIn\{', block)
    if not m:
        return {}
    body, _ = _extract_brace_block(block, m.end() - 1)
    gates: dict[str, dict[str, str]] = {}
    i = 0
    while i < len(body):
        if body[i:i + len("directEntryScoping")] == "directEntryScoping":
            gates[direct_scoping["name"]] = {
                "when": direct_scoping["when"],
                "prompt": direct_scoping["prompt"],
                "outputs": direct_scoping["outputs"],
            }
            i += len("directEntryScoping")
            continue
        if body[i] == "{":
            item_body, i = _extract_brace_block(body, i)
            name_m = re.search(r'Name:\s*("(?:[^"\\]|\\.)*"|\w+),', item_body)
            when_m = re.search(r'When:\s*("(?:[^"\\]|\\.)*"|\w+),', item_body)
            prompt_m = re.search(r'Prompt:\s*("(?:[^"\\]|\\.)*"|\w+),', item_body)
            outputs_m = re.search(r'Outputs:\s*("(?:[^"\\]|\\.)*"|\w+),', item_body)
            if name_m and prompt_m and outputs_m:
                gate: dict[str, str] = {}
                if when_m:
                    gate["when"] = _eval_go_str(when_m.group(1), consts)
                gate["prompt"] = _eval_go_str(prompt_m.group(1), consts)
                gate["outputs"] = _eval_go_str(outputs_m.group(1), consts)
                gates[_eval_go_str(name_m.group(1), consts)] = gate
            continue
        i += 1
    return gates


def _split_top_level_braces(body: str) -> list[str]:
    items: list[str] = []
    i = 0
    while i < len(body):
        if body[i] == "{":
            inner, i = _extract_brace_block(body, i)
            items.append(inner)
            continue
        i += 1
    return items


def _strip_nested_stages(block: str) -> tuple[str, str | None]:
    m = re.search(r'\bStages:\s*\[\]factoryfile\.BlueprintStage\{', block)
    if not m:
        return block, None
    inner, end = _extract_brace_block(block, m.end() - 1)
    return block[:m.start()] + block[end:], inner


def _parse_go_stages(stages_body: str, consts: dict[str, str], direct_scoping: dict[str, str], stage_prompts: dict[str, str]) -> dict[str, dict[str, Any]]:
    stages: dict[str, dict[str, Any]] = {}
    for raw in _split_top_level_braces(stages_body):
        outer, nested_body = _strip_nested_stages(raw)
        name_m = re.search(r'\bName:\s*(\w+),', outer)
        desc_m = re.search(r'\bDescription:\s*("(?:[^"\\]|\\.)*"),', outer)
        prof_m = re.search(r'\bProfile:\s*(\w+),', outer)
        if not (name_m and prof_m):
            continue
        name = _eval_go_str(name_m.group(1), consts)
        stage_dict: dict[str, Any] = {}
        if desc_m:
            stage_dict["description"] = _eval_go_str(desc_m.group(1), consts)
        stage_dict["worker"] = WORKER_SLUG_BY_GO_VAR[prof_m.group(1)]
        inputs = _parse_go_contract(outer, "Inputs", consts)
        if inputs is not None:
            stage_dict["inputs"] = inputs
        outputs = _parse_go_contract(outer, "Outputs", consts)
        if outputs is not None:
            stage_dict["outputs"] = outputs
        if nested_body is not None:
            start_m = re.search(r'\bStart:\s*\[\]factoryfile\.BlueprintEdge\{', outer)
            if start_m:
                start_body, _ = _extract_brace_block(outer, start_m.end() - 1)
                stage_dict["start"] = {"to": _parse_go_edges(start_body, consts)}
            stage_dict["stages"] = _parse_go_stages(nested_body, consts, direct_scoping, stage_prompts)
        else:
            stage_dict["prompt"] = stage_prompts[name]
        gates = _parse_go_loopins(outer, consts, direct_scoping)
        if gates:
            stage_dict["gates"] = gates
        to_m = re.search(r'\bTo:\s*\[\]factoryfile\.BlueprintEdge\{', outer)
        if to_m:
            to_body, _ = _extract_brace_block(outer, to_m.end() - 1)
            stage_dict["to"] = _parse_go_edges(to_body, consts)
        stages[name] = stage_dict
    return stages


def parse_expected_blueprint(blueprint_go: str, stage_prompts: dict[str, str]) -> dict[str, Any]:
    consts = _go_string_consts(blueprint_go)
    fn_m = re.search(r'func SeedBlueprint\(', blueprint_go)
    if not fn_m:
        raise ValueError("SeedBlueprint not found in blueprint.go")
    fn_open = blueprint_go.index("{", fn_m.end())
    fn_body, _ = _extract_brace_block(blueprint_go, fn_open)

    direct_scoping = {
        "name": "scoping",
        "when": consts["blueprintDirectEntryScopingWhen"],
        "prompt": consts["blueprintDirectEntryScopingPrompt"],
        "outputs": consts["blueprintScopingAnswers"],
    }

    spec_m = re.search(r'return &factoryfile\.BlueprintSpec\{', fn_body)
    if not spec_m:
        raise ValueError("BlueprintSpec literal not found in SeedBlueprint")
    spec_body, _ = _extract_brace_block(fn_body, spec_m.end() - 1)
    outer, stages_body = _strip_nested_stages(spec_body)
    prof_m = re.search(r'\bProfile:\s*(\w+),', outer)
    start_m = re.search(r'\bStart:\s*\[\]factoryfile\.BlueprintEdge\{', outer)
    if not (prof_m and start_m and stages_body is not None):
        raise ValueError("incomplete BlueprintSpec in blueprint.go")
    start_body, _ = _extract_brace_block(outer, start_m.end() - 1)
    return {
        "worker": WORKER_SLUG_BY_GO_VAR[prof_m.group(1)],
        "start": {"to": _parse_go_edges(start_body, consts)},
        "stages": _parse_go_stages(stages_body, consts, direct_scoping, stage_prompts),
    }


def parse_scorer_metadata(scorers_go: str) -> dict[str, dict[str, Any]]:
    """Extracts description, labels, threshold, samplingRate, and selfImprovement per scorer name."""
    consts = _go_string_consts(scorers_go)
    meta: dict[str, dict[str, Any]] = {}
    for m in re.finditer(r'Name:\s*("(?:[^"\\]|\\.)*"|\w+),\s*Description:\s*("(?:[^"\\]|\\.)*"),', scorers_go):
        # Walk back to the opening '{' of this SeedScorer literal.
        open_idx = scorers_go.rfind("{", 0, m.start())
        block, _ = _extract_brace_block(scorers_go, open_idx)
        name = _eval_go_str(m.group(1), consts)
        desc = _eval_go_str(m.group(2), consts)
        labels: list[dict[str, Any]] = []
        lm = re.search(r'Labels:\s*\[\]factoryfile\.ScoreLabelSpec\{', block)
        if lm:
            lbody, _ = _extract_brace_block(block, lm.end() - 1)
            for item in _split_top_level_braces(lbody):
                vm = re.search(r'Value:\s*"([^"]+)"', item)
                dm = re.search(r'Description:\s*"((?:[^"\\]|\\.)*)"', item)
                sm = re.search(r'Score:\s*([0-9.]+)', item)
                if vm and dm and sm:
                    labels.append({
                        "value": vm.group(1),
                        "description": json.loads(f'"{dm.group(1)}"'),
                        "score": sm.group(1),
                    })
        tm = re.search(r'Threshold:\s*([0-9.]+)', block)
        srm = re.search(r'SamplingRate:\s*"([^"]+)"', block)
        sim = re.search(r'SelfImprovement:\s*(true|false)', block)
        meta[name] = {
            "description": desc,
            "labels": labels,
            "passingScore": tm.group(1) if tm else "",
            "samplingRate": srm.group(1) if srm else "",
            "selfImprovement": (sim.group(1) == "true") if sim else False,
        }
    return meta


# terminology-allow-begin
def render_appendix(is_foreman: bool) -> str:
    """Reimplements prompts.go's integrationSkillAppendix for GitHub + Linear + Slack."""
    lines = [
        "## Selected integration skills",
        "- Tracker: before creating or updating a tracking issue, confirm which issue tracker is currently configured for this Factory. Use only that configured tracker. Do not infer one from available skills or code forges. If none is configured, proceed without a tracking issue.",
        "- Code forge: read the `github` skill at its path in the available skills catalog.",
    ]
    if is_foreman:
        lines.append("- Communications: read the skill for the chat surface the request arrived from.")
    return "\n".join(lines)
# terminology-allow-end


def render_expected_prompt(template: str, is_foreman: bool) -> str:
    body = template[:-1] if template.endswith("\n") else template
    return body + "\n\n" + render_appendix(is_foreman)


def compare_blueprints(actual: Any, expected: Any, path: str, divergences: list[str]) -> None:
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            divergences.append(f"{path}: expected mapping, got {type(actual).__name__}")
            return
        for key in expected:
            if key not in actual:
                divergences.append(f"{path}.{key}: missing key")
            else:
                compare_blueprints(actual[key], expected[key], f"{path}.{key}", divergences)
        for key in actual:
            if key not in expected:
                divergences.append(f"{path}.{key}: unexpected extra key")
    elif isinstance(expected, list):
        if not isinstance(actual, list):
            divergences.append(f"{path}: expected list, got {type(actual).__name__}")
            return
        if len(actual) != len(expected):
            divergences.append(f"{path}: length {len(actual)} != expected {len(expected)}")
            return
        for i, (a_item, e_item) in enumerate(zip(actual, expected)):
            compare_blueprints(a_item, e_item, f"{path}[{i}]", divergences)
    else:
        a_norm = actual.rstrip("\n") if isinstance(actual, str) else actual
        e_norm = expected.rstrip("\n") if isinstance(expected, str) else expected
        if a_norm != e_norm:
            divergences.append(f"{path}: value diverged from warp-server seed")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--example",
        default=None,
        help="Path to the example tree (default: examples/warp-default-blueprint).",
    )
    parser.add_argument(
        "--warp-server",
        default=None,
        help="Path to a local warp-server checkout at --ref.",
    )
    parser.add_argument(
        "--ref",
        default=PINNED_REF,
        help=f"warp-server commit SHA (default: {PINNED_REF}).",
    )
    parser.add_argument(
        "--repo",
        default=DEFAULT_REPO,
        help=f"warp-server repository for `gh api` (default: {DEFAULT_REPO}).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    example_root = Path(args.example) if args.example else repo_root / "examples" / "warp-default-blueprint"

    try:
        load_bytes, load_text, resolved_ref = make_loader(args)
        seeds_go = load_text(f"{DEFAULTS_ROOT}/seeds.go")
        blueprint_go = load_text(f"{DEFAULTS_ROOT}/blueprint.go")
        scorers_go = load_text(f"{DEFAULTS_ROOT}/scorers.go")
        stage_prompts = {
            name: load_text(f"{DEFAULTS_ROOT}/blueprint/stages/{name}.md")
            for name in ("research", "triage", "spec", "implement", "review")
        }
    except SourceUnavailable as exc:
        print(f"NOT VERIFIED: could not read canonical sources: {exc}", file=sys.stderr)
        return 2

    divergences: list[str] = []

    # 1. Workers
    model_consts = parse_seed_model_consts(seeds_go)
    expected_workers = parse_blueprint_workers(blueprint_go, model_consts)
    for go_key, slug, expected_role, tpl_file in WORKERS:
        if go_key not in expected_workers:
            divergences.append(f"workers/{slug}: blueprint.go has no {go_key} entry")
            continue
        _, expected_desc, expected_model = expected_workers[go_key]
        try:
            tpl = load_text(f"{DEFAULTS_ROOT}/blueprint/workers/{tpl_file}")
        except SourceUnavailable as exc:
            print(f"NOT VERIFIED: could not read canonical sources: {exc}", file=sys.stderr)
            return 2
        worker_path = example_root / "workers" / slug / "worker.md"
        try:
            local_content = worker_path.read_text(encoding="utf-8")
            fm, local_body = parse_frontmatter_file(local_content)
        except (OSError, ValueError) as exc:
            divergences.append(f"workers/{slug}: {exc}")
            continue
        actual_role = fm.get("workerRole")
        if expected_role == "FOREMAN":
            if actual_role != "FOREMAN":
                divergences.append(f"workers/{slug}: workerRole is {actual_role!r}, expected 'FOREMAN'")
        elif actual_role not in (None, "CUSTOM"):
            divergences.append(f"workers/{slug}: workerRole is {actual_role!r}, expected absent or 'CUSTOM'")
        if fm.get("description") != expected_desc:
            divergences.append(f"workers/{slug}: description diverged from blueprint.go")
        if fm.get("model") != expected_model:
            divergences.append(
                f"workers/{slug}: model is {fm.get('model')!r}, expected {expected_model!r}"
            )
        expected_body = render_expected_prompt(tpl, is_foreman=(slug == "foreman"))
        if local_body.rstrip("\n") != expected_body.rstrip("\n"):
            divergences.append(
                f"workers/{slug}: worker.md body does not match blueprint/workers/{tpl_file} + appendix"
            )

    # 2. Blueprint in factory.yaml
    factory_yaml_path = example_root / "factory.yaml"
    try:
        factory_doc = parse_yaml(factory_yaml_path.read_text(encoding="utf-8"))
        expected_bp = parse_expected_blueprint(blueprint_go, stage_prompts)
    except (OSError, ValueError) as exc:
        divergences.append(f"factory.yaml: {exc}")
    else:
        if "blueprint" not in factory_doc:
            divergences.append("factory.yaml: missing top-level blueprint block")
        else:
            compare_blueprints(factory_doc["blueprint"], expected_bp, "blueprint", divergences)

    # 3. Seeded skills (7 directories, byte-for-byte + executable bit)
    skills_root = example_root / "skills"
    expected_skill_paths = {rel for rel, _ in EXPECTED_SKILL_FILES}
    if skills_root.is_dir():
        actual_skill_paths = {
            p.relative_to(skills_root).as_posix()
            for p in skills_root.rglob("*")
            if p.is_file()
        }
        for extra in sorted(actual_skill_paths - expected_skill_paths):
            divergences.append(f"skills/{extra}: unexpected extra skill file")
    for rel, should_be_exec in EXPECTED_SKILL_FILES:
        try:
            expected_bytes = load_bytes(f"{DEFAULTS_ROOT}/skills/{rel}")
        except SourceUnavailable as exc:
            print(f"NOT VERIFIED: could not read canonical sources: {exc}", file=sys.stderr)
            return 2
        local_skill = skills_root / rel
        if not local_skill.is_file():
            divergences.append(f"skills/{rel}: missing file")
            continue
        if local_skill.read_bytes() != expected_bytes:
            divergences.append(f"skills/{rel}: content does not match warp-server")
        is_exec = bool(local_skill.stat().st_mode & stat.S_IXUSR)
        if should_be_exec and not is_exec:
            divergences.append(f"skills/{rel}: missing executable bit")

    # 4. Seeded scorers
    scorer_meta = parse_scorer_metadata(scorers_go)
    for name, target_key, expected_targets, rubric_rel in EXPECTED_SCORERS:
        try:
            expected_rubric = load_text(f"{DEFAULTS_ROOT}/{rubric_rel}")
        except SourceUnavailable as exc:
            print(f"NOT VERIFIED: could not read canonical sources: {exc}", file=sys.stderr)
            return 2
        scorer_path = example_root / "scorers" / name / "scorer.md"
        try:
            fm, local_rubric = parse_frontmatter_file(scorer_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            divergences.append(f"scorers/{name}: {exc}")
            continue
        meta = scorer_meta.get(name)
        if not meta:
            divergences.append(f"scorers/{name}: not found in scorers.go")
            continue
        if fm.get("name") != name:
            divergences.append(f"scorers/{name}: name is {fm.get('name')!r}, expected {name!r}")
        if fm.get("description") != meta["description"]:
            divergences.append(f"scorers/{name}: description diverged from scorers.go")
        if fm.get(target_key) != expected_targets:
            divergences.append(
                f"scorers/{name}: {target_key} is {fm.get(target_key)!r}, expected {expected_targets!r}"
            )
        if fm.get("labels") != meta["labels"]:
            divergences.append(f"scorers/{name}: labels diverged from scorers.go")
        if str(fm.get("passingScore")) != str(meta["passingScore"]):
            divergences.append(
                f"scorers/{name}: passingScore is {fm.get('passingScore')!r}, expected {meta['passingScore']!r}"
            )
        if str(fm.get("samplingRate")) != str(meta["samplingRate"]):
            divergences.append(
                f"scorers/{name}: samplingRate is {fm.get('samplingRate')!r}, expected {meta['samplingRate']!r}"
            )
        if fm.get("model") != EXPECTED_SCORER_MODEL:
            divergences.append(
                f"scorers/{name}: model is {fm.get('model')!r}, expected {EXPECTED_SCORER_MODEL!r}"
            )
        if fm.get("selfImprovement") is not meta["selfImprovement"]:
            divergences.append(
                f"scorers/{name}: selfImprovement is {fm.get('selfImprovement')!r}, expected {meta['selfImprovement']!r}"
            )
        if local_rubric.rstrip("\n") != expected_rubric.rstrip("\n"):
            divergences.append(f"scorers/{name}: rubric body diverged from {rubric_rel}")

    # 5. Seeded automations
    for name, expected_stage, prompt_rel in EXPECTED_AUTOMATIONS:
        auto_path = example_root / "automations" / name / "automation.md"
        try:
            fm, local_prompt = parse_frontmatter_file(auto_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            divergences.append(f"automations/{name}: {exc}")
            continue
        if fm.get("stage") != expected_stage:
            divergences.append(
                f"automations/{name}: stage is {fm.get('stage')!r}, expected {expected_stage!r}"
            )
        if prompt_rel is None:
            if local_prompt.strip():
                divergences.append(f"automations/{name}: expected empty prompt body")
        else:
            try:
                expected_prompt = load_text(f"{DEFAULTS_ROOT}/{prompt_rel}")
            except SourceUnavailable as exc:
                print(f"NOT VERIFIED: could not read canonical sources: {exc}", file=sys.stderr)
                return 2
            if local_prompt.rstrip("\n") != expected_prompt.rstrip("\n"):
                divergences.append(f"automations/{name}: prompt body diverged from {prompt_rel}")

    if args.json:
        print(json.dumps({"divergences": divergences, "resolved_ref": resolved_ref}, indent=2))
    elif divergences:
        print(f"DIVERGED: {len(divergences)} issue(s) found against {resolved_ref}:")
        for item in divergences:
            print(f"  - {item}")
    else:
        print(f"OK: {example_root} matches {DEFAULTS_ROOT} at {resolved_ref}.")

    return 1 if divergences else 0


if __name__ == "__main__":
    sys.exit(main())
