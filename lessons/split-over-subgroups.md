---
title: Split a kernel over several subgroups when registers run out
gpus: [arc-b580, arc-pro-b70]
tested: ["ANV Mesa 26.2.3"]
date: 2026-10-09
status: current
recheck: Read the spill count of the fused attention kernel on the current Mesa.
sources:
  - sources/measurements/b580-fused-port.md
  - sources/measurements/b70-fused-port.md
---

# Split a kernel over several subgroups when registers run out

**When a kernel from an AMD or NVIDIA GPU spills on Xe2, do not only change its matrix shape. Give
each subgroup a part of the tile and exchange the rest through shared memory. Do not move the
accumulators to shared memory: that was slower in every case.**

The example is the [fused attention kernel](fused-attention.md). On the other GPUs one subgroup
holds all its tiles in registers.

| Version on the Arc B580 | Spills | Time per layer, head size 64 | Head size 128 (8B) |
|---|---:|---:|---:|
| three separate kernels | | 1989 µs | 2297 µs |
| fused, only the matrix shape changed | 1114 to 1250 at head size 128 | 5.9 ms | 14.4 ms |
| fused, split over subgroups | 0 | 724 µs | 1464 µs |

The middle version was correct in every test. Only the spill count and the clock showed the
problem. The split version ran unchanged on the Arc Pro B70: 486 µs and 967 µs.

**Why.** A thread holds 4096 bytes in registers. The fp32 accumulators of 8 rows with a head
size of 128 fill all of it.

**What to change**

| Item | One subgroup | Split over 4 or 8 subgroups of 16 |
|---|---|---|
| Accumulators | all in one subgroup | each subgroup owns an equal share of the columns |
| Scores of a block | one subgroup computes all | each subgroup computes its columns; all read the result from shared memory |
| Barrier at each exchange | `memoryBarrierShared(); subgroupBarrier();` | `memoryBarrierShared(); barrier();` |
| Branch that contains a barrier | decided with `subgroupAny` | decided with an atomic flag in shared memory, read after a barrier, so that all subgroups take it together |
| Q tiles | in registers | in registers at head size 64, loaded for each product at 128 |

**What carries over without change:** the arithmetic, the walk over the context, the masks, and the
copies of K and V in tiles.

**Not known.** Other kernels were not split this way. Integrated Xe2 GPUs and Xe3 were not tested.
