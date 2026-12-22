# Three Kingdoms Endless War

- เริ่มด้วย [PROMPT-new.md](PROMPT-new.md), [แผนงาน](docs/ROADMAP.md) และ [ความคืบหน้า](PROGRESS.md) ตรวจ Git กับไฟล์จริงก่อนแก้ ทำเฉพาะเฟสที่ได้รับมอบหมาย
- พัฒนาใน `game/` ใช้ Godot 4 Standard, typed GDScript และ Compatibility สำหรับเว็บแบบ single-thread ใช้ชื่อไฟล์และตัวแปรภาษาอังกฤษ รายงานและข้อความในเกมเป็นภาษาไทย
- ใช้งานต้นฉบับและไฟล์ที่มีสิทธิ์เท่านั้น บันทึกแหล่งที่มาใน ASSETS.md เกมต้องทำงานออฟไลน์หลังติดตั้งเครื่องมือ
- `legacy/new-dawn/` เก็บโปรเจกต์ Unreal และพรีวิวเดิมไว้แยกจากเกมใหม่ ห้ามพึ่งไฟล์ในนั้นขณะ build หรือเล่น Godot
- ดูคำสั่งทดสอบใน README.md ตรวจผลจริงแยก headless ภาพเกม และเบราว์เซอร์ หากใช้คำสั่งแพ็กเกจให้ใช้ `corepack pnpm`
- ก่อนจบงานให้ปรับ PROGRESS.md ระบุสิ่งที่ทดสอบแล้ว สิ่งที่ยังขาด และคำสั่งรอบถัดไป อัปเดต docs/ROADMAP.md เมื่อสถานะเฟสเปลี่ยน

## Three Kingdom New Dawn — AI Game Development

The following skills are exclusive to this project.

- Automatically discover relevant local skills. For game development read
  `.agents/skills/tk-game-development-orchestrator/SKILL.md` and run
  `python3 tools/skills/manage.py route "คำขอของผู้ใช้"` with the request as
  a single literal argument. Use progressive skill loading, opening only the
  current step and its needed references. Skip this for unrelated work.
- Apply the project's art direction and character modeling standards in
  `PROMPT-new.md`. Maintain original character identity. Use real 3D skeletal
  animation, apply natural movement principles and validate joints and motion.
- Apply environment design principles and cinematic lighting. Optimize for
  web and mobile. Validate rendered animation previews and actual game views.
- Use Godot for the current game. Use Three.js only on requested Three.js work.
  Inspect downloaded code before execution. Use project-local temporary files
  and the isolated commands in `docs/ai-skills/README.md`.
- These instructions apply only inside the current Three Kingdom New Dawn
  repository. Never propagate them to unrelated projects or global settings.
