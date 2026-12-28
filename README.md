# vk-kernel-wiki

A structured knowledge base about optimizing Vulkan GLSL compute-shader kernels for ML inference (cooperative-matrix quantized linear, scaled dot-product attention) across GPU vendors, packaged as a Claude Code skill. The repository root is the skill directory.

> **Start at [`chips/`](chips/) if you design kernels.** `lessons/` holds one design decision per page and `traps/` holds mistakes that pass tests. The older pages under `wiki/` are being rewritten into these. Pages removed so far are at the tag `v1`. Run `python3 scripts/repo_status.py` for page counts.

## Install as a Claude Code Skill

Place a clone or copy of this repository at `~/.claude/skills/vk-kernel-wiki`. `SKILL.md` lives at the root, so the skill registers itself, and the scripts resolve the wiki root to their own repository. No environment variable and no Python package is required: the scripts prefer a host PyYAML installation and fall back to the bundled pure-Python loader, including under `python3 -S` and offline.

Smoke test:

```bash
cd ~/.claude/skills/vk-kernel-wiki
python3 scripts/repo_status.py
python3 scripts/query.py --architecture rdna3 --compact
```


Optional override to point the scripts at another wiki root (a directory containing `data/tags.yaml`):

```bash
export VK_KERNEL_WIKI_ROOT=/path/to/another/root
```

## What's Here

- Page schemas for six wiki page types and four source page types, including first-party measurement pages ([`data/schemas.yaml`](data/schemas.yaml)).
- A controlled vocabulary ([`data/tags.yaml`](data/tags.yaml)) and alias map ([`data/aliases.yaml`](data/aliases.yaml)).
- A data-driven architecture tree of vendors, generations and devices ([`data/architectures.yaml`](data/architectures.yaml)).
- A version-claim registry ([`data/version-claims.yaml`](data/version-claims.yaml)) with one claim: the 780M pages were measured on RADV Mesa 25.2.7, and 23 later cooperative-matrix merge requests are not in that release ([`data/release-membership.yaml`](data/release-membership.yaml)).
- Ten reference bundles of complete upstream kernel files pinned to a commit ([`artifacts/kernels/`](artifacts/README.md)): llama.cpp matmul and flash attention shaders, ncnn cooperative-matrix shaders, Mesa's RADV cooperative-matrix lowering, MNN's cooperative-matrix Conv1x1, low-bit GEMV / GEMM and attention shaders with its optimization notes, NVIDIA's cooperative-matrix benchmark, and Qualcomm's Adreno cooperative-matrix sample.
- Query, validation and index-generation scripts.
- 28 first-party knowledge pages: 12 measurement source pages (6 for the AMD Radeon 780M on RADV Mesa 25.2.7; 1 fused-attention page each for the Radeon RX 7600, Radeon RX 7900 XTX, Arc B580, Arc Pro B70, RTX 4070 Ti SUPER and Jetson Orin Nano) and 16 wiki pages (2 hardware, 6 technique, 4 pattern, 3 kernel, 1 migration). Hardware and kernel pages exist only for the 780M. See [`index.md`](index.md).
- The upstream pull requests that a page cites, with their patches saved under `artifacts/`. See [`queries/by-repo.md`](queries/by-repo.md).
- The specification and vendor documents that a page cites, as verbatim excerpts with locators.

## Query Tools

All tools run from the repository root.

| Tool | Purpose |
|---|---|
| `scripts/query.py` | Unified search across source and wiki pages (keywords, filters, alias-aware, architecture-tree aware) |
| `scripts/get_page.py` | Fetch a page by `id` or path; `--follow-sources` appends excerpts of cited sources |
| `scripts/grep_wiki.py` | Regex text search across wiki and source files |

```bash
python3 scripts/query.py "cooperative matrix quantized linear" --limit 5
python3 scripts/query.py --tag coopmat --type hardware --compact     # alias of cooperative-matrix
python3 scripts/query.py --architecture 780M --type measurement      # alias of radeon-780m
python3 scripts/get_page.py <page-id> --follow-sources
python3 scripts/grep_wiki.py "coopMatMulAdd" --only wiki
```

Architecture filters follow the tree: asking for a node returns pages tagged with that node or any of its descendants, and never pages tagged only with an ancestor. `query.py` reports on stderr how many ancestor-only pages were left out.

## Companion Docs

- [`SKILL.md`](SKILL.md): skill entry point. When to engage, how to query, output contract.
- [`CLAUDE.md`](CLAUDE.md): schema and authoring rules for agents editing this repository.
- [`references/schema.md`](references/schema.md): frontmatter schema with one synthetic example per page type.
- [`references/examples.md`](references/examples.md): worked query patterns.
- [`references/authoring.md`](references/authoring.md): how to add a measurement source page and a wiki page that cites it.
- [`index.md`](index.md): curated top-level navigation.
- [`NOTICE.md`](NOTICE.md): attribution and third-party licenses.

## Architecture

Three layers:

1. **`sources/`**: raw evidence. First-party measurements, upstream PRs, docs and blogs. Bodies hold verbatim excerpts and locators only, never model-written summaries.
2. **`wiki/`**: synthesized knowledge pages, cross-referenced by `id`, each citing source pages.
3. **`queries/`**: generated cross-reference indices, committed to the repository. Do not edit by hand; regenerate with `scripts/generate-indices.py` after every content change.

Rules that shape the content:

- Every number is traceable to a source page through an exact locator.
- Every measurement carries the exact device, the driver name and version, and the date.
- First-party measurements are the most trusted source type and are one of the two ways a wiki page can reach `verified` confidence.
- No architecture is "primary". Every claim is scoped by nodes of the architecture tree.

## Maintenance Tooling

| Script | Purpose |
|---|---|
| `scripts/validate.py` | Validate frontmatter against the schemas, vocabulary, architecture tree, cross-references and version-claim registry |
| `scripts/generate-indices.py` | Regenerate `queries/*.md` from frontmatter |
| `scripts/repo_status.py` | Print corpus counts |
| `scripts/check_external_locators.py` | Check, against a local checkout, that every `raw_data` file cited in another git repository exists at its cited commit |
| `scripts/verify_verbatim.py` | Check offline that every artifact bundle matches its recorded sha256 and is named by a page |
| `scripts/check_pages.py` | Check `chips/`, `lessons/` and `traps/`, or list the pages to recheck on a driver |

```bash
python3 scripts/validate.py
python3 scripts/generate-indices.py
python3 scripts/repo_status.py
```

## Scope Rules

- **Kernel-only.** Compute-shader kernel optimization; no model export, graph partitioning or runtime scheduling topics.
- **Vulkan GLSL only.** No CUDA-specific content.
- **English only.**
- **Public-safe.** No internal codenames, device serial numbers or internal hostnames in any file.

## Repository Layout

```
vk-kernel-wiki/
├── SKILL.md                    # Skill entry point
├── README.md                   # This file
├── CLAUDE.md                   # Schema and authoring rules
├── index.md                    # Curated top-level navigation
├── NOTICE.md                   # Attribution and third-party licenses
├── LICENSE                     # MIT license of this repository's own content
│
├── chips/                      # One page per GPU: read first
├── lessons/                    # One design decision per page
├── traps/                      # Mistakes that pass tests
│
├── data/
│   ├── schemas.yaml            # Required and optional fields per page type
│   ├── tags.yaml               # Controlled vocabulary
│   ├── aliases.yaml            # Canonical term -> search spellings
│   ├── architectures.yaml      # Vendor / generation / device tree
│   ├── version-claims.yaml     # Version-sensitive claim registry
│   └── release-membership.yaml # Which Mesa changes a release contains
│
├── artifacts/prs/<slug>/       # Upstream shader patches, PROVENANCE.yaml per PR, upstream LICENSE
│
├── scripts/
│   ├── query.py                # Unified search
│   ├── get_page.py             # Page fetcher
│   ├── grep_wiki.py            # Regex search
│   ├── validate.py             # Validator
│   ├── generate-indices.py     # Query-index generator
│   ├── repo_status.py          # Corpus counts
│   ├── check_pages.py          # Checks chips/, lessons/ and traps/
│   ├── check_external_locators.py  # External raw_data locator check
│   ├── verify_verbatim.py      # Artifact integrity check
│   ├── pr_artifacts.py         # Artifact bundle format
│   ├── arch_policy.py          # Architecture-tree queries and alias resolution
│   ├── _wiki_root.py           # Shared root resolver (VK_KERNEL_WIKI_ROOT)
│   ├── _yaml_compat.py         # Host PyYAML or bundled fallback
│   └── _vendor/                # Bundled PyYAML (do not edit)
│
├── references/
│   ├── schema.md
│   ├── examples.md
│   └── authoring.md
│
├── sources/                    # Layer 1: raw evidence
│   ├── measurements/           # 12 pages (6 Radeon 780M, 1 each for six other devices)
│   ├── prs/                    # Pull requests that a page cites
│   ├── docs/                   # Documents that a page cites
│   └── blogs/                  # Empty
│
├── wiki/                       # Layer 2: synthesized knowledge
│   ├── hardware/               # 2 pages
│   ├── techniques/             # 6 pages
│   ├── patterns/               # 4 pages
│   ├── kernels/                # 3 pages
│   ├── languages/              # 1 page
│   └── migration/              # 1 page
│
├── queries/                    # Layer 3: generated indices
├── tests/                      # Tests and synthetic fixtures
└── third_party/                # Upstream license and revision (do not edit)
```

## Attribution and License

The structure and scripts are derived from KernelWiki (MIT, mit-han-lab). This repository's own content is distributed under the MIT license ([`LICENSE`](LICENSE)). Upstream pull-request excerpts and shader patches keep their upstream license. See [`NOTICE.md`](NOTICE.md).
