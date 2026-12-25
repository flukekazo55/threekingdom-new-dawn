# ที่มาของภาพและฟอนต์

## งานสำหรับเดโม P1

- ทรงง้าวอ้างอิงสัดส่วนจากรูปที่ผู้ใช้แนบเมื่อ 22 ธันวาคม 2026 สร้างรูปทรงและสีใหม่ด้วยโค้ด ไม่ได้นำไฟล์รูปหรือลายสลักมาใช้ในเกม
- กวนอูเกราะทอง SD อ้างอิงภาพการ์ดกวนอูที่ผู้ใช้แนบล่าสุด ออกแบบผ้าคลุมด้านหลังโดยคงลายมังกรจากโมเดลรุ่นก่อน สร้างรูปทรงใน [สคริปต์ Blender](art/guan_yu.py) วาดแผ่นสีและลายมังกร 1024 × 1024 ด้วย [atlas.py](art/atlas.py) ภาพอ้างอิงไม่ได้ถูกนำไปแปะบนโมเดลหรือใช้ขณะเล่น
- [ต้นฉบับ Blender](art/guan_yu.blend) และ [GLB สำหรับ Godot](game/assets/heroes/guan_yu.glb) มีตัวละคร 7,602 สามเหลี่ยม ผ้าคลุม 1,128 สามเหลี่ยม อาวุธ 2,108 สามเหลี่ยม วัสดุสองชนิด โครงกระดูก 34 ข้อและ 15 คลิปจาก [motions.py](art/motions.py) ผูกมือทั้งสองข้างกับด้ามง้าว รอยฟันตามตำแหน่งคมง้าวใน [guan_yu.gd](game/scripts/guan_yu.gd)
- ผู้ดูแลคลัง คนขายสามร้าน และชาวเมืองสี่คนออกแบบขึ้นใหม่ใน [townsfolk.py](art/townsfolk.py) ด้วยเครื่องมือปั้น [townsfolk_kit.py](art/townsfolk_kit.py) มี[ต้นฉบับ Blender](art/townsfolk.blend) และ [GLB](game/assets/townsfolk/townsfolk.glb) ตัวละ 6,162–7,873 สามเหลี่ยม ใช้โครงกระดูก แผ่นลาย 1024 × 512 และวัสดุชุดเดียวกัน 13 คลิป แผ่นลายวาดด้วยสคริปต์ ผ้าพลิ้วด้วย [townsfolk.gdshader](game/shaders/townsfolk.gdshader)
- โจรโพกผ้าเหลืองสามแบบกับลูกธนูออกแบบขึ้นใหม่ใน [bandits.py](art/bandits.py) มี[ต้นฉบับ Blender](art/bandits.blend) และ [GLB](game/assets/bandits/bandits.glb) ตัวละ 8,004–9,996 สามเหลี่ยม และเตียวก๊ก 12,314 สามเหลี่ยมกับยันต์ไฟ เตียวก๊กอ้างอิงภาพการ์ดที่ผู้ใช้แนบเมื่อ 22 ธันวาคม 2026 ปั้นและวาดลายใหม่ทั้งหมด ไม่ได้นำไฟล์ภาพมาใช้ ใช้โครงกระดูก แผ่นลาย และเครื่องมือปั้นชุดเดียวกับชาวเมือง 24 คลิป
- ทหารตั๋งโต๊ะสามแบบ ([hulao.py](art/hulao.py)) และม้าเซ็กเธาว์ ([red_hare.py](art/red_hare.py)) ออกแบบขึ้นใหม่ด้วยเครื่องมือปั้นชุดเดียวกับชาวเมือง 6,824–8,955 สามเหลี่ยม ไม่มีภาพอ้างอิง ด่านและคบไฟอยู่ใน [scenery.py](art/scenery.py) ภาพของด่านจับจาก Chromium
- ลิโป้ ([lu_bu.py](art/lu_bu.py)) อ้างอิงภาพการ์ดลิโป้ที่ผู้ใช้แนบเมื่อ 25 ธันวาคม 2026 ปั้นขึ้นใหม่ทั้งตัวด้วยสัดส่วนและลายเส้นหน้าแบบกวนอู 23,056 สามเหลี่ยม ภาพอ้างอิงไม่ได้ถูกใส่ในเกม [ภาพเทียบกับกวนอู](docs/screenshots/lu-bu-comparison.png) เรนเดอร์จาก Blender
- ทหารเรือโจโฉสามแบบ ([fleet.py](art/fleet.py)) 7,446–8,510 สามเหลี่ยม และเตียวเลี้ยว ([liao.py](art/liao.py)) 12,600 สามเหลี่ยม ออกแบบขึ้นใหม่ด้วยเครื่องมือปั้นชุดเดียวกัน ไม่มีภาพอ้างอิง เรือธง เรือรบ เสากระโดง และธงอยู่ใน [ships.py](art/ships.py) น้ำ ไฟ และรอยไหม้คำนวณใน [river.gdshader](game/shaders/river.gdshader) กับ [ember.gdshader](game/shaders/ember.gdshader) [ภาพเทียบเตียวเลี้ยวกับกวนอู](docs/screenshots/zhang-liao-comparison.png) เรนเดอร์จาก Blender ภาพอื่นของผาแดงจับจาก Chromium โดยภาพช่วงดาบกับ red-cliffs.png ใช้รุ่นทดสอบที่ปราณเต็มและให้บอสเหลือเลือดครึ่งเดียวตั้งแต่ต้น
- ตา คิ้ว ปาก และขากรรไกรของทุกตัวเป็นกระดูกในโมเดล ขยับด้วยโค้ดใน [face.gd](game/scripts/face.gd) ซึ่งอ่านรูปปากจากสระและตัวสะกดของบทพูดภาษาไทย ไม่มีไฟล์เสียงพากย์
- เพลงและเสียงทั้งหมดดูหัวข้อ [เสียง](#เสียง)
- บ้าน โรงน้ำชา หอคอย เจดีย์ ประตู กำแพง ร้านค้า บ่อน้ำ ต้นไม้ หญ้า ต้นอ้อ เกวียน ธง ค่ายโพกผ้าเหลือง (รั้วไม้แหลม ประตู กระโจม แท่นบูชา คบไฟ กลอง) ฉากนอกรั้ว (สน ไผ่ พุ่มไม้ หมู่ไม้ไกล เขาหิน กระท่อม) และของประกอบฉากออกแบบขึ้นใหม่ใน [scenery.py](art/scenery.py) ด้วยเครื่องมือ [scenery_kit.py](art/scenery_kit.py) มี[ต้นฉบับ Blender](art/scenery.blend) และ [GLB](game/assets/scenery/scenery.glb) ลายพื้นผิว 12 ชนิด [surfaces.png](game/assets/scenery/surfaces.png) แผนที่ความนูน และ [noise.png](game/assets/scenery/noise.png) วาดด้วยสคริปต์เดียวกัน ไม่ได้ใช้ภาพถ่ายหรือไฟล์จากที่อื่น
- ตำแหน่งวาง ขอบชน และพื้นดินอยู่ใน [world.gd](game/scripts/world.gd) ลม ท้องฟ้า ภูเขา น้ำ เงาสัมผัสพื้น กลีบดอกท้อและไอน้ำคำนวณใน [game/shaders](game/shaders/)
- การจัดย่านตลาด หอคอย และเส้นทางเดินของชาวเมืองอยู่ใน [street.gd](game/scripts/street.gd) เป็นฉากสมมติที่ออกแบบให้เข้ากับเกมสามก๊ก
- เตียวหุยอ้างอิงภาพเต็มตัวที่ผู้ใช้แนบ ทวนอสรพิษอ้างอิงภาพทวนอีกภาพ ปั้นใหม่ทั้งหมดใน [zhang_fei.py](art/zhang_fei.py) ([ต้นฉบับ Blender](art/zhang_fei.blend), [GLB](game/assets/heroes/zhang_fei.glb)) ตัวละคร 22,606 สามเหลี่ยม ทวน 4,584 สามเหลี่ยม 16 คลิป ใช้โครงกระดูกและโค้ดควบคุมร่วมกับกวนอู
- [แท่งหิน ก้อนหิน และรอยแตก](game/assets/spirits/quake.glb) ในไม้ตายเตียวหุยสร้างจาก [quake.py](art/quake.py) รวมราว 21,000 สามเหลี่ยมตอนแสดงครบ เสียงคัตซีน [film_spear.ogg](game/assets/audio/film_spear.ogg) มาจาก [score.py](art/score.py) ภาพหน้าเลือกขุนพลมาจาก [portraits.py](art/portraits.py)
- จูล่งและทวนมังกรหยกปั้นใน [zhao_yun.py](art/zhao_yun.py) ตามภาพที่ผู้ใช้แนบเมื่อ 24 ธันวาคม 2026 ระบายสีด้านแบบเดียวกับกวนอูด้วยสีจุดยอด ใช้วัสดุเดียวและแผ่นลาย TownPatterns 1024 × 512 ร่วมกับชาวเมือง ไม่มีไฟล์ภาพอ้างอิงในเกม [ต้นฉบับ Blender](art/zhao_yun.blend) และ [GLB](game/assets/heroes/zhao_yun.glb) มีตัวละคร 22,839 สามเหลี่ยม ทวน 5,068 สามเหลี่ยม และ 16 คลิป ใช้โครงกระดูกและโค้ดควบคุมร่วมกับกวนอู
- [ภาพจูล่งสามมุม](docs/screenshots/zhao-yun-turnaround.png) เรนเดอร์จากท่า Idle ใน Blender ส่วน[ภาพเทียบสามขุนพล](docs/screenshots/zhao-yun-comparison.png) เรนเดอร์จาก Blender [ภาพไม้ตาย](docs/screenshots/zhao-yun-ultimate.png) จับจาก Chromium ภาพเลือกตัวและไอคอนเรนเดอร์ด้วย [portraits.py](art/portraits.py) กับ [icons.py](art/icons.py)
- [เงาจูล่ง แสงทวน และกลีบดอกไม้](game/assets/spirits/lances.glb) ในไม้ตายสร้างจาก [lances.py](art/lances.py) ขยับด้วย [lance_spirit.gd](game/scripts/lance_spirit.gd) เสียงคัตซีน [film_lance.ogg](game/assets/audio/film_lance.ogg) มาจาก [score.py](art/score.py)
- [มังกรหยก](game/assets/spirits/jade_dragon.glb) ปั้นขึ้นใหม่ใน [jade_dragon.py](art/jade_dragon.py) พร้อม[ต้นฉบับ Blender](art/jade_dragon.blend) ใช้ 22,296 สามเหลี่ยม วัสดุเดียว กระดูก 47 ข้อ ลายเกล็ด 512 × 512 วาดด้วยสคริปต์เดียวกัน
- การเลื้อยของมังกรและกล้องคัตซีนอยู่ใน [dragon_spirit.gd](game/scripts/dragon_spirit.gd) และ [ultimate.gd](game/scripts/ultimate.gd) ภาพ guan-yu-ultimate.png มาจากวิดีโอ Godot เพลงของคัตซีนอยู่ใน [music_dragon.ogg](game/assets/audio/music_dragon.ogg) จาก [score.py](art/score.py)
- การจัดวาง HUD อ้างอิงภาพหน้าจอเกม MMO ที่ผู้ใช้แนบ ไอคอน 21 ชิ้นปั้นและเรนเดอร์ด้วย Blender ใน [icons.py](art/icons.py) โดยใช้ง้าว หน้ากวนอู และมังกรหยกจากโมเดลของเกม รวมเป็น[แผ่นเดียว](game/assets/interface/icons.png) ไม่ได้คัดลอกจากเกมต้นทาง
- มาตรวัด ไอคอนและแผนที่วาดใน [hud.gd](game/scripts/hud.gd) กับ [map.gd](game/scripts/map.gd) ภาพใน [docs/screenshots](docs/screenshots/) จับจาก Web export ของเกม ยกเว้น[ภาพบอส](docs/screenshots/boss.png)ที่จับจาก Godot ภาพคัตซีนด้านบนกับ [ภาพท่าถือง้าว](docs/screenshots/guan-yu-portrait.png) และ [ภาพโมเดลสามด้าน](docs/screenshots/guan-yu-turnaround.png) เรนเดอร์ด้วย [turnaround.py](art/turnaround.py) ใน Blender, [ภาพรวมชาวเมือง](docs/screenshots/townsfolk.png) เรนเดอร์จาก townsfolk.blend ส่วน[ภาพชาวเมืองในเกม](docs/screenshots/townsfolk-ingame.png)กับ[ภาพฉาก](docs/screenshots/scenery.png)และ[ภาพนอกรั้ว](docs/screenshots/outskirts.png) จับจาก Godot
- ยึดคำบรรยาย V1 ใน [PROMPT-new.md](PROMPT-new.md) งาน P1 ไม่มีไฟล์โมเดลหรือเสียงจากเกมอื่น ไม่มีการโหลดฟอนต์ทางเครือข่ายขณะเล่น

## ฟอนต์และเครื่องมือ

| รายการ | ไฟล์และที่มา |
|---|---|
| Noto Sans Thai | [ต้นฉบับจาก Google Fonts](https://github.com/google/fonts/tree/main/ofl/notosansthai) เก็บไฟล์ตัวแปรเดิมโดยย่อชื่อไฟล์เป็น [NotoSansThai.ttf](game/assets/fonts/NotoSansThai.ttf) พร้อม [SIL Open Font License 1.1](game/assets/fonts/OFL.txt) |
| Godot 4 Standard และ Web Templates | [Godot Engine](https://godotengine.org/license/) แสดงข้อความสิทธิ์ของ Godot และไลบรารีทุกตัวที่อ่านจาก Engine กับไฟล์ OFL ผ่านเมนู ตั้งค่า → เครดิต |
| Blender 5.3.1 | สร้างไฟล์ต้นฉบับ โมเดลและคลิปท่าทาง ใช้เฉพาะขั้นตอนทำงานศิลป์ |
| Python 3 | ตัวเปิดเว็บในเครื่องใช้ standard library |
| Playwright และ Chromium | ใช้ตอนทดสอบเว็บเท่านั้น |

เอกสารนี้บันทึกที่มาของงานสำหรับ P1 สิทธิ์ของโค้ดและไฟล์เดิมใน `legacy/` คงเดิม

## เสียง

ไฟล์ใน [game/assets/audio](game/assets/audio/) และไฟล์เสียงของด่านใน [hulao](game/assets/hulao/) กับ [chibi](game/assets/chibi/) ทำจากเสียงอัดจริงที่ผู้สร้างเผยแพร่แบบ CC0 ตรวจหน้าสัญญาอนุญาตของทุกแหล่งซ้ำล่าสุดเมื่อ 25 ธันวาคม 2026 รายชื่อผู้สร้างแสดงในเกมจาก [credits.txt](game/assets/credits.txt) เมื่อเพิ่มเสียงให้เพิ่มชื่อที่นั่นด้วย

- เพลงเมือง ทุ่ง ค่าย ด่านเฮาโลก๋วน สู้ลิโป้ ผาแดง สู้เตียวเลี้ยว รบ คัตซีน และเสียงชนะ แพ้ แตรศึก แต่งขึ้นใหม่ใน [score.py](art/score.py) บรรเลงด้วยเครื่องดนตรีที่อัดจริงจาก [Versilian Community Sample Library](https://github.com/sgossner/VCSL) และ [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) พิณในเพลงคือดั่นจัญของเวียดนามซึ่งเสียงใกล้กู่เจิง
- เพลงบอสคือ [Epic Boss Battle](https://opengameart.org/content/boss-battle-music) ของ Juhani Junkala (SubspaceAudio) ตัดเหลือห้องที่ 18–36 แล้วปรับความดัง
- เอฟเฟกต์และเสียงบรรยากาศซ้อนหลายชั้นใน [effects.py](art/effects.py) เสียงลมจากคมง้าวและลมบรรยากาศบางส่วนสังเคราะห์ ที่เหลือมาจาก OpenGameArt และ Freesound (เสียงม้า ตรวจสัญญาอนุญาต 25 ธันวาคม 2026)

| ใช้กับ | แหล่ง | ผู้สร้าง |
|---|---|---|
| ปัดป้อง ฟันโดน | [Medieval weapon impacts](https://opengameart.org/content/medieval-sound-effects-weapon-impacts) | Ben Jaszczak, Brian Nelson |
| ฟัน ปัดป้อง | [20 Sword Sound Effects](https://opengameart.org/content/20-sword-sound-effects-attacks-and-clashes) | StarNinjas |
| ฟันโดน | [37 hits/punches](https://opengameart.org/content/37-hitspunches), [Impact](https://opengameart.org/content/impact) | Independent.nu, qubodup |
| เสียงคน | [Male Grunt/Yelling sounds](https://opengameart.org/content/male-gruntyelling-sounds) เลือกใช้แบบ CC0 | HaelDB |
| ฝีเท้า รวมฝีเท้าบนพื้นเรือ | [Fantozzi's Footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone), [Different steps](https://opengameart.org/content/different-steps-on-wood-stone-leaves-gravel-and-mud) | Fantozzi, TinyWorlds |
| คำราม มังกร | [Deep Monster Roar](https://opengameart.org/content/cc0-deep-monster-roar), [80 CC0 creature SFX](https://opengameart.org/content/80-cc0-creature-sfx) | trazzz123, rubberduck |
| ม้าร้อง | [Renill de cavall / Horse Neigh](https://freesound.org/s/826753/), [Horse](https://freesound.org/s/521246/) | Salsero_classic, poodaddy69 |
| ม้าควบ | ไฟล์ ground.mp3 ใน [Horse gallop on different surfaces](https://opengameart.org/node/167525) ซึ่งมาจาก [Single Horse Galopp](https://freesound.org/s/564628/) ใช้เฉพาะไฟล์นี้เพราะ credits.txt ในชุดระบุว่าเป็น CC0 ส่วนหน้าเว็บขึ้น CC-BY 4.0 ตามไฟล์อื่นในชุด | D4XX |
| ฟ้าผ่า | [rain and thunders](https://opengameart.org/content/rain-and-thunders) | kindland |
| เกราะ ผ้า เหรียญ ยา | [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack) | artisticdude |
| ไม้ โลหะ กระดาษ น้ำข้างเรือ | [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx), [metal and wood](https://opengameart.org/content/100-cc0-metal-and-wood-sfx), [water](https://opengameart.org/content/40-cc0-water-splash-slime-sfx) | rubberduck |
| ไฟ นก ลม | [Fire Crackling](https://opengameart.org/content/fire-crackling), [Birds and Wind](https://opengameart.org/content/birds-and-wind-ambient-birds-wind-and-synth), [Forest Ambience](https://opengameart.org/content/forest-ambience) | AntumDeluge, Spring Spring, TinyWorlds |

สร้างใหม่ทั้งหมด: ติดตั้ง numpy กับ scipy ใน .ai/venv แล้วรัน `.ai/venv/bin/python art/effects.py` และ `.ai/venv/bin/python art/score.py` ต้นฉบับดาวน์โหลดเองลง .ai/cache/sound (ราว 2 GB ไม่เก็บใน Git)
