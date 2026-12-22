---
name: tk-animation-pack
description: "Package named, baked skeletal actions as Blender and GLB deliverables. Use for แพ็กท่า, export clips or animation libraries."
---

# Ship reproducible actions

1. Inventory named actions, durations, looping flags, root displacement and targets. Compare with docs/animation/README.md and runtime names. Keep a compatible General rest rig and document any intentional changes.
2. Bake evaluated transforms at the source sample rate. Preserve attachment bones and leaf names, remove control-only tracks in the export copy and avoid duplicating the final loop sample.
3. Export GLB and re-import in a clean test project. Compare action names, loop boundaries, hand contacts, floor clearance and packed texture. Run both the Blender and Godot tests.
4. Bundle source, export, clip manifest with frame ranges, licenses and a preview. Re-open the extracted files away from vendor paths. List missing or untested clips explicitly.
