---
title: Choose the tile by the real prompt length
gpus: [jetson-orin]
tested: ["NVIDIA 595.78"]
date: 2026-09-27
status: current
recheck: Time 256-token and 2048-token prefill again when a tile or its register count changes.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L223-L262
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/JETSON-WMMA-LESSONS.md#L164-L168
---

# Choose the tile by the real prompt length

**A tile that wins at 2048 rows can lose at 256. Count the workgroups that the short prompt
makes, and compare them with the number that fits on the GPU at once.**

On the Orin Nano, a 4w tile of 256x128 was about 1.06x faster than 128x128 at 2048 rows. With a
256-token prompt the 3B model did not gain (462 ms against 460 ms), because most layers got slower:

| 3B layer, 256 rows | 128x128 | 256x128 |
|---|---:|---:|
| K 3072, N 3072 | 0.888 ms | 0.933 ms |
| K 3072, N 1024 | 0.346 ms | 0.403 ms |
| K 3072, N 8192 | 2.325 ms | 2.195 ms |
| K 8192, N 3072 | 2.311 ms | 2.402 ms |

**Why, as far as the resources explain it.** The larger tile needs 255 registers per thread, so
at most two workgroups fit on each of the 8 SMs, 16 in all. At N = 3072 the layer makes 24: one
full round and one half-empty round. At N = 1024 it does not fill one round.

**Fix.** Keep both tiles. At 256 rows use 256x128 only if N divides by 2048. Prefill of 256
tokens then took 186 ms against 196 on the 1B model, and 454 ms against 460 on the 3B model.

**Two mistakes to avoid**

- Do not pick by register count alone. The 256-row tile with 139 registers was slower (0.88x)
  than the one with 255: it had 256 threads per workgroup instead of 128.
- Do not read the row count from trace labels. ExecuTorch prints the maximum shape, 2048, even
  for a prompt of 256 tokens. The kernel is chosen again for the real shape.

**Where it does not hold.** The 8da4w tile did not need a second size. The limit of 2048 for N
belongs to this GPU; on another one, count again with its own [occupancy](occupancy.md).
