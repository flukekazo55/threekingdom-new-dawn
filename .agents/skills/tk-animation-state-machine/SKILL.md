---
name: tk-animation-state-machine
description: "Implement animation transitions, queue and cancellation in typed GDScript. Use for ท่าค้าง, เปลี่ยนท่า, or action state bugs."
---

# Keep playback deterministic

1. Trace perform, animate, reset_pose and dodge_velocity in game/scripts/guan_yu.gd. Write the event sequence, current state, guard and next state before changing transition logic.
2. Give manual AnimationPlayer advancement a single owner. Separate Idle, Walk, Run and Ready loops from one-shots. Preserve the bounded Attack → ReturnSlash → Cleave queue and held Guard release.
3. Define interrupt priority and explicitly clear queue, action, trail and timers on resets. Resume locomotion from measured distance. Keep simulation events independent of visual blend duration.
4. Test repeated presses, unknown clips, guard release, dialogue pause, map changes mid-action and low frame rates. Add the failing sequence to game/tests/guan_yu.gd and verify the last state.
