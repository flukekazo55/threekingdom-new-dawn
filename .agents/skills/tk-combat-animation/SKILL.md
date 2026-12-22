---
name: tk-combat-animation
description: "Choreograph Attack, ReturnSlash, Cleave, Guard, Dodge and reactions. Use for คอมโบ, ต่อสู้ or hit timing."
---

# Stage readable combat

1. Take timing from art/motions.py and SWINGS in game/scripts/guan_yu.gd. Draw anticipation, active arc, contact and recovery for each strike. Keep P1 training cosmetic and preserve the phase boundary in docs/ROADMAP.md.
2. Shift weight onto the rear foot before Attack, recoil into ReturnSlash and widen the stance for Cleave. Give each strike a distinct silhouette. Keep wrists on the shaft and the supporting foot planted.
3. Match end and start poses for both a queued continuation and an interrupted return to Ready. Include an unobstructed guard pose and leave room for Dodge displacement.
4. Preview from gameplay camera at normal speed, then step the contact frames. Test single, double and triple input, held guard, return to movement and reset in game/tests/guan_yu.gd.
