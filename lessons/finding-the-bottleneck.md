---
title: How to find what limits a kernel
gpus: [radeon-780m, rtx-4070-ti-super]
tested: ["RADV Mesa 25.2.7", "NVIDIA 615.71.09"]
date: 2026-09-26
status: current
recheck: Not tied to a driver. Add a case when one of these checks misleads you.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L46-L63
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L87-L90
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/WMMA-STUDY-TAKEAWAYS.md#L85-L92
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/WMMA-STUDY-TAKEAWAYS.md#L42-L54
  - sources/measurements/780m-sdpa-port.md
---

# How to find what limits a kernel

**Decide with whole-kernel time. Use the checks below only to choose what to try next.**

| You see | It does not mean | Do this |
|---|---|---|
| Every GPU block is 97% to 99% busy | That you know the limit. All blocks read this way whenever a kernel runs. | Time the phases inside the shader with `clock2x32ARB` (`VK_KHR_shader_clock`), and read the machine code |
| One phase got shorter, another longer | A gain. Waves stuck in the slow phase compete less for the matrix unit, so the other phase looks faster. | Fix the slow phase, then time both again |
| Time drops when you remove a store | That the store cost this much. The wait for the load that fed it is gone too. | Change the form of the store, but keep the work |
| Only the matrix multiplies are left, and it is as slow as the full kernel | That the multiplies are the limit | Look outside the loop first, for example at partly filled workgroups on shapes with a small N |
| Each wave got slower | That the kernel got slower | Divide resident waves by cycles per step. This predicted speedups on the 780M within 3% |

**When a new version is slower,** compare the GPU time of each group of kernels in both versions
with the same prompt, and also the number of dispatches. On the 780M a release ran Llama 1B at
1916 tokens/s instead of 2702. The linear kernels took the same time (373.3 against 372.5 ms).
Attention explained 307 of the 309 ms: the new release did not have our attention kernels.
Wall time minus GPU time was about 2 ms in both, so the CPU was not the cause.

**A faster kernel is not an equally faster model.** The 4w linear kernel gained 5.77x on the
780M, but Llama 1B prefill gained 3.37x and 8B 4.52x. After tuning, attention, norms, RoPE and
activation quantization take about 30% to 70% of prefill on the four GPUs we tuned, so work on those next.

Clocks inside the shader about doubled the run time on the RTX 4070 Ti SUPER. Use its profiler instead.
