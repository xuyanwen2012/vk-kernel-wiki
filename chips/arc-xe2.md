---
title: Arc B580 and Arc Pro B70 (Xe2), read this first
gpus: [arc-b580, arc-pro-b70]
tested: ["ANV Mesa 26.2.3"]
date: 2026-10-09
status: current
recheck: Read subgroup width and spills of the linear kernels from the current Mesa; the compiler decides both.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/reports/wmma-shape-atlas.html
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/MATRIX-ACCELERATION.md#L62-L79
  - sources/measurements/b580-fused-port.md
  - sources/measurements/b70-fused-port.md
---

# Arc B580 and Arc Pro B70 (Xe2), read this first

Two discrete Battlemage GPUs. The best kernels were the same on both, but time each one: some
gains on one card were small on the other.

## What the driver offers

| Property | Value |
|---|---|
| Matrix shape M x N x K | fp16: 8x16x16. int8: 8x16x32. Subgroup scope |
| Matrix types | fp16 to fp16 or fp32; int8 to int32, both signed or both unsigned; bfloat16 (not measured) |
| Subgroup size | 8, 16 or 32. Require 16 |
| Shared memory per workgroup | 49152 bytes at most |
| Registers per thread | 128. Vulkan has no way to ask for 256 |

## How the hardware shapes a kernel

- The matrix unit is far faster than the vector unit: 4 times at fp16, 7 times at int8. So
  int8 matrix kernels are worth writing here.
- The kernels wait for operands from shared memory, not for the matrix unit. Compare a
  kernel with the [rate for its own reuse](../lessons/operand-reuse.md), not with the peak.
- Registers run out early. Read the spill count before timing anything.

## Defaults for a new kernel

| Decision | Start with | Details |
|---|---|---|
| Subgroup size | 16 | [subgroup-width](../lessons/subgroup-width.md) |
| Accumulator for fp16 matrices | fp16 | [accumulator-type](../lessons/accumulator-type.md) |
| Matrix multiplies per loaded tile | 8 for 4w, 4 for 8da4w; more spills | [operand-reuse](../lessons/operand-reuse.md) |
| Reading and staging operands | A with `imageLoad`, weights with `texelFetch` | [operand-staging](../lessons/operand-staging.md) |
| int8 matrix or int8 dot product | matrix | [int8-matrix-or-dot](../lessons/int8-matrix-or-dot.md) |
| Attention | one fused kernel, split over 4 or 8 subgroups | [fused-attention](../lessons/fused-attention.md), [split-over-subgroups](../lessons/split-over-subgroups.md) |

Best known linear kernels, all with subgroups of 16:

| Kernel | Output tile | K per step | Subgroups | B580 | B70 |
|---|---|---:|---|---|---|
| 4w, 3D texture | 128x128 | 16 | 4x4 | 33.8 to 47.1 TFLOP/s | 46.4 to 69.4 |
| 8da4w, 3D texture | 256x64 | 32 | 8 along M, 4 along N | 46.1 to 56.9 TOP/s | 79.3 to 93.2 |

## Before you submit

Read every page in `traps/`. The fused attention pipelines on Xe2 still lack the
[full-subgroups flag](../traps/partial-subgroups.md).

## Not known

- Integrated Xe2 GPUs and Xe3. Nothing here was measured on them.
- Whether bfloat16 matrices are as fast as fp16.
