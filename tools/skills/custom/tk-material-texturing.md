---
name: tk-material-texturing
description: "Paint the JadeAndGold atlas, UVs, cloth, jade and chased metal for web heroes. Use when correcting สีเกราะ or texture bleeding."
---

# Paint for gameplay distance

1. Inspect art/atlas.py and UV allocation in art/guan_yu.py. Reserve contiguous areas for face, dragon back panel and blade. Keep directional designs unmirrored and align the seam with a fold.
2. Use a shared 512 or 1024 atlas. Dilate island borders and check at quarter resolution for bleeding. Paint broad cloth shadows first, then restrained gold highlights. Separate color from linear data maps.
3. Preserve Silk and ChasedGold assignments. Pack the generated image into the Blender source, export with UVs and verify the GLB loads with vendor folders absent.
4. Compare neutral-light and outdoor crops from identical angles. Resolve clipping, washed-out skin and shimmer at mobile resolution. Report atlas size, material count and changed dependencies.
