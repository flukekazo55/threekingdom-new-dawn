---
name: tk-joint-deformation
description: "Diagnose collapsing joints, armor clipping, floating hands and foot penetration. Use for ข้อต่อผิดรูป and bent-limb QA."
---

# Stress the joints

1. Capture the first failing action, frame and view. Freeze modifiers one at a time to separate wrong pivot, weight, parent transform and interpolation errors.
2. Test shoulder elevation, elbow flexion, forearm twist, hip flexion, deep knee bend and ankle roll in both directions. Compare rest and posed cross sections and inspect the underside of hard armor.
3. Move a bad pivot before editing weights. Keep rigid plates attached to one parent. For flexible zones add a bend loop and normalize influences only if the export profile and pose tests support blended weights.
4. Run python3 tools/animation/check.py. Inspect half-frame transitions and the silhouette in Godot as well. Report minimum floor clearance, residual intersections and a matching corrected frame.
