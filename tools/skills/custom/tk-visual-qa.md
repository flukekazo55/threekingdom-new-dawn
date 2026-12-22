---
name: tk-visual-qa
description: "Validate stills and rendered skeletal motion in Blender, Godot and web. Use for ตรวจภาพ, visual regression and animation review."
---

# Review the delivered view

1. Match the approved camera, pose, lighting and viewport. Keep baseline and candidate frames. Use docs/game-art/README.md for hero proportions and .ai/config/render-presets.json for target sizes.
2. Inspect front, side, back, silhouette and equipment detail. In motion check contacts, loop seams, recovery, cloth clipping and one interrupted action. Step frames near any failure.
3. Run python3 tools/animation/check.py for Guan Yu, then inspect imported gameplay and decoded preview independently. A successful process exit cannot establish art quality.
4. Report defects with clip, frame or timestamp, resolution, reproduction steps and severity. Separate passed checks from untested devices or transitions. Attach corrected images when changes are made.
