---
name: tk-facial-animation
description: "Animate fierce expressions, gaze, blinks and dialogue on the SD face. Use for สีหน้า, กะพริบตา or mouth motion."
---

# Keep the expression readable

1. Locate eye.L/R and the existing face geometry. Preserve brow angle, red cheeks and moustache silhouette. Use existing eye controls for blinks and add shape keys only for missing deformation.
2. Stage gaze before the head turn. Close eyelids faster than they open, vary blink intervals and keep the strongest impact pose unobscured. Check lid penetration from profile.
3. For dialogue map stressed syllables to a small mouth pose set, release to neutral on pauses and keep the beard attachment stable. Separate expression tracks from locomotion to avoid double transforms.
4. Bake or export supported morph tracks. Check that both eyes reopen on interruption and test at gameplay size in Godot, including transitions to Hit and Idle.
