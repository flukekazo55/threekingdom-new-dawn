# ทักษะงานเกมเฉพาะ Three Kingdom New Dawn

เปิด Codex หรือ Claude Code จากราก Git ของ threekingdom-new-dawn ในเซสชันใหม่ ใช้คำขอภาษาไทยได้โดยตรง เช่น “ปรับโมเดลกวนอูให้เกราะชัดขึ้น” “แก้เท้าไถลตอนวิ่ง” “ออกแบบตลาดในเมืองโบราณ” หรือ “ทำวิดีโอคัตซีนท่าไม้ตาย” ระบุชื่อทักษะได้ เช่น `$tk-natural-movement` ใน Codex หรือ `/tk-natural-movement` ใน Claude Code

AGENTS.md กับ CLAUDE.md ให้ตัวช่วยอ่าน tk-game-development-orchestrator และเลือกตามงานจาก [.ai/config/skills.json](../../.ai/config/skills.json) คำสั่ง route แสดงเฉพาะรายชื่อที่เกี่ยวข้อง ให้เปิด SKILL.md ทีละขั้นตามงานจริง ใช้ Three.js เมื่อขอทำงาน Three.js เท่านั้น เกมหลักยังเป็น Godot 4 Standard

## จัดการจากรากโปรเจกต์

```sh
python3 tools/skills/manage.py install
python3 tools/skills/manage.py restore
python3 tools/skills/manage.py list
python3 tools/skills/manage.py route 'ปรับท่าเดินกวนอูให้เป็นธรรมชาติ'
python3 tools/skills/manage.py doctor
python3 tools/skills/manage.py validate
python3 tools/skills/manage.py sync
python3 tools/skills/test_manager.py
```

- install และ restore สร้างสภาพแวดล้อมแบบคัดลอกใน .ai/venv และดึงโค้ดตาม [ไฟล์ล็อก](../../.ai/manifests/skills-lock.json) เมื่อขาด ต้องมี Git และ Python ที่ใช้ venv --copies ได้ บน Mac ที่ใช้ Python ของ Apple โปรแกรมจะค้นหา Python แบบ standalone ที่มีอยู่ในเครื่อง ตรวจสอบรุ่นที่ใช้ใน [dependencies.json](../../.ai/config/dependencies.json) การกู้คืนครั้งแรกใช้เครือข่าย
- คัดลอกทักษะทั้งหมดพร้อมไฟล์ประกอบและใบอนุญาต MIT เข้า .agents/skills ใช้ลิงก์สัมพัทธ์รายทักษะจาก .claude/skills ถ้าสร้างลิงก์ไม่ได้ให้ซิงก์สำเนาเฉพาะภายในโปรเจกต์ เก็บไฟล์เหล่านี้ใน Git ได้ การอ่านทักษะที่ติดตั้งแล้วใช้ได้แม้ไม่มี .ai/vendor
- แก้ทักษะเฉพาะเกมใน tools/skills/custom ก่อนทำ update คำสั่งนี้ตรวจต้นทางทั้งสองและเปลี่ยนไฟล์ล็อกตาม commit ล่าสุด ตรวจ diff และทบทวนโค้ดก่อนเรียกสคริปต์ที่ดาวน์โหลดใหม่ ไฟล์ปลายทางที่แก้เองจะถูกป้องกัน หากเป็นไฟล์จาก Git ที่ไม่มีประวัติการติดตั้งในเครื่อง ให้ตรวจและเก็บสำเนาที่ชนกันก่อนเปลี่ยนรุ่น
- validate ตรวจชื่อ ส่วนหัว YAML เนื้อหา SHA-256 สำเนา ลิงก์ และรายชื่อในตัวเลือกทักษะ ส่วน doctor ตรวจโปรแกรมในเครื่อง คำสั่งทดสอบใช้สำเนาชั่วคราวภายใน .ai/tmp
- uninstall ลบเฉพาะสำเนาและลิงก์ที่ตัวจัดการสร้างและยังตรงกับ .ai/logs/owned.json และไฟล์ล็อก ไม่ลบต้นฉบับ เอกสาร คำสั่งใน AGENTS.md และ CLAUDE.md แคช venv หรือ vendor ถ้าไฟล์ประวัติการติดตั้งในเครื่องหาย จะไม่ลบไฟล์ที่พิสูจน์เจ้าของไม่ได้
- ใช้คำสั่งต่อไปนี้แยกกันตามต้องการ ตรวจรายการ dry-run ก่อนถอนจริง

```sh
python3 tools/skills/manage.py update
python3 tools/skills/manage.py uninstall --dry-run
python3 tools/skills/manage.py uninstall
```

## ต้นทางและการทำงาน

[Blender](https://github.com/EL4CTEO/blender-skills/tree/164b01d081a3a45920402b527c0dddb4b02a3b14) และ [Three.js](https://github.com/cesartevisual/threejs-skills/tree/b7d31cb4a05806ace4143fb33f840e51fc871827) มีสำเนา LICENSE ใน .agents/skills ทั้งสองชุด ใช้พาธ .agents/skills/blender-core/scripts/run_in_blender.py แทน skills/blender-core/scripts/run_in_blender.py ในตัวอย่างต้นทาง สั่ง --list เพื่อดูเครื่องมือได้โดยไม่เปิด Blender ห้ามเรียกตัวติดตั้งส่วนกลาง ห้ามเปิด --user-prefs ให้อ่านโค้ดก่อนรันเครื่องมือใหม่ ใช้ isolate() ใน tools/skills/manage.py ตั้งค่า HOME แคช ไฟล์ชั่วคราวและค่าของ Blender เฉพาะโปรเซส กำหนดพาธข้อมูลเข้าออกภายในโครงการ

ดู [เกณฑ์งานภาพ](../game-art/README.md) · [แอนิเมชัน](../animation/README.md) · [ฉาก](../environment/README.md) · [สร้างวิดีโอ](../cinematics/README.md) · [รายงานติดตั้ง](../../.ai/manifests/installation-report.json)
