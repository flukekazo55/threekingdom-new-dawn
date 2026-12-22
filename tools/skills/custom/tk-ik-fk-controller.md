---
name: tk-ik-fk-controller
description: "Solve two-bone reach, planted feet and weapon grips, including IK/FK switching. Use for แขนเอื้อมไม่ถึง, ขาพลิก or pop-free baking."
---

# Constrain the limbs

1. Record segment lengths and rest bend normals in armature space. Define the two grips relative to pole. Pick a pole vector away from the shoulder-to-hand axis, using the previous normal near a straight limb.
2. Clamp target distance between the absolute length difference plus epsilon and their sum minus epsilon. Solve the elbow or knee by the cosine rule. Move the pelvis or target if the pose requires stretch.
3. Use IK during contact and FK on free arcs. Match the evaluated world matrices on the handoff frame, key both modes, then bake visual transforms and remove control-only dependencies from the export copy.
4. Plot wrist and ankle displacement across the handoff. Check for flips, pole discontinuity and sliding across the wrap. Verify the baked GLB without constraints in Godot.
