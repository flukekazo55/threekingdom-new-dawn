---
name: tk-game-feel
description: "Tune combat responsiveness, buffering, impact pause and camera feedback. Use for น้ำหนักการตี, delayed input or weak contact."
---

# Measure input to impact

1. Record input, accepted action, first visible change, contact and regained control on one timeline. Compare real-time frames at 30 and 60 FPS. Separate scheduling delay from intentional anticipation.
2. Bound queued inputs to valid follow-ups. Keep guard release and map reset responsive. Add a short visual hold or camera impulse only at the authored contact, scaling by weapon mass.
3. Keep simulation time, UI and pause handling independent of camera motion. Clamp shake to preserve framing and provide reduced motion. Avoid duplicate feedback while a held frame repeats.
4. Test rapid taps, low frame rate and touch controls. Report before/after latency and recovery time, along with any unresolved input loss.
