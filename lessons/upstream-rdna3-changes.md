---
title: Driver and llama.cpp changes that matter on RDNA3
gpus: [radeon-780m]
tested: ["none: read from upstream changes, not measured here"]
date: 2026-12-28
status: recheck
recheck: On a new Mesa, find which of these changes it contains and add new ones.
sources:
  - https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/35713
  - https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/34768
  - https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/39456
  - https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/36328
  - https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/41653
  - https://github.com/ggml-org/llama.cpp/pull/18749
  - https://github.com/ggml-org/llama.cpp/pull/18763
  - https://github.com/ggml-org/llama.cpp/pull/27952
  - data/release-membership.yaml
---

# Driver and llama.cpp changes that matter on RDNA3

**Check the Mesa version before you use a matrix feature or repeat an old timing.**
GFX11 is the driver's name for RDNA3.

| Mesa change | Date | In 25.2.7 | What to do |
|---|---|---|---|
| Fixed the conversion of a matrix from use B to use Accumulator on GFX11. The conformance tests did not cover it. | 2025-06-24 | yes | Avoid this conversion on older versions, and test its result |
| Added `VK_KHR_shader_bfloat16`, but not on GFX11, "precision issues" | 2025-04-30 | yes | Do not plan for bfloat16 on this GPU |
| A `RADV_PERFTEST` flag exposes bfloat16 matrices on GFX11. They fail the conformance tests for precision. | 2026-01-22 | no | Experiments only |
| Better instruction delays around matrix multiplies, to avoid stalls | 2025-07-23 | no | Time matrix kernels again on a newer Mesa |
| Vector loads for transposed matrix loads | 2026-05-18 | no | Time matrix loads from buffers again |

| llama.cpp change | Date | What it tells you |
|---|---|---|
| Larger matrix-multiply tiles for AMD GPUs with cooperative matrices | 2026-01-11 | Prompt processing of an 8B model rose by 36% to 76% at 512 tokens on a Radeon 8060S |
| The larger tiles were turned off on AMD's proprietary driver | 2026-01-11 | Tune for each driver, not only for each GPU |
| An int8 matrix path for quantized weights on RDNA3 and RDNA4 | 2026-08-29 | Prompt processing on the Radeon 8060S improved "significantly". Before it, weights were unpacked to fp16 |

The Radeon 8060S is RDNA3.5, not the 780M. Do not carry its numbers over.
The int8 result does not contradict [int8-matrix-or-dot](int8-matrix-or-dot.md): the matrix
units are not faster at int8 on the 780M, but the code around them can still get shorter.
