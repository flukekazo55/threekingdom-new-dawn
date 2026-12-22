---
name: tk-weather-atmosphere
description: "Add atmospheric depth, fog, rain and changing skies. Use for ฝน, หมอก or weather transitions."
---

# Layer weather without hiding play

1. Record the clear-weather view and depth to gate, quest marker and skyline. Keep the near hero plane clear. Set fog color from the sky and start falloff behind the primary destination.
2. Anchor rain in a bounded volume around the camera. Use world-space wind for cloth and streaks, exclude interiors and damp splashes during transitions. Use seeded effects for replayable captures.
3. Interpolate light, saturation, visibility and density together. Bound transparent layers, reduce particle count for mobile and restore original environment values on exit.
4. Test entering shelter, teleporting and pausing mid-transition. Compare marker contrast, wet highlights and frame times against the clear reference.
