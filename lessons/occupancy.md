---
title: Shared memory and registers decide how many workgroups run at once
gpus: [radeon-780m]
tested: ["RADV Mesa 25.2.7"]
date: 2026-09-26
status: recheck
recheck: Read registers and shared memory of the 4w kernel from the current Mesa; the compiler sets the register count.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L54-L63
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L70
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L100-L104
---

# Shared memory and registers decide how many workgroups run at once

**Compute the number of resident waves for every candidate before timing it. A few KiB of
shared memory or a few registers can remove a third of the waves.**

For a workgroup of 256 invocations in subgroups of 32 (8 waves, 2 per SIMD):

- by shared memory: `floor(128 KiB / shared memory per workgroup)` workgroups per WGP,
  times 2 waves per SIMD;
- by registers: `floor(1024 / registers per wave)` waves per SIMD, rounded down to whole
  workgroups;
- the smaller one counts.

| 4w kernel, 3D texture | Shared memory | Registers | Waves per SIMD | Speed |
|---|---:|---:|---:|---:|
| output staged in its own array | 45 KiB | 192 | 4 | 1.00x |
| output staged in the space of A | 37 KiB | 160 | 6 | 1.19x |

**The trick behind the second row.** After the last matrix multiply, the shared-memory copy
of A is dead. Stage the output there instead of in a new array.

**Limits for six waves:** at most 42.6 KiB of shared memory and about 168 registers. This is
why a 256-row tile did not fit, although it would share the weight unpacking among more rows.

More resident waves make each wave slower. Compare whole-kernel time, not the time of one wave.
