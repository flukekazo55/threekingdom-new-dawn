---
name: tk-game-development-orchestrator
description: "Route Thai or English Three Kingdoms modeling, animation, combat, environments and cinematics requests. Use for game-art tasks spanning specialists."
---

# Select only the next needed skill

1. Confirm this Git root and read the project brief, phase and progress. Classify the requested output, affected hero or scene, and acceptance evidence. Preserve existing user files. Do not begin another phase implicitly.
2. Run python3 tools/skills/manage.py route with the literal request as one argument. The ordered results are candidates. Read only the first matching .agents/skills/NAME/SKILL.md. Load each next specialist when its decision is reached, then only its applicable references.
3. For a named hero used as context skip remodeling unless shape changes are requested. Add tk-skeleton-rigging for changed proportions or new moving parts. Use blender-core for headless tool selection and Three.js specialists only for explicit Three.js work. A specific named skill takes priority. On an empty match inspect the brief and use list to choose a precise task.
4. For shots progress through direction, choreography, ultimate animation when appropriate, framing, lighting, rendering, video and visual QA. For cities review traversal before detail. For combat preserve simulation and separate VFX. Follow docs/ai-skills/README.md for isolated runs.
5. Verify the requested deliverables in the target engine or decoded video, note untested parts in Thai and update PROGRESS.md. Never load the entire catalog into context.
