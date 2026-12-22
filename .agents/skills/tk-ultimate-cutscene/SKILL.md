---
name: tk-ultimate-cutscene
description: "Integrate a skippable special-attack cutscene with camera handoff and restoration. Use for คัตซีนท่าไม้ตาย, skip and interruption."
---

# Return control exactly once

1. Define the allowed trigger, release cue, end pose and interruption cases. Record current camera, FOV, HUD, inputs, pause mode and active action before entering presentation.
2. Use a separate shot track synchronized to the skeleton. Frame the signature pose and release, then match the exit camera to the playable pose. Bound shake and offer a reduced-motion skip.
3. Have completion, skip, cancellation and scene exit share one idempotent cleanup. Preserve the authoritative action result. A skipped or replayed shot must never grant an extra hit or reward.
4. Test skipping before release, at release and during recovery, then immediately move and interact. Check camera ownership, input, audio, trail state and stale callbacks.
