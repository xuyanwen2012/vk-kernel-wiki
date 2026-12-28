---
title: Prompt lengths that are not a multiple of the tile
gpus: [radeon-780m, rtx-4070-ti-super]
tested: ["RADV Mesa 25.2.7", "NVIDIA 615.71.09"]
date: 2026-09-28
status: current
recheck: Test it for every new tile size.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/WMMA-STUDY-TAKEAWAYS.md#L122-L132
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/4070TI-WMMA-LESSONS.md#L159-L168
  - wiki/patterns/unaligned-m-fallback.md
---

# Prompt lengths that are not a multiple of the tile

**Always test a length that is not a multiple of the tile, such as 1973 tokens, for both
correct output and speed. Benchmarks usually use 2048 and never reach the other path.**

**Wrong output.** An 8da4w kernel gave the same wrong token for every prompt length that was
not a multiple of 128. The layout of the activations was fixed when the graph was built, but
the kernel was chosen again at each resize. It fell back to a kernel that expects another
layout. Rule: choose the fallback by the layout that the data really has.

**Lost speed.** On the 780M a 4w prefill fell from 1916 tokens/s at 2048 tokens to 714 at
1972, the speed of the tiled fallback. These are single runs, and the 1972 runs include
pipeline creation. A gain measured at 2048 does not hold for real prompts.

**How to find it.**

- Use non-zero zero points in the test data. They were all zero, which hid the bug above.
- Record which kernel was dispatched. A fallback also passes a correctness test.
- Identify the kernel by its SPIR-V hash. A check for "coopmat" in the name once
  [rejected a correct kernel](../wiki/patterns/coopmat-name-check-false-failure.md).
