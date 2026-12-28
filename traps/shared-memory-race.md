---
title: A memory barrier alone does not order shared memory
gpus: [all]
tested: ["RADV Mesa 25.2.7", "RADV Mesa 26.2.3"]
date: 2026-10-09
status: rule
recheck: Not needed. The rule comes from the Vulkan memory model.
sources:
  - wiki/patterns/invalid-usage-that-passes-tests.md
  - sources/docs/vk-spec-memory-model.md
  - sources/docs/glsl-spec-spirv-barrier-mapping.md
  - sources/measurements/rx7600-fused-attention.md
  - sources/measurements/780m-fused-attention.md
---

# A memory barrier alone does not order shared memory

**Between a write to shared memory and a read by another invocation there must be a control
barrier: `subgroupBarrier()` inside a subgroup, `barrier()` across subgroups.
`memoryBarrierShared()` alone is a data race.**

```glsl
shared_data[i] = x;
memoryBarrierShared();
subgroupBarrier();      // without this line the read below is a race
y = shared_data[j];     // written by another invocation of the same subgroup
```

**Why tests miss it.** On RDNA3 a wave finishes each store before the next instruction, so
the output was byte-identical with and without the barrier. Another GPU or compiler may
reorder. The pipeline checks of the validation layer do not report it either.

**The fix is free here.** Adding the barrier changed prefill speed by 0.00 % on the RX 7600
and -0.14 % on the 780M, within noise.

**How to find it.** Fill in one row per shared array, and have a second reader redo it:

| Array | Who writes | Who reads | Barrier between them | Does its scope cover both? |
|---|---|---|---|---|

Also check that every invocation reaches the barrier: no barrier inside a branch that only
some of them take.
