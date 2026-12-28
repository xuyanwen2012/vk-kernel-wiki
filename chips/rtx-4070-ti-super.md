---
title: RTX 4070 Ti SUPER (Ada), read this first
gpus: [rtx-4070-ti-super]
tested: ["NVIDIA 615.71.09"]
date: 2026-10-09
status: current
recheck: Time the linear kernels again on a new driver; small shader changes moved the compiler a lot.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/reports/wmma-shape-atlas.html
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/MATRIX-ACCELERATION.md#L62-L79
  - sources/measurements/4070ti-fused-port.md
---

# RTX 4070 Ti SUPER (Ada), read this first

Discrete GPU. No machine code is available through Vulkan, so nothing here is checked
against instructions.

## What the driver offers

| Property | Value |
|---|---|
| Matrix shapes M x N x K, fp16 | 16x16x16, 16x8x16, 16x8x8 |
| Matrix shapes M x N x K, int8 | 16x16x32, 16x8x32 |
| Matrix types | fp16 to fp16 or fp32; int8 to int32, both signed or both unsigned; bfloat16 and fp8 (not measured) |
| Flexible shapes | with `VK_NV_cooperative_matrix2`; our kernels do not use it |
| Subgroup size | 32 only |
| Shared memory per workgroup | 49152 bytes at most |
| Invocations per workgroup | 1024 at most |

## How the hardware shapes a kernel

- The matrix unit is separate and fast: 4.1 times the vector unit at fp16, 4.7 times at int8.
  The aim is to keep it busy while the next operands are staged.
- int8 multiplies take half the time of fp16 ones for the same bytes, so int8 kernels need
  more work per step: see [work-per-step](../lessons/work-per-step.md).
- Loading matrices from shared memory is not the limit at int8, at any reuse. Writing them there is.
- fp16 to fp32 matrices run at half the rate of fp16 to fp16.

## Defaults for a new kernel

| Decision | Start with | Details |
|---|---|---|
| Accumulator for fp16 matrices | fp16 for 128 of K, then add to an fp32 total | [accumulator-type](../lessons/accumulator-type.md) |
| K per step | 16 for 4w, 64 for 8da4w | [work-per-step](../lessons/work-per-step.md) |
| Staging int8 operands | raw `uvec4` copies, not `coopMatStore` | [operand-staging](../lessons/operand-staging.md) |
| int8 matrix or int8 dot product | matrix | [int8-matrix-or-dot](../lessons/int8-matrix-or-dot.md) |
| Attention | one fused kernel | [fused-attention](../lessons/fused-attention.md) |

Best known 4w tiles, with grouped accumulation and 4x2 subgroups of 32 unless noted:

| Weights and inputs in | Large shapes | Otherwise |
|---|---|---|
| 3D texture | 256x128 if M divides by 256 and N > 512 | 128x128, 2x4 subgroups |
| buffer | 128x256 if N divides by 256 and N > 512 | 128x128 |

## Profiling

- Use `nsys` GPU metrics. "Tensor Active" matched the share of the matrix peak.
- Do not read clocks inside the shader: it doubled the kernel time.
- See [finding-the-bottleneck](../lessons/finding-the-bottleneck.md).

## Before you submit

Read every page in `traps/`. [fp16 sums at large K](../traps/fp16-sum-error.md) and
[unaligned lengths](../traps/unaligned-lengths.md) were both found on this card.

## Not known

- Other Ada cards. The tiles were chosen on this one.
- What the driver generates. Replacing vector indexing with selects made one kernel 1.11x
  faster with buffers and 0.65x with textures.
