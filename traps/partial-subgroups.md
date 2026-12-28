---
title: Matrix shaders need full subgroups
gpus: [all]
tested: ["RADV Mesa 25.2.7", "RADV Mesa 26.2.3", "ANV Mesa 26.2.3", "NVIDIA 615.71.09", "NVIDIA 595.78"]
date: 2026-10-10
status: rule
recheck: Not needed. The rule comes from the Vulkan specification.
sources:
  - sources/measurements/b580-fused-port.md
  - sources/docs/vvl-cooperative-matrix-checks.md
  - sources/docs/vk-spec-spirvenv-cooperative-matrix-subgroups.md
  - sources/docs/vk-spec-pipeline-shader-stage-subgroup-flags.md
---

# Matrix shaders need full subgroups

**A pipeline whose shader uses cooperative matrices must set
`VK_PIPELINE_SHADER_STAGE_CREATE_REQUIRE_FULL_SUBGROUPS_BIT`, or the module must be SPIR-V
1.6 or newer.**

**Why tests miss it.** None of our pipelines did this, and all of them passed on five drivers.
The drivers were permissive; nothing guarantees it.

**How to find it.** Run once with the validation layer. It reports
`VUID-RuntimeSpirv-OpTypeCooperativeMatrixKHR-10770`.

**A check in the shader does not replace the flag.** Comparing `gl_SubgroupSize` and
`gl_NumSubgroups` does not make the pipeline valid. It has a second problem: our kernels
wrote NaN when the check failed, and a test that counts mismatches does not see NaN. Test
for finite output separately.

If you also require a subgroup size, the workgroup size in X must be a multiple of it.
