---
name: tk-locomotion
description: "Tune Idle, Walk, Run and turns for Godot movement. Use for เดิน, วิ่ง, sticky transitions, foot sliding or stride speed."
---

# Match distance to steps

1. Read game/scripts/main.gd movement and guan_yu.gd animate. Measure actual horizontal distance per second on open ground, against a wall and diagonally. Distinguish an in-place cycle from exported root motion.
2. Mark contact, down, pass and up for both feet. Measure full stride length and set cycle duration to stride divided by ground speed. Pin the foot in world space through stance and lift the toe on recovery.
3. Match phase between walk and run, damp pelvis bounce, lead turns with the chest and keep the controller as the single displacement owner. Recheck loop value and velocity at the seam.
4. Record side and chase views including starts, stops, collisions and keyboard-to-touch changes. Run exploration.gd and inspect the first stationary frame for continued sliding.
