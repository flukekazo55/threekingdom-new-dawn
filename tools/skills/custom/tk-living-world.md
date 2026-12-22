---
name: tk-living-world
description: "Add ambient NPC routines, banners, wildlife and settlement activity. Use for เมืองมีชีวิต, NPC behavior or ambient loops."
---

# Give the world restrained motion

1. Map interactive NPC IDs, prompt radii and quest markers in game/scripts. Separate those actors from ambience. Choose one activity per area that reinforces the destination.
2. Offset loop phases deterministically and bound patrol routes away from entrances. Pause or turn the active NPC during dialogue and restore its route after dismissal.
3. Budget active agents by distance. Use simpler distant loops, pool repeating props and release timers and signals on map exit. Respect game pause.
4. Re-enter each area twice and check for duplicate actors, blocked gates, lost quest labels or drift. Record a short idle view and compare frame time to a static view.
