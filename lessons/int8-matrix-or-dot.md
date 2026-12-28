---
title: Is an int8 matrix kernel worth writing
gpus: [radeon-780m, arc-b580, arc-pro-b70, rtx-4070-ti-super]
tested: ["RADV Mesa 25.2.7", "RADV Mesa 26.3.3 (dot product only)", "ANV Mesa 26.2.3", "NVIDIA 615.71.09"]
date: 2026-12-28
status: recheck
recheck: Publish the int8 matrix peak on Mesa 26.3.3 and update the 780M row.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/MATRIX-ACCELERATION.md#L62-L79
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L24-L28
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/DISPATCH.md#L91-L92
  - https://github.com/xuyanwen2012/igpu-roofline/pull/16
---

# Is an int8 matrix kernel worth writing

**On Intel Xe2 and GeForce Ada, yes. On the Radeon 780M do not expect more arithmetic speed:
by design its SIMDs do the same number of int8 operations per cycle either way.**

| GPU | int8 matrix peak / int8 dot peak |
|---|---:|
| Arc B580 | 7.2 |
| Arc Pro B70 | 7.1 |
| RTX 4070 Ti SUPER | 4.7 |
| Radeon 780M, Mesa 25.2.7 | 1.2, too high: the dot test was slowed by its own loads |

The corrected dot test reaches 15.97 TOP/s on the 780M with Mesa 26.3.3.

A matrix kernel can still win on the 780M, because it needs fewer instructions around the
arithmetic. The 8da4w kernel ran 1.34x as fast as the tiled kernel (1.19 to 1.42) with 3D
textures. The 4w kernel gained 5.77x; there the peak of fp16 matrices is 1.8x that of fp16
multiply-adds.

So on this GPU, look first at data movement and at the instructions around the products.
