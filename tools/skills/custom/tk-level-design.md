---
name: tk-level-design
description: "Design traversable routes, encounters, collision and objective pacing. Use for ออกแบบด่าน, paths, blocked gates or spawn layout."
---

# Prove the path before dressing

1. List start, goal, required interaction, transition and recovery path. Measure hero collision radius, camera clearance and movement speed in game/scripts/main.gd before choosing widths.
2. Block the shortest route with simple shapes. Mark decision points with distinct silhouettes and align collision with visible boundaries. Place return spawns outside transition volumes.
3. Walk diagonally into corners and approach NPCs from both sides. Confirm the player can back out of prompts and cannot bypass walls. Check touch controls leave objectives visible.
4. Record travel time, blocked positions and the completed loop. Extend game/tests/exploration.gd for changes to triggers, collision or route state.
