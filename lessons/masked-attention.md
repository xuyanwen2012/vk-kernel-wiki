---
title: Skip the masked half of attention
gpus: [radeon-780m]
tested: ["RADV Mesa 25.2.7"]
date: 2026-10-05
status: current
recheck: Time the three separate attention kernels against the upstream ones on the current Mesa.
sources:
  - sources/measurements/780m-sdpa-port.md
  - sources/measurements/780m-e2e-prefill.md
  - sources/measurements/780m-fused-attention.md
---

# Skip the masked half of attention

**In prefill a token sees only the tokens before it, so half of the attention matrix is known in
advance. Skip that half in every attention kernel. This also matters when you have a
[fused kernel](fused-attention.md): decode and unaligned prompts still run the separate ones.**

| Kernel | What to skip | Condition |
|---|---|---|
| QK^T | A tile fully above the diagonal: write `-inf` and return before the multiplies. | At 2048 tokens with 128x64 tiles, 240 of 512 workgroups end here. |
| Softmax | Reduce each row only up to column `row + input_pos`. | The row must hold `-inf` after that column. |
| Product with V | Slices of the context that no row of the tile can see. | |

**Still write the zeros.** The softmax must store zero in the masked tail, without loading it. The
product with V reads whole tiles, so values left there from before would reach the output.

**Where it does not hold.** Only when the mask is causal. If the mask comes in as a tensor, the
kernel does not know which columns are masked.

**What it gave.** Kernel time of the upstream kernels divided by ours, one trace per model:

| Kernel | Llama 1B | 3B | 8B | What changed |
|---|---:|---:|---:|---|
| QK^T | 2.08x | 3.51x | 3.72x | matrix instructions and the skip |
| Softmax | 1.40x | 1.38x | 1.38x | the skip only, according to its authors |
| Product with V | 5.11x | 9.86x | 10.04x | matrix instructions and the skip |

The first and last rows do not show what the skip gives by itself; nobody timed that.

**The softmax had more to give.** A later version loads each row once, computes each exponential
once, and writes zeros only as far as the product with V reads. Whole-model prefill rose by 2.39 to
6.78 %, with byte-identical output.

The matrix kernels use subgroups of 64 in a 2x2 grid, 32 of K per step, and tiles of 128x64
(QK^T) and 64x64 (product with V).
