---
name: tk-skeleton-rigging
description: "Create or adapt General skeletal hierarchy, rest pose and skin bindings. Use for ริก, กระดูก, changing proportions or retargeting."
---

# Bind a stable export rig

1. Inventory REST and PARENTS in art/motions.py. Match root, pelvis, spine, limbs and head to the mesh in metres. Keep a single root, positive scale, mirrored roll conventions and consistent conversion from authoring axes to Blender and glTF.
2. Position shoulder, elbow, knee and ankle pivots at their actual bends. Keep both grip bones under pole and solve arms to the grips. Attach beard, sash, scarf and tassel to their intended parents.
3. Normalize weights and find unbound vertices. Preserve the current single-influence rigid parts unless deliberately changing the skin scheme and validating the new weighting independently.
4. Bake controls to deform bones. Compare rest matrices, hierarchy, clips and attachment endpoints in a fresh import. Run python3 tools/animation/check.py and the Godot grip tests.
