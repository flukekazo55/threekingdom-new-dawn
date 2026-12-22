---
name: tk-stylized-shaders
description: "Develop Godot Compatibility toon shading and stylized material responses. Use for เชดเดอร์, outlines or banded lighting."
---

# Shade for web compatibility

1. Confirm the renderer in game/project.godot. Capture the current unmodified material and choose which information belongs in the atlas, vertex color and per-pixel lighting.
2. Prototype a softened diffuse ramp with separate shadow tint and restrained specular width. Preserve sRGB color handling, guard near-zero normals and avoid adding lights twice.
3. Use silhouette outlines only where separation fails. Check thickness versus distance and mirrored transforms. Prefer opaque materials and share variants through uniforms.
4. Compile and export on Compatibility. Inspect skin, metal and cloth against bright and dark backgrounds in Chromium. Compare draw calls, aliasing in motion and the fallback material.
