"""Submit a complete factory source tree to the authoritative server parser."""

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from demo import IGNORED, fingerprint, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    root = args.directory.resolve()
    try:
        if not (root / "factory.yaml").is_file():
            raise ValueError("The directory has no factory.yaml")
        if any((parent / ".git").exists() for parent in (root, *root.parents)):
            names = (
                subprocess.check_output(
                    ["git", "-C", str(root), "ls-files", "-z", "--", "."]
                )
                .decode()
                .split("\0")
            )
            paths = [root / name for name in names if name]
        else:
            paths = sorted(root.rglob("*"))
        files = []
        hashes = {}
        for path in paths:
            relative = path.relative_to(root)
            if any(part in IGNORED for part in relative.parts):
                continue
            if any(p.is_symlink() for p in (path, *path.parents)):
                raise ValueError(f"Refusing symlink: {relative}")
            if path.is_file():
                files.append(
                    {"path": relative.as_posix(), "content": path.read_text("utf-8")}
                )
                hashes[relative.as_posix()] = fingerprint(path)
        source_hash = sha(json.dumps(hashes, sort_keys=True).encode())
        server = (
            os.environ.get("WARP_SERVER_ROOT")
            or os.environ.get("WARP_SERVER_ROOT_URL")
            or "https://app.warp.dev"
        )
        request = urllib.request.Request(
            server.rstrip("/") + "/api/v1/factory-files/validate",
            data=json.dumps({"files": files}).encode(),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
        if not isinstance(result.get("diagnostics"), list) or "valid" not in result:
            raise ValueError("Malformed server validation response")
        result["source_sha256"] = source_hash
        result["source_files"] = len(files)
        print(json.dumps(result, indent=2))
        print(
            "Validated with the warp-server parser for "
            f"{result['schema_version']}; state-dependent apply checks were not run.",
            file=sys.stderr,
        )
        return 0 if result["valid"] and not result["diagnostics"] else 1
    except (
        OSError,
        ValueError,
        KeyError,
        urllib.error.URLError,
        subprocess.CalledProcessError,
    ) as error:
        parser.exit(2, f"The tree was NOT validated: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
