---
title: Shared memory above the driver's limit
gpus: [all]
tested: ["AMDVLK 2025.Q2.1"]
date: 2026-10-08
status: rule
recheck: Read maxComputeSharedMemorySize on every target driver.
sources:
  - sources/docs/vvl-subgroup-size-and-shared-memory-checks.md
  - sources/docs/vk-spec-limits-compute-subgroup-coopmat.md
  - sources/measurements/7900xtx-fused-attention.md
---

# Shared memory above the driver's limit

**Add up all `shared` arrays of each variant and compare the sum with
`maxComputeSharedMemorySize` of the driver, not of the GPU model.**

**What happened.** On an RX 7900 XTX, AMDVLK reports 32768 bytes. Kernels sized on other
drivers used 40960 to 61440 bytes. The driver accepted them and every test passed.

**Why it matters.** It breaks a rule of the specification, so a later driver may reject the
pipeline or give wrong results.

**How to find it.** The validation layer reports `VUID-RuntimeSpirv-Workgroup-06530`. Without
it, sum the arrays by hand after the specialization constants are set.
