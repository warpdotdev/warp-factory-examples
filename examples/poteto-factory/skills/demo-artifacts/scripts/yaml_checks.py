"""Report YAML formatting without treating scalar content as structural indentation."""

import argparse
import difflib
import json
from pathlib import Path

import yaml


def formatting(text):
    protected = set()
    for token in yaml.scan(text):
        if (
            isinstance(token, yaml.ScalarToken)
            and token.end_mark.line > token.start_mark.line
        ):
            protected.update(
                range(
                    token.start_mark.line + 1,
                    token.end_mark.line + bool(token.end_mark.column),
                )
            )
    problems = []
    structural = []
    for number, line in enumerate(text.splitlines()):
        if number in protected or not line.strip() or line.lstrip().startswith("#"):
            continue
        prefix = line[: len(line) - len(line.lstrip(" \t"))]
        if "\t" in prefix:
            problems.append({"line": number + 1, "check": "indentation_tabs"})
        structural.append((number + 1, len(prefix)))
    positive = [indent for _, indent in structural if indent]
    unit = min(positive, default=2)
    for line, indent in structural:
        if indent % unit:
            problems.append({"line": line, "check": "indentation_convention"})
    trailing = [
        n + 1
        for n, line in enumerate(text.splitlines())
        if n not in protected and line != line.rstrip(" \t")
    ]
    checks = {
        "indentation": not problems,
        "no_trailing_whitespace": not trailing,
        "final_newline": text.endswith("\n"),
    }
    return {"checks": checks, "problem_lines": problems, "trailing_lines": trailing}


def whitespace_patch(before, after, name="factory.yaml"):
    if yaml.safe_load(before) != yaml.safe_load(after):
        raise ValueError("Parsed YAML values changed")
    if "".join(before.split()) != "".join(after.split()):
        raise ValueError("Non-whitespace content changed")
    return "".join(
        difflib.unified_diff(
            before.splitlines(True),
            after.splitlines(True),
            fromfile=f"baseline/{name}",
            tofile=f"proposal/{name}",
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    try:
        before = args.source.read_text("utf-8")
        if args.compare:
            print(
                whitespace_patch(
                    before, args.compare.read_text("utf-8"), args.source.name
                ),
                end="",
            )
        else:
            print(json.dumps(formatting(before), indent=2))
    except (OSError, ValueError, yaml.YAMLError) as error:
        parser.exit(1, f"YAML check failed: {error}\n")


if __name__ == "__main__":
    main()
