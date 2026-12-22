---
name: tk-animation-video-production
description: "Render and encode verified videos from skeletal animation or gameplay. Use for เรนเดอร์วิดีโอ, MP4 and preview delivery."
---

# Produce an inspectable clip

1. Choose a preset and frame range from docs/cinematics/README.md. Set one frame rate across Blender, sequence and encode. Preserve the source file, camera and action. Use a fresh output directory under .ai/tmp.
2. Render a numbered opaque PNG sequence from the actual 3D scene. Check first, contact and final frames for clipping and lighting. Confirm no frame gaps and use python3 tools/video/preview.py encode to make a new MP4.
3. Decode through the final frame with python3 tools/video/preview.py check. Compare runtime to frame count divided by FPS. Inspect a seek near each cut and confirm intended audio or disclose silence.
4. Deliver the verified file, resolution, FPS, duration and remaining issues. Keep temporary frames out of Git and never present a still or storyboard as a tested motion preview.
