# ที่มาของภาพและฟอนต์

## งานสำหรับเดโม P1

- กวนอูเกราะมังกร SD อ้างอิงภาพหน้า หลัง ด้านข้าง และง้าวที่ผู้ใช้แนบเมื่อ 22 ธันวาคม 2026 สร้างรูปทรงใน [สคริปต์ Blender](art/guan_yu.py) วาดแผ่นสีและลายมังกร 1024 × 1024 ด้วย [atlas.py](art/atlas.py) ภาพอ้างอิงไม่ได้ถูกนำไปแปะบนโมเดลหรือใช้ขณะเล่น
- [ต้นฉบับ Blender](art/guan_yu.blend) และ [GLB สำหรับ Godot](game/assets/heroes/guan_yu.glb) มีตัวละคร 7,912 สามเหลี่ยม อาวุธ 1,728 สามเหลี่ยม วัสดุสองชนิด โครงกระดูก 27 ข้อและ 15 คลิปจาก [motions.py](art/motions.py) ผูกมือทั้งสองข้างกับด้ามง้าว รอยฟันตามตำแหน่งคมง้าวใน [guan_yu.gd](game/scripts/guan_yu.gd)
- ผู้ดูแลคลังและผู้ส่งสารรุ่นแรกสร้างด้วยรูปทรงพื้นฐานใน [figure.gd](game/scripts/figure.gd) ท่าหายใจ กะพริบตา และแกว่งแขนขาคำนวณในเกม
- บ้าน โรงน้ำชา บ่อ ต้นไม้ รั้ว ประตู ทุ่งต้นอ้อ เกวียนและธงสร้างใน [world.gd](game/scripts/world.gd) ใช้ตัวช่วยรวมรูปทรง [primitives.gd](game/scripts/primitives.gd)
- ย่านตลาด ชาวเมืองและหอคอยใน [street.gd](game/scripts/street.gd) เป็นฉากสมมติที่ออกแบบให้เข้ากับเกมสามก๊ก
- มังกรสามมิติและกล้องคัตซีนสร้างใน [dragon_spirit.gd](game/scripts/dragon_spirit.gd) และ [ultimate.gd](game/scripts/ultimate.gd) ภาพ guan-yu-ultimate.png มาจากวิดีโอ Godot เสียงเครื่องสาย ระฆัง กลอง และเสียงง้าวใน [dragon.wav](game/assets/audio/dragon.wav) สังเคราะห์จาก [score.py](art/score.py)
- มาตรวัด ไอคอนและแผนที่วาดใน [hud.gd](game/scripts/hud.gd) กับ [map.gd](game/scripts/map.gd) ภาพใน [docs/screenshots](docs/screenshots/) จับจาก Web export ของเกม ยกเว้นภาพคัตซีนด้านบนและ [ภาพโมเดลสามด้าน](docs/screenshots/guan-yu-turnaround.png) เรนเดอร์ด้วย [turnaround.py](art/turnaround.py) ใน Blender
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
