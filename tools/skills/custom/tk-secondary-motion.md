---
name: tk-secondary-motion
description: "Animate beard, sash, scarf and weapon tassel with controlled lag. Use for ผ้าพลิ้ว, เคราแข็ง or dangling ornaments."
---

# Layer follow-through

1. Read parent and rest offsets in art/motions.py. Stabilize the main body first. Sample acceleration of head, pelvis and pole in local space and choose separate lag for each attachment.
2. Drive beard from head, scarf from its knot, sash from waist and tassel from the dragon jaw. Keep roots fixed, lag tips behind acceleration and damp the return. Clamp swings against chest, blade and ground.
3. Pre-roll repeating motion until position and velocity agree across the seam. Bake deterministic keys for the web build and inspect rapid reversal in ReturnSlash.
4. Check Defeat, Guard and sprint at half speed. Run python3 tools/animation/check.py and inspect overlaps between garments that the floor test cannot detect.
