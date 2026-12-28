#!/usr/bin/env python3
"""Check that every pull-request artifact bundle is intact and verbatim.

Each bundle under `artifacts/prs/` has its PROVENANCE.yaml,
its upstream licence text, and patch text whose sha256 matches the recorded
one; every `artifact_dir` named by a source-pr page exists, and every bundle
is named by a page.

Every bundle of complete kernel files under `artifacts/kernels/` is checked
the same way (PROVENANCE.yaml, licence text, sha256 per file).

Exit 0 when everything checks out, 1 otherwise.

Usage:
    verify_verbatim.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_artifacts  # noqa: E402
from _yaml_compat import yaml  # noqa: E402
from _wiki_root import WIKI_ROOT  # noqa: E402


def page_artifact_dirs() -> dict:
    out = {}
    root = WIKI_ROOT / "sources" / "prs"
    for page in sorted(root.rglob("*.md")) if root.is_dir() else []:
        match = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n", page.read_text(encoding="utf-8"), re.DOTALL)
        fm = (yaml.safe_load(match.group(1)) or {}) if match else {}
        if isinstance(fm, dict) and fm.get("artifact_dir"):
            out[str(fm["artifact_dir"])] = page.relative_to(WIKI_ROOT).as_posix()
    return out


def main() -> int:
    base = WIKI_ROOT / pr_artifacts.ARTIFACTS_ROOT
    bundles = sorted(
        p.parent.relative_to(WIKI_ROOT).as_posix() for p in base.glob(f"*/PR-*/{pr_artifacts.PROVENANCE_NAME}")
    ) if base.is_dir() else []
    bundles += sorted(
        p.relative_to(WIKI_ROOT).as_posix() for p in (base.glob("*/PR-*") if base.is_dir() else [])
        if p.is_dir() and p.relative_to(WIKI_ROOT).as_posix() not in bundles
    )
    named = page_artifact_dirs()
    errors = []
    for rel in bundles:
        errors.extend(pr_artifacts.bundle_errors(rel))
        if rel not in named:
            errors.append(f"{rel}: no source-pr page names this bundle in artifact_dir")
    for rel, page in named.items():
        if rel not in bundles:
            errors.append(f"{page}: artifact_dir '{rel}' does not exist")
    kernels_base = WIKI_ROOT / pr_artifacts.KERNELS_ROOT
    kernel_bundles = sorted(
        p.relative_to(WIKI_ROOT).as_posix() for p in kernels_base.iterdir() if p.is_dir()
    ) if kernels_base.is_dir() else []
    for rel in kernel_bundles:
        errors.extend(pr_artifacts.kernel_bundle_errors(rel))
    for line in errors:
        print(f"ERROR: {line}")
    kernels = f", {len(kernel_bundles)} kernel bundle(s)" if kernel_bundles else ""
    print(f"Verified {len(bundles)} artifact bundle(s){kernels}: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
