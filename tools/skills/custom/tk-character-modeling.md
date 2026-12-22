---
name: tk-character-modeling
description: "Build or reshape a full 3D chibi general in Blender. Use for โมเดลตัวละคร, armor proportions, head, beard or silhouette edits."
---

# Model the general

1. Compare the supplied turnaround at equal head height. Locate source surfaces in art/guan_yu.py and rest joints in art/motions.py. Preserve manual .blend work before running generators. Work on a copy under .ai/tmp.
2. Block head, chest, pelvis and boots around the rest pose. Check side depth and the back knot. Add bevel rings where the silhouette breaks and use painted scales for subpixel details. Keep real volume behind the beard.
3. Align shoulder plates with arm pivots and let the forearms clear the torso during Guard and Salute. Preserve object and material names. Keep the body near 3,000–8,000 triangles and budget the weapon separately.
4. Inspect normals, UV seams and evaluated triangles. Export a test GLB, fresh-import it in Godot, compare front/back and a crouch, then run the joint checks in docs/animation/README.md before replacing the playable asset.
