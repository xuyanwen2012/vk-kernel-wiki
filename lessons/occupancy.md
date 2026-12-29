---
title: Shared memory and registers decide how many workgroups run at once
gpus: [radeon-780m]
tested: ["RADV Mesa 25.2.7"]
date: 2026-12-29
status: recheck
recheck: The kernel numbers are from before Mesa 25.3.0, which places workgroups with shared memory differently. Time both rows of the table again.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L54-L63
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L70
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L100-L104
  - https://github.com/maurossi/mesa/blob/0820c91794d958be8e69d954f15dba73e61ef183/docs/relnotes/25.3.0.rst#L4450
  - https://github.com/maurossi/mesa/blob/0820c91794d958be8e69d954f15dba73e61ef183/src/amd/vulkan/radv_shader.c#L1602-L1624
---

# Shared memory and registers decide how many workgroups run at once

**Compute the number of resident waves for every candidate before timing it. A few KiB of
shared memory or a few registers can remove a third of the waves.**

**Since Mesa 25.3.0 RADV keeps a workgroup that uses shared memory on one compute unit** (CU
mode: 2 SIMDs, 64 KiB). Without shared memory it still gets a pair of compute units (WGP mode:
4 SIMDs). Sources: [release notes](https://github.com/maurossi/mesa/blob/0820c91794d958be8e69d954f15dba73e61ef183/docs/relnotes/25.3.0.rst#L4450),
[driver](https://github.com/maurossi/mesa/blob/0820c91794d958be8e69d954f15dba73e61ef183/src/amd/vulkan/radv_shader.c#L1602-L1624).
So count per compute unit, for a workgroup of 256 invocations in subgroups of 32 (8 waves, 4 per SIMD):

- by shared memory: `floor(64 KiB / shared memory per workgroup)` workgroups;
- by registers: `floor(2 * waves per SIMD / 8)` workgroups, where a SIMD holds
  `floor(1024 / registers per wave)` waves, 16 at most;
- the smaller one counts.

More than 32 KiB of shared memory, or more than 128 registers, leaves one such workgroup per
compute unit, which is 4 waves per SIMD.

## Measured on Mesa 25.2.7, before that change

There a workgroup could use the pair of compute units: 128 KiB and 2 waves per SIMD.

| 4w kernel, 3D texture | Shared memory | Registers | Waves per SIMD | Speed |
|---|---:|---:|---:|---:|
| output staged in its own array | 45 KiB | 192 | 4 | 1.00x |
| output staged in the space of A | 37 KiB | 160 | 6 | 1.19x |

**The trick behind the second row.** After the last matrix multiply, the shared-memory copy
of A is dead. Stage the output there instead of in a new array.

**Limits for six waves, on 25.2.7 only:** at most 42.6 KiB of shared memory and about 168 registers. This is
why a 256-row tile did not fit, although it would share the weight unpacking among more rows.

More resident waves make each wave slower. Compare whole-kernel time, not the time of one wave.
