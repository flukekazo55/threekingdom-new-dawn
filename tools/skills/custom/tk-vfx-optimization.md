---
name: tk-vfx-optimization
description: "Profile and reduce particle overdraw, trail allocations and effect spikes on mobile. Use for เอฟเฟกต์กระตุก or particle budgets."
---

# Budget transient effects

1. Reproduce the densest overlap at a fixed output size. Capture frame times, active emitters, vertex counts and peak overlapping transparent area with the effect on and off.
2. Reduce screen coverage and lifetime before cutting silhouette cues. Cap trail history, recycle buffers and share materials. Reject off-camera bursts and release pooled state on resets.
3. Create a low tier retaining contact timing and direction with fewer particles, shorter trails and simpler shading. Keep a switch to compare identical actions.
4. Repeat the scenario after warm-up and after map changes. Compare median and p95 milliseconds, memory growth and final visuals. Record the actual test device.
