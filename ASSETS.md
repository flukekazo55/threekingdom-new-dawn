# ที่มาของภาพและฟอนต์

## งานสำหรับเดโม P1

- ทรงง้าวอ้างอิงสัดส่วนจากรูปที่ผู้ใช้แนบเมื่อ 22 ธันวาคม 2026 สร้างรูปทรงและสีใหม่ด้วยโค้ด ไม่ได้นำไฟล์รูปหรือลายสลักมาใช้ในเกม
- กวนอูเกราะทอง SD อ้างอิงภาพการ์ดกวนอูที่ผู้ใช้แนบล่าสุด ออกแบบผ้าคลุมด้านหลังโดยคงลายมังกรจากโมเดลรุ่นก่อน สร้างรูปทรงใน [สคริปต์ Blender](art/guan_yu.py) วาดแผ่นสีและลายมังกร 1024 × 1024 ด้วย [atlas.py](art/atlas.py) ภาพอ้างอิงไม่ได้ถูกนำไปแปะบนโมเดลหรือใช้ขณะเล่น
- [ต้นฉบับ Blender](art/guan_yu.blend) และ [GLB สำหรับ Godot](game/assets/heroes/guan_yu.glb) มีตัวละคร 7,018 สามเหลี่ยม ผ้าคลุม 1,128 สามเหลี่ยม อาวุธ 2,108 สามเหลี่ยม วัสดุสองชนิด โครงกระดูก 27 ข้อและ 15 คลิปจาก [motions.py](art/motions.py) ผูกมือทั้งสองข้างกับด้ามง้าว รอยฟันตามตำแหน่งคมง้าวใน [guan_yu.gd](game/scripts/guan_yu.gd)
- ผู้ดูแลคลัง คนขายสามร้าน และชาวเมืองสี่คนออกแบบขึ้นใหม่ใน [townsfolk.py](art/townsfolk.py) ด้วยเครื่องมือปั้น [townsfolk_kit.py](art/townsfolk_kit.py) มี[ต้นฉบับ Blender](art/townsfolk.blend) และ [GLB](game/assets/townsfolk/townsfolk.glb) ตัวละ 6,088–7,753 สามเหลี่ยม ใช้โครงกระดูก แผ่นลาย 1024 × 512 และวัสดุชุดเดียวกัน 13 คลิป แผ่นลายวาดด้วยสคริปต์ ผ้าพลิ้วด้วย [townsfolk.gdshader](game/shaders/townsfolk.gdshader)
- โจรโพกผ้าเหลืองสามแบบกับลูกธนูออกแบบขึ้นใหม่ใน [bandits.py](art/bandits.py) มี[ต้นฉบับ Blender](art/bandits.blend) และ [GLB](game/assets/bandits/bandits.glb) ตัวละ 7,884–9,876 สามเหลี่ยม และเตียวก๊ก 12,240 สามเหลี่ยมกับยันต์ไฟ เตียวก๊กอ้างอิงภาพการ์ดที่ผู้ใช้แนบเมื่อ 22 ธันวาคม 2026 ปั้นและวาดลายใหม่ทั้งหมด ไม่ได้นำไฟล์ภาพมาใช้ ใช้โครงกระดูก แผ่นลาย และเครื่องมือปั้นชุดเดียวกับชาวเมือง 24 คลิป
- เสียงต่อสู้ ฝีเท้า ฟ้าผ่า ยันต์ไฟ คำราม ยา ชนะและแพ้ 16 ไฟล์ใน [game/assets/audio](game/assets/audio/) สังเคราะห์จาก [effects.py](art/effects.py) ไม่ได้ใช้เสียงบันทึกหรือไฟล์จากที่อื่น
- บ้าน โรงน้ำชา หอคอย เจดีย์ ประตู กำแพง ร้านค้า บ่อน้ำ ต้นไม้ หญ้า ต้นอ้อ เกวียน ธง ค่ายโพกผ้าเหลือง (รั้วไม้แหลม ประตู กระโจม แท่นบูชา คบไฟ กลอง) ฉากนอกรั้ว (สน ไผ่ พุ่มไม้ หมู่ไม้ไกล เขาหิน กระท่อม) และของประกอบฉากออกแบบขึ้นใหม่ใน [scenery.py](art/scenery.py) ด้วยเครื่องมือ [scenery_kit.py](art/scenery_kit.py) มี[ต้นฉบับ Blender](art/scenery.blend) และ [GLB](game/assets/scenery/scenery.glb) ลายพื้นผิว 12 ชนิด [surfaces.png](game/assets/scenery/surfaces.png) แผนที่ความนูน และ [noise.png](game/assets/scenery/noise.png) วาดด้วยสคริปต์เดียวกัน ไม่ได้ใช้ภาพถ่ายหรือไฟล์จากที่อื่น
- ตำแหน่งวาง ขอบชน และพื้นดินอยู่ใน [world.gd](game/scripts/world.gd) ลม ท้องฟ้า ภูเขา น้ำ เงาสัมผัสพื้น กลีบดอกท้อและไอน้ำคำนวณใน [game/shaders](game/shaders/)
- การจัดย่านตลาด หอคอย และเส้นทางเดินของชาวเมืองอยู่ใน [street.gd](game/scripts/street.gd) เป็นฉากสมมติที่ออกแบบให้เข้ากับเกมสามก๊ก
- [มังกรหยก](game/assets/spirits/jade_dragon.glb) ปั้นขึ้นใหม่ใน [jade_dragon.py](art/jade_dragon.py) พร้อม[ต้นฉบับ Blender](art/jade_dragon.blend) ใช้ 22,296 สามเหลี่ยม วัสดุเดียว กระดูก 47 ข้อ ลายเกล็ด 512 × 512 วาดด้วยสคริปต์เดียวกัน
- การเลื้อยของมังกรและกล้องคัตซีนอยู่ใน [dragon_spirit.gd](game/scripts/dragon_spirit.gd) และ [ultimate.gd](game/scripts/ultimate.gd) ภาพ guan-yu-ultimate.png มาจากวิดีโอ Godot เสียงเครื่องสาย ระฆัง กลอง และเสียงง้าวใน [dragon.wav](game/assets/audio/dragon.wav) สังเคราะห์จาก [score.py](art/score.py)
- การจัดวาง HUD อ้างอิงภาพหน้าจอเกม MMO ที่ผู้ใช้แนบ ไอคอน 21 ชิ้นปั้นและเรนเดอร์ด้วย Blender ใน [icons.py](art/icons.py) โดยใช้ง้าว หน้ากวนอู และมังกรหยกจากโมเดลของเกม รวมเป็น[แผ่นเดียว](game/assets/interface/icons.png) ไม่ได้คัดลอกจากเกมต้นทาง
- มาตรวัด ไอคอนและแผนที่วาดใน [hud.gd](game/scripts/hud.gd) กับ [map.gd](game/scripts/map.gd) ภาพใน [docs/screenshots](docs/screenshots/) จับจาก Web export ของเกม ยกเว้น[ภาพบอส](docs/screenshots/boss.png)ที่จับจาก Godot ภาพคัตซีนด้านบนกับ [ภาพท่าถือง้าว](docs/screenshots/guan-yu-portrait.png) และ [ภาพโมเดลสามด้าน](docs/screenshots/guan-yu-turnaround.png) เรนเดอร์ด้วย [turnaround.py](art/turnaround.py) ใน Blender, [ภาพรวมชาวเมือง](docs/screenshots/townsfolk.png) เรนเดอร์จาก townsfolk.blend ส่วน[ภาพชาวเมืองในเกม](docs/screenshots/townsfolk-ingame.png)กับ[ภาพฉาก](docs/screenshots/scenery.png)และ[ภาพนอกรั้ว](docs/screenshots/outskirts.png) จับจาก Godot
- ยึดคำบรรยาย V1 ใน [PROMPT-new.md](PROMPT-new.md) งาน P1 ไม่มีไฟล์โมเดลหรือเสียงจากเกมอื่น ไม่มีการโหลดฟอนต์ทางเครือข่ายขณะเล่น

## ฟอนต์และเครื่องมือ

| รายการ | ไฟล์และที่มา |
|---|---|
| Noto Sans Thai | [ต้นฉบับจาก Google Fonts](https://github.com/google/fonts/tree/main/ofl/notosansthai) เก็บไฟล์ตัวแปรเดิมโดยย่อชื่อไฟล์เป็น [NotoSansThai.ttf](game/assets/fonts/NotoSansThai.ttf) พร้อม [SIL Open Font License 1.1](game/assets/fonts/OFL.txt) |
| Godot 4 Standard และ Web Templates | [Godot Engine](https://godotengine.org/license/) แสดงข้อความสิทธิ์ที่อ่านจาก Engine และไฟล์ OFL ผ่านเมนู ตั้งค่า → เครดิต |
| Blender 5.3.1 | สร้างไฟล์ต้นฉบับ โมเดลและคลิปท่าทาง ใช้เฉพาะขั้นตอนทำงานศิลป์ |
| Python 3 | ตัวเปิดเว็บในเครื่องใช้ standard library |
| Playwright และ Chromium | ใช้ตอนทดสอบเว็บเท่านั้น |

เอกสารนี้บันทึกที่มาของงานสำหรับ P1 สิทธิ์ของโค้ดและไฟล์เดิมใน `legacy/` คงเดิม
