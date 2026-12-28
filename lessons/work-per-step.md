---
title: How much work to put between two barriers
gpus: [rtx-4070-ti-super, jetson-orin, arc-b580]
tested: ["NVIDIA 615.71.09", "NVIDIA 595.78", "ANV Mesa 26.2.3"]
date: 2026-09-27
status: current
recheck: Repeat the ablation of the 8da4w kernel if the driver changes the cost of staging.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L64-L87
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L89-L97
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L99-L119
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L46-L71
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L158-L162
---

# How much work to put between two barriers

**The matrix multiplies of one step must last at least as long as staging the operands of
the next. On GeForce Ada, start the 8da4w (int8) kernel at 64 of K per step, not 32. The best
4w (fp16) tiles use 16.**

A kernel stages a slice of K in shared memory, waits at a barrier, multiplies, and repeats.

**On the RTX 4070 Ti SUPER, 8da4w.** Per step of 32, the int8 multiplies took about 490 cycles;
the fp16 multiplies of 4w take about 980 for the same bytes. The matrix unit was busy 30% of the time,
and no other unit was full.

| Change | Buffer | 3D texture |
|---|---:|---:|
| K per step from 32 to 64 | 1.85x | 1.10x |

The step of 64 went over the 48 KiB limit with textures. Staging the output in the space of A
solved it: see [occupancy](occupancy.md).

**On the Orin Nano, 8da4w,** the same change gave only 1.076x in one screen. Cheaper staging gave
2.31x there, so do [that](operand-staging.md) first.

**More is not always better:**

| Tried | Result |
|---|---|
| Ada 4w, more K per step | slower |
| Ada 8da4w at 64, two workgroups of 256 instead of one of 512 | about 275 µs against 252 |
| Ada 8da4w, 8 multiplies per subgroup | about 275 µs against 252 |
| Xe2 4w, 32 of K per step | slower: more shared memory, fewer groups at once |
| Xe2 8da4w, more K per barrier | no gain; barriers do not limit it |

**On Xe2, 8da4w gains from more rows instead.** All rows of a tile share one int4 decode. With
256 rows the 1B model rose from 32.4 to 52.7 TOP/s on the B580. The source does not say whether
other changes are in that figure. On the Radeon 780M a tile of 256 rows does [not fit](occupancy.md).

**How to decide.** Divide the matrix cycles of a step by its staging cost before you tune.
