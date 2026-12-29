---
title: Radeon 780M, read this first
gpus: [radeon-780m]
tested: ["RADV Mesa 25.2.7", "RADV Mesa 26.3.3"]
date: 2026-12-29
status: recheck
recheck: Kernel results are from Mesa 25.2.7. Only peak rates and latencies were measured on 26.3.3.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/COOPMAT-SHAPES.md#L43-L63
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/DISPATCH.md#L89-L100
  - https://github.com/maurossi/mesa/blob/0820c91794d958be8e69d954f15dba73e61ef183/src/amd/vulkan/radv_shader.c#L1602-L1624
  - sources/measurements/780m-vulkaninfo.md
  - sources/measurements/780m-e2e-prefill.md
  - sources/measurements/780m-fused-attention.md
---

# Radeon 780M, read this first

RDNA3 integrated GPU (`gfx1103`). It shares system memory with the CPU.

## What the driver offers

| Property | Value |
|---|---|
| Matrix shape, all types | 16x16x16, subgroup scope |
| Matrix types | fp16 x fp16 to fp16 or fp32; int8 x int8 to int32 |
| Saturating accumulation | int8 with a signed 32-bit result only |
| Subgroup size | 64 by default; 32 or 64 can be required |
| Shared memory per workgroup | 65536 bytes at most |
| Invocations per workgroup | 1024 at most |

Query these again on the driver you target. They were read on Mesa 25.2.7.

## How the hardware shapes a kernel

- Matrix instructions run on the same SIMD as other vector instructions, so their times
  add up. Work moved out of the matrix loop is saved; it is not hidden behind the matrix unit.
- A SIMD holds 1024 vector registers per lane in wave32, and a compute unit (2 SIMDs) holds
  64 KiB of shared memory. Both limit how many workgroups run at once. Since Mesa 25.3.0 a
  workgroup that uses shared memory stays on one compute unit; before, it could use a pair
  ([occupancy](../lessons/occupancy.md)).
- Peak rates are not kept here. Take them from igpu-roofline for your driver version. The
  compiler changes them: fp16 to fp32 matrices peak at 14.8 TFLOP/s on Mesa 25.2.7 and
  16.1 on 26.3.3 ([source](https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/METHODOLOGY.md#L294-L300)).

## Defaults for a new kernel

| Decision | Start with | Details |
|---|---|---|
| Accumulator for fp16 matrices | fp32 | [accumulator-type](../lessons/accumulator-type.md) |
| Shared memory per workgroup | up to 32 KiB lets two workgroups run per compute unit, more than that one. The limit of 42 KiB held before Mesa 25.3.0 | [occupancy](../lessons/occupancy.md) |
| Matrix multiplies per loaded tile | 8 | [operand-reuse](../lessons/operand-reuse.md) |
| Layout of B in shared memory | rows of K, as is | [b-operand-layout](../lessons/b-operand-layout.md) |
| int8 matrix or int8 dot product | expect a small gain from matrices | [int8-matrix-or-dot](../lessons/int8-matrix-or-dot.md) |
| Attention | one fused kernel | [fused-attention](../lessons/fused-attention.md) |
| Separate attention kernels | skip the masked half | [masked-attention](../lessons/masked-attention.md) |

Best general 4w linear kernel: 128x128 output tile, 32 of K per step, 4x2 subgroups of 32,
fp32 accumulator. On Mesa 25.2.7 it ran at 9.7 to 10.8 TFLOP/s with 3D-texture input.

Best general 8da4w linear kernel: 128x64 output tile, 32 of K per step, 4x2 subgroups of 32. Each
group of weights sums in int32, then adds to an fp32 total. Averaged over a model it ran at 9.641
to 9.954 TOP/s.

Prefill of 2048 tokens to beat, in tokens/s, Mesa 25.2.7. The first row of each scheme is from
2026-09-28, the second from 2026-10-09 with the fused attention kernel and linear tiles chosen for
each layer shape:

| | Llama 1B | 3B | 8B |
|---|---:|---:|---:|
| 4w, upstream kernels | 1211.83 | 425.073 | 198.008 |
| 4w, our best | 3835.21 | 1457.65 | 639.00 |
| 8da4w, upstream kernels | 1635.78 | 564.654 | 282.055 |
| 8da4w, our best | 3757.80 | 1414.36 | 628.41 |

To find what limits a kernel, read [finding-the-bottleneck](../lessons/finding-the-bottleneck.md).
Before you use bfloat16, convert a matrix between uses or change the Mesa version, read
[upstream-rdna3-changes](../lessons/upstream-rdna3-changes.md).

## Before you submit

Read every page in `traps/`. Each is a mistake that passed our tests:
[missing barrier](../traps/shared-memory-race.md),
[partial subgroups](../traps/partial-subgroups.md),
[too much shared memory](../traps/shared-memory-over-limit.md),
[unaligned lengths](../traps/unaligned-lengths.md),
[fp16 sums at large K](../traps/fp16-sum-error.md).

## Not known

- Whether subgroup 32 or 64 is better for matrix kernels. The linear kernels use 32 and the
  separate attention kernels use 64, but no test changed only this.
- How the tuned kernels run on Mesa 26.x.
