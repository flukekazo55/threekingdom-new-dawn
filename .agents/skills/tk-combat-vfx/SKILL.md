---
name: tk-combat-vfx
description: "Create weapon trails, contact sparks and combat effects. Use for เอฟเฟกต์ต่อสู้, slash trails and impact timing."
---

# Sample a real blade trail

1. Inspect SWINGS, TRAIL_LIFETIME and _draw_trail in game/scripts/guan_yu.gd. Sample edge and heel in the same space after animation advances. Emit during the authored swing window.
2. Connect successive pairs with consistent winding and fade by elapsed seconds. Drop obsolete samples, split gaps on teleport or reset and avoid bridging unrelated clips.
3. Anchor sparks to a supplied contact event. For training use the visual cue only. Never infer hits, damage or target selection from particles or rendered trail geometry.
4. Record fast, slow and interrupted combos. Verify trailing vertices clear after the lifetime, hidden trails cannot affect outcomes and the face remains visible.
