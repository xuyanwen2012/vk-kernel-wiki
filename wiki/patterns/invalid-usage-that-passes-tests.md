---
id: pattern-invalid-usage-that-passes-tests
title: "Invalid Vulkan usage that passes every test: unsynchronised shared memory, missing full-subgroups flag, shared memory above the limit"
type: pattern
architectures: [radeon-780m, rx-7600, rx-7900-xtx, arc-b580, rtx-4070-ti-super, jetson-orin]
tags: [memory-model, control-barrier, full-subgroups, subgroup-size, required-subgroup-size, shared-memory-limit, cooperative-matrix, kernel-fusion, sdpa]
confidence: verified
symptoms:
  - all-gates-pass-on-one-driver
  - cross-lane-read-after-memory-barrier-only
  - coopmat-pipeline-without-full-subgroups-flag
  - validation-layer-vuid-10770
  - shared-memory-above-reported-limit
  - nan-output-not-counted-as-mismatch
  - wrong-output-or-hang-on-another-vendor
candidate_techniques: []
related: []
sources: [meas-780m-fused-attention, meas-rx7600-fused-attention, meas-7900xtx-fused-attention, meas-b580-fused-port, meas-4070ti-fused-port, meas-orin-fused-port, doc-vk-spec-memory-model, doc-glsl-spec-barrier-functions, doc-glsl-spec-spirv-barrier-mapping, doc-glsl-khr-shader-subgroup, doc-vk-spec-spirvenv-cooperative-matrix-subgroups, doc-vk-spec-shaders-compute-subgroups, doc-vk-spec-limits-compute-subgroup-coopmat, doc-vvl-cooperative-matrix-checks, doc-vvl-subgroup-size-and-shared-memory-checks, pr-llama-cpp-17356, pr-llama-cpp-17887, pr-llama-cpp-18831]
evidence_basis:
  - evidence_type: measurement
    source_id: meas-rx7600-fused-attention
    locator: "results/rx7600/sessions/m2a-sgbarrier/summary.csv, lines 2-8; STATUS.md, lines 69-79"
  - evidence_type: measurement
    source_id: meas-780m-fused-attention
    locator: "proposal.md, lines 766-787 and 825-833"
  - evidence_type: measurement
    source_id: meas-b580-fused-port
    locator: "proposal.md, lines 326-358"
  - evidence_type: official-doc
    source_id: doc-vk-spec-memory-model
    locator: "appendices/memorymodel.adoc, lines 1090-1104"
  - evidence_type: official-doc
    source_id: doc-vk-spec-spirvenv-cooperative-matrix-subgroups
    locator: "appendices/spirvenv.adoc, lines 1782-1790"
---

# Invalid usage that passes every test

This page moved. Each case now has its own short page:

- [A memory barrier alone does not order shared memory](../../traps/shared-memory-race.md)
- [Matrix shaders need full subgroups](../../traps/partial-subgroups.md)
- [Shared memory above the driver's limit](../../traps/shared-memory-over-limit.md)

Read all three before the first test of a new kernel. A test that passes shows that one driver
tolerated the shader, not that the shader is valid.
