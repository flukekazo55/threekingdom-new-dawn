---
name: tk-terrain-nature
description: "Shape low-cost terrain, foliage, trees and river banks. Use for ภูมิประเทศ, ต้นไม้ or outdoor ground detail."
---

# Build terrain around movement

1. Mark walkable slopes, road edges, forbidden drops and distant ridges. Sample the current floor collision and foot height before changing visual relief.
2. Use coarse forms for distant hills and spend vertices near changing contours. Align collision with the road. Keep foliage out of gates and use seeded scatter with exclusion masks for paths.
3. Cluster canopy silhouettes above eye level. Share materials, instance repeated trunks and limit alpha overlap. Anchor wind at the stem and reduce movement with distance.
4. Inspect feet at crests and banks, test diagonal traversal and rotate the camera through canopy. Compare draw calls and frame time to the unplanted scene.
