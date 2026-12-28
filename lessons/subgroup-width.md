---
title: Use subgroups of 16 on Xe2
gpus: [arc-b580, arc-pro-b70]
tested: ["ANV Mesa 26.2.3"]
date: 2026-09-26
status: current
recheck: Read SIMD width and spill count of the kernel from INTEL_DEBUG=cs on the current Mesa.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L46-L50
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L56-L63
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L103-L108
  - sources/measurements/b580-fused-port.md
---

# Use subgroups of 16 on Xe2

**Require a subgroup size of 16 for matrix kernels, and check that the compiler reports no
spills. This was the largest single gain on these GPUs.**

| 4w kernel on the Arc B580, 1B model, 3D texture | Spills : fills | Speed |
|---|---:|---:|
| subgroups of 32 | 11 : 26 | 19.2 TFLOP/s |
| subgroups of 16 | 0 | 36.9 TFLOP/s |

The faster kernel also used larger tiles per subgroup, 8 multiplies per load, so not all of
the gain comes from the width. The Arc Pro B70 chose the same tiles.

**Why.** A thread has 128 registers whatever the width. With 32 lanes each value takes twice
the space.

**Larger tiles hit the same wall, even at 16:**

| Tile per subgroup | Result |
|---|---|
| 4w, 16 multiplies | about 200 spills, 4 to 5 TFLOP/s |
| 8da4w, 8 multiplies | 134 to 227 spills |
| Attention, one subgroup holding everything | 1114 to 1250 spills; [splitting it](split-over-subgroups.md) gave none |

8da4w stays at 4 multiplies because it keeps an int32 and an fp32 accumulator.

**Where it does not hold.** On the Radeon 780M nobody has tested the width alone. GeForce Ada
has only 32.
