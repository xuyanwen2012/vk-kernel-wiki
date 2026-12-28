---
title: Storing B column by column in shared memory does not help
gpus: [radeon-780m]
tested: ["RADV Mesa 25.2.7"]
date: 2026-09-26
status: current
recheck: Only worth repeating if shared-memory reads, not matrix instructions, limit the kernel.
sources:
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L73-L92
  - https://github.com/xuyanwen2012/igpu-roofline/blob/776b9cfead74a5816d1fbad48e7894c113ed646a/docs/780M-WMMA-LESSONS.md#L119-L126
---

# Storing B column by column in shared memory does not help

**Tried five ways on the 4w kernel. The best was 1.01x. Do not repeat it on this GPU.**

The idea looked good: the matrix instruction wants a 16-element column of B per lane, B was
stored by rows, and the machine code had 128 16-bit loads per wave and step.

| Version | Speed | What went wrong |
|---|---:|---|
| column layout, one fp16 store per element | 0.60x | 16 lanes hit 2 memory banks |
| and rotated rows per lane | 0.76x | stores stayed slow |
| and one texel per invocation | 0.73x | the rotation became chains of selects |
| 32-bit pair stores in a fixed order | 1.00x | |
| wide loads and stores through an aliased block | 1.01x | loads were as wide as wanted, but that phase was no faster |

The last version settles it. The phase waits for the matrix instructions, not for the loads.

**Useful elsewhere:**

- Check banks before changing a layout. Here 16 lanes with a stride of 640 bytes hit 2 of 64 banks.
- A phase that gets shorter while another gets slower is not a gain. Fix the slow phase, then look again.
- Aliasing needs `GL_EXT_shared_memory_block`, SPIR-V 1.4 and the explicit-layout feature
  enabled at device creation.
