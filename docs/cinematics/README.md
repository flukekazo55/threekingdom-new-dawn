# พรีวิวท่าจากโครงกระดูกจริง

รันที่รากโปรเจกต์ ชื่อท่าต้องตรงกับ [รายชื่อคลิป](../animation/README.md) เช่น

```sh
python3 tools/animation/check.py --render Attack --preset preview
```

บรรทัดแรกจะแสดงโฟลเดอร์ใหม่ใต้ .ai/tmp นำพาธนั้นมาเป็นค่า frames ป้อนคำสั่งต่อไปนี้แล้ววางพาธเมื่อระบบรอรับค่า

```sh
read -r frames
python3 tools/video/preview.py encode "$frames" --preset preview
python3 tools/video/preview.py check "$frames/preview.mp4"
```

เลือก preview สำหรับ 1280 × 720 หรือ review สำหรับ 1920 × 1080 ทั้งคู่ใช้ 30 FPS ตาม [.ai/config/render-presets.json](../../.ai/config/render-presets.json) โปรแกรมตรวจลำดับ PNG เข้ารหัส H.264 แบบไม่มีเสียง และถอดรหัสกลับเพื่อนับเฟรม โปรแกรมไม่เขียนทับ MP4 เดิม

ตรวจช่วงเตรียม ฟัน และคืนท่ารวมทั้งเฟรมก่อนตัดกล้อง เทียบเวลารวมกับจำนวนเฟรมหารด้วย FPS ดูการหลุดกรอบและการซ้อนกันของง้าวกับมือ พรีวิวนี้เป็นฉากสตูดิโอใน Blender ต้องตรวจกล้องและเอฟเฟกต์ในเกมแยกอีกครั้ง

## คัตซีนง้าวมังกรเขียวใน Godot

กด U ในเกมหรือเลือก ฝึกง้าว → ดูท่าไม้ตาย ข้ามด้วย Esc หรือแตะจอ ตัวละครและฉากจริงหยุดชั่วคราวและกลับสู่จุดเดิม คัตซีนใช้ฉากแยก [Ultimate.tscn](../../game/scenes/Ultimate.tscn) ประกอบกับโครงกระดูก General และเพลงที่บรรเลงด้วยเครื่องดนตรีอัดจริงจาก art/score.py

| เวลา (วินาที) | ภาพและท่าทาง |
|---|---|
| 0–2.40 | เคลื่อนกล้องตามกวนอูเดินเข้าสู่ตลาดยามเย็น |
| 2.40–3.00 | เจาะสายตาก่อนออกง้าว |
| 3.00–5.45 | กวาด ฟันย้อน แล้วผ่าลง |
| 5.45–8.13 | ยกง้าวช้า มังกรวนรอบตัว แสงเปลี่ยนเป็นสีหยก |
| 8.13–9.54 | มังกรพุ่งตามแนวฟัน วงพลังแผ่บนพื้น |
| 9.54–12.00 | ยกง้าวชนะศึกและปิดภาพ |

บันทึกด้วย Godot 4.8 Standard แบบมี GPU และ FFmpeg ที่รองรับ H.264 ใช้ตัวแปร GODOT ตาม README ที่รากโครงการ ไฟล์ผลลัพธ์ไม่อยู่ใน Git

```sh
mkdir -p .ai/tmp build
"$GODOT" --path game --resolution 1280x720 --disable-vsync --fixed-fps 30 --write-movie "$PWD/.ai/tmp/jade.avi" --quit-after 360 res://scenes/Ultimate.tscn
FFMPEG=$(python3 -B -c 'import sys; sys.path.insert(0, "tools/skills"); import manage; manage.isolate(); print(manage.ffmpeg())')
"$FFMPEG" -n -i .ai/tmp/jade.avi -i game/assets/audio/music_dragon.ogg -i game/assets/audio/film.ogg -filter_complex "[1:a][2:a]amix=2:normalize=0[sound]" -map 0:v:0 -map "[sound]" -vf 'scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -c:v libx264 -crf 16 -preset fast -c:a aac -b:a 192k -movflags +faststart build/GuanYu-GoldenCrown.mp4
python3 tools/video/preview.py check build/GuanYu-GoldenCrown.mp4
```

ตรวจ 360 เฟรมที่ถอดรหัสจริงและดูภาพหลายช่วงโดยเฉพาะตอนปล่อยพลัง หากหน้าต่างถูกบัง ค่าเฟรมที่สรุปในบันทึกของ Godot อาจต่างจากจำนวนเฟรมในไฟล์
