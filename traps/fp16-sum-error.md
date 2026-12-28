---
title: fp16 sums drift at large K
gpus: [radeon-780m, rtx-4070-ti-super, jetson-orin]
tested: ["RADV Mesa 25.2.7", "NVIDIA 615.71.09", "NVIDIA 595.78"]
date: 2026-09-27
status: current
recheck: Test the largest K of every model on every new GPU.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/WMMA-STUDY-TAKEAWAYS.md#L113-L121
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L121-L140
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L30-L32
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L133-L138
---

# fp16 sums drift at large K

**Test accuracy at the largest K that a model uses, and report the error as a share of the
tolerance. A plain pass hides how close it was.**

| GPU, 4w with an fp16 accumulator | K = 4096 | K = 14336 |
|---|---|---|
| RTX 4070 Ti SUPER | 0.35 to 0.45 of 0.5 allowed, passed | 1.49, failed |
| Jetson Orin Nano | passed at 8192 | failed |
| Radeon 780M | 1 in 16384 outputs over tolerance | not recorded |
| Arc B580, Arc Pro B70 | passed | passed |

The same source and data gave different errors on different vendors, so a pass on one GPU
says nothing about another.

**Fix.** See [accumulator-type](../lessons/accumulator-type.md).

**Small shapes can hide everything.** If the outputs are small against the tolerance, a
kernel that writes only zeros passes. Scale the inputs so that outputs are much larger.
