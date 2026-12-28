---
title: Accumulator type for fp16 cooperative matrices
gpus: [radeon-780m, arc-b580, arc-pro-b70, rtx-4070-ti-super, jetson-orin]
tested: ["RADV Mesa 25.2.7", "ANV Mesa 26.2.3", "NVIDIA 615.71.09", "NVIDIA 595.78"]
date: 2026-09-27
status: recheck
recheck: Time the 780M 4w kernel with both types on the current Mesa and count v_mov in the loop.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L30-L32
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L69
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L121-L140
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/WMMA-STUDY-TAKEAWAYS.md#L70-L76
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/METHODOLOGY.md#L294-L300
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L133-L138
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L197-L206
---

# Accumulator type for fp16 cooperative matrices

**It depends on the GPU. Radeon 780M: fp32. Xe2: fp16 is accurate enough, and both run at
the same rate. GeForce Ada: fp16 inside a group, then add each group to an fp32 total. Jetson
Orin: fp16 up to K = 8192, fp32 above.**

| GPU | fp32 against fp16 | Error of fp16 at large K |
|---|---|---|
| Radeon 780M | 4w kernel 1.32x faster with buffers, 1.09x with 3D textures | 1 in 16384 outputs over tolerance at K = 4096; none with fp32 |
| Arc B580, Arc Pro B70 | same peak rate | passes at K = 14336 |
| RTX 4070 Ti SUPER | half the peak rate; kernel 0.63x to 0.67x | 1.49 at K = 14336, tolerance 0.5 |
| Jetson Orin Nano | same peak rate; may need more registers | fails at K = 14336; size of the error not recorded |

**Why on the 780M.** On Mesa 25.2.7 the compiler added about 350 register moves per 32
matrix multiplies to repack the fp16 accumulator. fp32 also needed fewer registers: 192 or
160 instead of 224.

It also beat a tile made for one model: on the Llama 3B shapes the general fp32 tile reached
10.8 TFLOP/s and the special fp16 tile 8.2, so the special one was removed
([source](https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L71)).

**What may have changed.** The compiler does this differently on Mesa 26.3.3, where the fp16
to fp32 peak rose from 14.8 to 16.1 TFLOP/s. No fp16 to fp16 peak is published for it yet, and
the kernel was not timed again, so the speed reason may be gone. Accuracy is a separate reason.

**On Ada,** the grouped form (fp16 for 128 of K, then one fp32 add) had an error of 0.08 at
K = 14336 and ran at 0.92x (texture) and 0.87x (buffer) of plain fp16.

**On the Orin,** do not copy the Ada rule: the half rate does not exist there. Changing only the
accumulator took the 4w kernel to 255 registers per thread. With 32 of K per step and
4x2 subgroups the fp32 kernel needs 128, and passes at K = 14336.

The Xe2 result comes from the same test data; its ISA shows fp16 accumulators, so the unit
seems to keep more precision inside each step.
