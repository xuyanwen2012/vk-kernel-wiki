---
title: Jetson Orin Nano, read this first
gpus: [jetson-orin]
tested: ["NVIDIA 595.78"]
date: 2026-10-09
status: current
recheck: Time the linear and attention kernels again on a new driver, or in another power mode.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/reports/wmma-shape-atlas.html
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/MATRIX-ACCELERATION.md#L62-L79
  - sources/measurements/orin-fused-port.md
---

# Jetson Orin Nano, read this first

Integrated GPU that shares memory with the CPU. Everything here was measured on one Orin Nano
8 GB with 8 SMs, in its 15 W mode, where the GPU runs at 612 MHz at most. No machine code is
available through Vulkan, so nothing is checked against instructions.

## What the driver offers

| Property | Value |
|---|---|
| Matrix shapes M x N x K, fp16 | 16x16x16, 16x8x16, 16x8x8 |
| Matrix shapes M x N x K, int8 | 16x16x32, 16x8x32 |
| Matrix types | fp16 to fp16 or fp32; int8 to int32, both signed or both unsigned; bfloat16 (not measured) |
| Flexible shapes | with `VK_NV_cooperative_matrix2`; our kernels do not use it |
| Subgroup size | our kernels require 32 |
| Shared memory per workgroup | 48 KiB at most |

## How the hardware shapes a kernel

- The matrix unit is separate and fast: 5.5 times the vector unit at fp16, 9.3 times at int8.
  Always use it.
- **fp32 accumulators cost nothing at the peak.** This differs from GeForce Ada, where they run
  at half the rate. They can still cost registers.
- int8 kernels are limited by staging. The first 8da4w kernel, tuned on Ada, kept the matrix
  unit busy 9.86% of the time; the tuned one 20.85%, about 22.5 to 24.9% of the int8 peak. Room
  is left.
- For peak rates, see [the study](https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L55-L85).

## Defaults for a new kernel

| Decision | Start with | Details |
|---|---|---|
| Accumulator for fp16 matrices | fp16 up to K = 8192, fp32 above | [accumulator-type](../lessons/accumulator-type.md) |
| K per step | 16 for 4w, 32 for 4w with fp32, 64 for 8da4w | [work-per-step](../lessons/work-per-step.md) |
| Staging int8 operands | raw 16-byte copies of A, paired fetches of B, output in the space of A | [operand-staging](../lessons/operand-staging.md) |
| Tile | choose by the real prompt length | [short-prompts](../lessons/short-prompts.md) |
| Attention | one fused kernel, with K and V copied into tiles first | [fused-attention](../lessons/fused-attention.md) |

Best known linear tiles, 3D textures for activations, weight groups of 128:

| Kernel | When | Rows x columns | Subgroups of 32 |
|---|---|---|---|
| 4w | long prompts, aligned, K up to 8192 | 256x128 | 2x2 |
| 4w | 256 rows and N not a multiple of 2048 | 128x128 | 2x2 |
| 4w | K above 8192 | fp32; the source does not state the tile | 4x2 |
| 8da4w | aligned | the largest tile of the screen; the source does not state it | 4x4 |

These won a small screen of ten 4w and eight 8da4w variants. They are not proven optimal.

Against the kernels tuned on Ada, prefill of the 1B and 3B models gained 1.43x to 1.79x in
8da4w and 1.01x to 1.05x in 4w.

## Measuring on this board

- Record the power mode and the GPU clock. These numbers hold for 15 W only.
- Keep the model in memory. Swapping spoils a timing, and the 8B models have little room.
- Read the matrix shapes and register counts with the group size of the real model: an
  inspection with another group size gave the wrong register count.
- `Tensor Active` in Nsight is the counter to watch. `SM Active` was near 100% for both
  first kernels, although one kept the matrix unit busy for 55.4% and the other for 9.86%. See [finding-the-bottleneck](../lessons/finding-the-bottleneck.md).

## Before you submit

Read every page in `traps/`. [fp16 sums at large K](../traps/fp16-sum-error.md) made the first
4w kernel wrong on the 8B model.

## Not known

- Other Orin modules, and the higher power modes.
- Whether memory bandwidth limits these kernels. No DRAM counter was captured.
- Whole-model speed of the linear kernels at 8B. Only its layers were timed on their own.
