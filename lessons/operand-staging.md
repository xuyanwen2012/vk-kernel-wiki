---
title: How to read operands and write them to shared memory
gpus: [arc-b580, arc-pro-b70, rtx-4070-ti-super, jetson-orin]
tested: ["ANV Mesa 26.2.3", "NVIDIA 615.71.09", "NVIDIA 595.78"]
date: 2026-09-27
status: current
recheck: Repeat the A-operand test when the driver or the storage of the model changes.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L46-L71
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L124-L128
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/XE2-WMMA-LESSONS.md#L158-L159
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L71-L97
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L158-L162
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L186-L195
  - sources/measurements/780m-sdpa-port.md
---

# How to read operands and write them to shared memory

**The best way differs by GPU. Do not copy it from a kernel tuned for another vendor. Always
test with the storage that the model uses: exported models use 3D textures.**

| GPU | Do | Effect |
|---|---|---|
| Arc B580 | read activations with `imageLoad`, not `texelFetch` | 4w, 3D texture: +6% to +29% |
| Arc B580 | keep weights on `texelFetch` | `imageLoad` cost 7% to 10% |
| Arc B580 | remove the padding between rows in shared memory | 4w, buffer: +12%; only 0% to 4% on the Arc Pro B70 |
| RTX 4070 Ti SUPER | copy int8 activations as raw `uvec4`, one load and one store per invocation, not with `coopMatStore` | 8da4w, 3D texture: 303 to 252 µs |
| RTX 4070 Ti SUPER | let one weight texel serve both columns that need it | half the fetches |
| Jetson Orin Nano | both changes of the 4070 Ti SUPER, and stage the output in the space of A | 8da4w: 2.31x in one screen, not separated |

On the Orin these changes and 64 of K per step together made the 8da4w kernel 2.32x faster over
12 layer shapes, confirmed with three repeats.

**Why the padding goes.** It was added for the shared-memory banks of AMD GPUs. Counters showed
no bank conflicts on Xe2, so there it only wastes space.

**What did not help on Xe2.** Wider stores of the 8da4w activations cost 12% to 49%: fewer
invocations then load, and each waits longer.

**Do not take the stride of `coopMatStore` from a uniform buffer.** One compiler then wrote about
3500 to 5800 wrong elements per test case, without an error message. With a constant stride there
were none. The note in the kernel does not say which compiler or GPU, so treat it as possible
everywhere. Use a specialization constant.

**What the RTX 4070 Ti SUPER spends** in the 8da4w kernel, 301 µs in all, by removing one stage at a time:

| Stage | Time saved |
|---|---:|
| write A with `coopMatStore` | 82 µs |
| barrier | 50 µs |
| load A | 47 µs |
| fetch B | 16 µs |
| decode and write B | 16 µs |

Much of the first row was the wait for the load before it. That is why the raw copy, which
keeps the work and changes its form, is the [better test](finding-the-bottleneck.md).
