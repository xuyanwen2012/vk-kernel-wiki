---
title: How often to use each loaded matrix tile
gpus: [radeon-780m, arc-b580, rtx-4070-ti-super]
tested: ["RADV Mesa 25.2.7", "ANV Mesa 26.2.3", "NVIDIA 615.71.09"]
date: 2026-09-26
status: recheck
recheck: Read the "by reuse" table of an igpu-roofline run on the current driver.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L103-L104
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L49
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L84
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/METHODOLOGY.md#L294-L310
---

# How often to use each loaded matrix tile

**On the Radeon 780M use every pair of tiles loaded from shared memory for 8 matrix
multiplies. At 4 the ceiling is a third lower. On Arc B580, 4 is almost enough. On GeForce
Ada with int8, reuse does not matter.**

Highest rate of a loop that loads its operands from shared memory again after each group of uses:

| Uses per load | Radeon 780M, fp16 to fp32 | Arc B580, fp16 | RTX 4070 Ti SUPER, int8 |
|---:|---:|---:|---:|
| 1 | not recorded | 28 TFLOP/s | 366 to 369 TOP/s |
| 2 | not recorded | 54 | same |
| 4 | 9.6 TFLOP/s | 102 | same |
| 8 | 14.5 | 106 | same |

- Compare a kernel with the row for its own reuse, not with the peak from registers.
- A larger tile per subgroup raises reuse but needs more registers: check
  [occupancy](occupancy.md). On the B580, 16 multiplies per load caused about 200 spills and
  cut the 4w kernel to 4 to 5 TFLOP/s.
