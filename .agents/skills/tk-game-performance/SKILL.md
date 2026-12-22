---
name: tk-game-performance
description: "Profile Godot Web Compatibility and mobile responsiveness. Use for เฟรมตก, FPS, memory growth and load time."
---

# Measure a reproducible web workload

1. Read the Web configuration and P1c targets in PROMPT-new.md. Compare a cold load and warmed loop of village, field, sprint and combo. Keep browser, device, DPR, viewport and duration recorded.
2. Measure frame deltas after warm-up. Report median and p95 milliseconds and the fraction exceeding 33.3 ms. Separate download, shader initialization, script work, draw calls and transparency by toggling one factor at a time.
3. Choose the dominant bottleneck. Share meshes or materials, simplify distant geometry, cap transient work or reduce overdraw accordingly. Preserve controls, collision and face readability.
4. Export again and replay the same path. Compare compressed size, frame pacing and memory after repeated transitions. Distinguish simulated touch from real phone results.
