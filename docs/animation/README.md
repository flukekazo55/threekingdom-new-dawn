# ตรวจท่ากวนอู

ใช้ `python3 tools/animation/check.py` จากรากโปรเจกต์ โปรแกรมเปิด Blender แบบไม่มีหน้าต่าง ปิด autoexec อ่าน art/guan_yu.blend และตรวจด้วย art/check_poses.py โดยไม่บันทึกทับต้นฉบับ

| ประเภท | ชื่อคลิป |
|---|---|
| วนซ้ำ | Idle, Stroll, Walk, Run, Ready |
| ชุดโจมตี | Attack, ReturnSlash, Cleave, Skill |
| ป้องกันและตอบสนอง | Guard, Dodge, Hit, Defeat |
| แสดงท่าทาง | Victory, Salute |

ต้นฉบับใช้ General และชิ้นงาน GuanYu กับ GreenDragon จุดจับสองมืออิง pole ส่วน cape ยึดกับ spine แยกจากชายผ้าโพก scarf ผ้าคลุมเป็นชิ้น Cloak ที่พลิ้วขณะเล่นด้วย [cloak.gdshader](../../game/shaders/cloak.gdshader) และแรงหน่วงสามจุดใน [guan_yu.gd](../../game/scripts/guan_yu.gd) จึงไม่เห็นการพลิ้วใน Blender รอยฟันอ่าน edge และ heel หลังเลื่อนเวลา ตรวจทั้งสองจุดให้ตรงกับผิวใบง้าวในท่าตั้งต้น ตรวจจุดหมุนใน art/motions.py และการเปลี่ยนท่าใน game/scripts/guan_yu.gd การตรวจผิว 594 เฟรมในรุ่นปัจจุบันวัดพื้นและน้ำหนักแบบกระดูกเดียว ตรวจข้อเท้าระหว่างช่วงลงน้ำหนัก 58 จุดตามระยะทาง 0.8, 1.84 และ 2.4 เมตรต่อรอบของ Stroll, Walk และ Run ตามลำดับ ต้องดูจังหวะเปลี่ยนท่า ข้อพับและผ้าซ้อนด้วยตา หากเปลี่ยนน้ำหนักหรือจำนวนคลิปให้ปรับการตรวจตามสเปกใหม่

หลังแก้เกมให้รันทดสอบ res://tests/guan_yu.gd และ res://tests/exploration.gd ตาม [README](../../README.md) แล้วตรวจ [วิดีโอ](../cinematics/README.md) และภาพในเกมแยกกัน
