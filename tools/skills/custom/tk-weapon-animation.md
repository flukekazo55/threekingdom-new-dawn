---
name: tk-weapon-animation
description: "Animate two-handed polearm arcs, blade attitude and grip stability. Use for ท่าฟันง้าว, เส้นทางคมง้าว and weapon contact."
---

# Drive both hands from one weapon

1. Measure hand offsets in pole space in art/motions.py. Mark edge and heel positions for wind-up, fastest swing, contact and rest. Keep the edge facing through the intended cutting plane.
2. Key pole translation and rotation as one rigid transform. Solve elbow reach after positioning the grips. Swing the hips before accelerating the tip and decelerate through the follow-through.
3. Plot both endpoints as world-space paths. Correct sudden reversals, shaft penetration and twists near an angle wrap. Check the butt spike and tassel in the lowest stance.
4. Compare post-export hand-to-shaft distance through the entire combo. Use game/tests/guan_yu.gd and inspect the trail with effects disabled and enabled for the same action.
