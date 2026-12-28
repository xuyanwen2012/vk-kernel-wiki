---
title: Fuse the three attention steps into one kernel
gpus: [radeon-780m, rx-7600, rx-7900-xtx, arc-b580, arc-pro-b70, rtx-4070-ti-super, jetson-orin]
tested: ["RADV Mesa 25.2.7", "RADV Mesa 26.2.3", "AMDVLK 2025.Q2.1", "ANV Mesa 26.2.3", "NVIDIA 615.71.09", "NVIDIA 595.78"]
date: 2026-10-09
status: current
recheck: Time the fused kernel against the separate ones on every new driver; it lost on one.
sources:
  - sources/measurements/780m-fused-attention.md
  - sources/measurements/rx7600-fused-attention.md
  - sources/measurements/7900xtx-fused-attention.md
  - sources/measurements/b580-fused-port.md
  - sources/measurements/b70-fused-port.md
  - sources/measurements/4070ti-fused-port.md
  - sources/measurements/orin-fused-port.md
---

# Fuse the three attention steps into one kernel

**For prefill, compute QK^T, softmax and the product with V in one shader. Six of seven GPUs
gained 6 to 18 % end to end over tuned separate kernels. One lost 14 %, so time it first.**

| GPU, driver | Prefill, geometric mean of six models |
|---|---:|
| RX 7600, RADV 26.2.3 | +18.2 % |
| Radeon 780M, RADV 25.2.7 | +13.2 % |
| RTX 4070 Ti SUPER, 615.71.09 | +11.5 % |
| Arc B580, ANV 26.2.3 | +9.1 % |
| Arc Pro B70, ANV 26.2.3 | +8.3 % |
| Jetson Orin, 595.78 | +6.1 % |
| RX 7900 XTX, AMDVLK 2025.Q2.1 | -13.8 %, rejected |

**Why it helps.** The separate kernels each move the whole attention matrix through memory,
about 550 MB per layer for a 1B model. The fused kernel never writes it.

The gain is largest on small models: +10 to +29 % at 1B, +3 to +12 % at 8B on the six GPUs that
kept it.

**How to build it.**

1. Copy K and V into tiles first. On the Orin the kernel was 1.5 and 3.4 times slower without this.
2. Walk the context in blocks: scores, exponentials against the row maximum, sum with V in fp32.
3. Keep a running maximum and rescale when it rises (one pass). On the 780M this cut kernel
   time by 20 to 27 % against two passes. On the 7900 XTX one pass was 1.3 to 2.6 times slower.
   On the Orin one pass took 28 % less kernel time at head size 128, but two passes took 17.0 %
   less at 64. End to end that second gain was within the noise band, so one pass was kept.
4. Put a real barrier at every exchange: see [the trap](../traps/shared-memory-race.md).

**On Xe2, split the work over several subgroups.** The one-subgroup form ran out of registers
and was 3 to 6 times slower than the separate kernels. See [how to split it](split-over-subgroups.md).

**What it does not cover.** Decode and unaligned prompt lengths still use the separate kernels, so
keep those [fast too](masked-attention.md). Time decode as well: with the fused kernel in the
graph it was 0 to 2.5 % slower on the Arc Pro B70, and the cause was not found.

**Judge the output by its error against a reference.** The sums run in another order, so the
result is not bit-identical to that of the separate kernels.

Why the 7900 XTX lost is not known.
