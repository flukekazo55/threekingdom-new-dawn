---
name: tk-weapon-modeling
description: "Construct the Green Dragon Crescent Blade or other held 3D weapons. Use for ง้าวมังกรเขียว, grip placement, blade geometry and fittings."
---

# Build a grippable crescent blade

1. In art/guan_yu.py isolate GreenDragon. Read pole, hand.L/R, heel, edge and tassel in art/motions.py. Draw a shaft axis through both hand centers and preserve its transform relative to the rig.
2. Extrude a closed curved blade with distinct cutting bevel, green inset and silver rim. Use the atlas for the gold dragon, geometry for the jaw and spike. Leave clearance for the hanging red tassel and fingers.
3. Keep the weapon within 500–2,000 triangles. Check face winding from both sides and confirm sockets at the heel and tip still match the steel after export.
4. Measure the spike and tassel against the ground in Defeat and the overhead arc in Cleave. Run game/tests/guan_yu.gd. Fix offsets at the source before updating any expected dimensions.
