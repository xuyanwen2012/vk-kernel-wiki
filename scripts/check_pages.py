#!/usr/bin/env python3
"""Check the pages under chips/, lessons/ and traps/, or list those to recheck.

    python3 scripts/check_pages.py
    python3 scripts/check_pages.py --gpu radeon-780m --driver "RADV Mesa 26.3.3"

The first form checks the header, length, sources and links of every page.
The second lists the pages for a GPU that need another look on a driver:
those not tested on it and those marked `recheck`. A `rule` holds on every driver.
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

from _wiki_root import resolve_wiki_root
from _yaml_compat import yaml

DIRS = ("chips", "lessons", "traps")
FIELDS = ("title", "gpus", "tested", "date", "status", "recheck", "sources")
STATUSES = ("current", "recheck", "rule", "withdrawn")
MAX_LINES = 150
LINK = re.compile(r"\]\(([^)\s]+)\)")
PINNED = re.compile(r"https://github\.com/[^/]+/[^/]+/(blob/[0-9a-f]{40}/|pull/\d+)")


def read(path: Path) -> tuple[dict, str]:
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError("no header between two --- lines")
    header = yaml.safe_load(parts[1])
    if not isinstance(header, dict):
        raise ValueError("the header is not a list of fields")
    return header, parts[2]


def device_names(tree: object) -> set[str]:
    """Every node name in data/architectures.yaml, whatever its level."""
    names: set[str] = set()
    if isinstance(tree, dict):
        for key, value in tree.items():
            names.add(str(key))
            names |= device_names(value)
    elif isinstance(tree, list):
        for item in tree:
            names |= device_names(item)
    elif isinstance(tree, str):
        names.add(tree)
    return names


def errors(path: Path, root: Path, gpus: set[str]) -> list[str]:
    try:
        header, body = read(path)
    except (ValueError, yaml.YAMLError) as error:
        return [str(error)]
    found = [f"missing field: {name}" for name in FIELDS if not header.get(name)]
    found += [f"unknown field: {name}" for name in header if name not in FIELDS]
    for name in ("gpus", "tested", "sources"):
        if not isinstance(header.get(name, []), list):
            return found + [f"{name} must be a list"]
    if header.get("status") not in STATUSES:
        found.append(f"status must be one of {', '.join(STATUSES)}")
    try:
        datetime.date.fromisoformat(str(header.get("date")))
    except ValueError:
        found.append("date must look like 2026-12-28")
    found += [f"unknown GPU: {gpu}" for gpu in header.get("gpus") or []
              if gpu != "all" and gpu not in gpus]
    lines = len(path.read_text(encoding="utf-8").splitlines())
    if lines > MAX_LINES:
        found.append(f"{lines} lines, at most {MAX_LINES} are allowed")
    for source in header.get("sources") or []:
        if source.startswith("https://"):
            if source.startswith("https://github.com/") and not PINNED.match(source):
                found.append(f"source must name a commit or a pull request: {source}")
        elif not (root / source).is_file():
            found.append(f"source does not exist: {source}")
    for link in LINK.findall(body):
        if not link.startswith(("https://", "#")):
            if not (path.parent / link.split("#")[0]).is_file():
                found.append(f"link does not exist: {link}")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gpu", help="list the pages to recheck for this GPU")
    parser.add_argument("--driver", help='the driver to recheck for, e.g. "RADV Mesa 26.3.3"')
    args = parser.parse_args()
    if bool(args.gpu) != bool(args.driver):
        parser.error("--gpu and --driver go together")

    root = resolve_wiki_root()
    pages = sorted(page for name in DIRS for page in (root / name).glob("*.md"))
    tree = yaml.safe_load((root / "data" / "architectures.yaml").read_text(encoding="utf-8"))
    gpus = device_names(tree)

    failed = 0
    for page in pages:
        for error in errors(page, root, gpus):
            print(f"{page.relative_to(root)}: {error}", file=sys.stderr)
            failed += 1
    if failed:
        return 1
    if not args.gpu:
        print(f"{len(pages)} pages are fine")
        return 0

    if args.gpu not in gpus:
        parser.error(f"unknown GPU: {args.gpu}")
    for page in pages:
        header, _ = read(page)
        if header["status"] in ("rule", "withdrawn") or not {args.gpu, "all"} & set(header["gpus"]):
            continue
        if args.driver not in header["tested"]:
            reason = "not tested on this driver"
        elif header["status"] == "recheck":
            reason = "marked for a recheck"
        else:
            continue
        print(f"{page.relative_to(root)}: {reason}. {header['recheck']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
