const $=id=>document.getElementById(id);
const names=['เล่าปี่','กวนอู','เตียวหุย'];
const hints=['','พักและฟื้นฟูทีม','คุยกับหญิงชรา','พาหลานกลับหมู่บ้าน','ตัดเชือกหอกลอง',
  'ทำลายแท่นพิธี','เปิดหีบ','ซื้อซาลาเปา 10 เหรียญ','กำจัดศัตรูที่เฝ้าจุดนี้ก่อน'];
const places=[
  ['สวนท้อ',0,0],['หญิงชรา',10,0],['ร้านซาลาเปา',15,-3],['หีบ',23,4],
  ['ยุ้งฉาง',31,-9],['หอกลอง',31,9],['สะพาน',48,0],['จุดพัก',59,0],['แท่นพิธี',79,0],
];
const equipment=['กระบี่หยกคู่','ง้าวเหล็ก','ทวนอสรพิษ','เกราะหวาย','จี้กลีบท้อ'];
const itemName=id=>id>=10?names[id-10]+' · 10 ตรา':equipment[id%5]+(id>=5?' ★':'');
const flags=['','ช่วยหลานที่ยุ้งฉาง','ตัดเชือกหอกลอง'];
const skillKeys=['E','Q','R'];
const coords=(x,y)=>'left:'+((x+11)/96*100)+'%;top:'+((y+16)/32*100)+'%';

export function journal(game) {
  $('map').innerHTML=places.map(([name,x,y],i)=>
    '<span style="'+coords(x,y)+(i%2?';margin-top:1.8rem':'')+'">'+name+'</span>').join('')+'<i id="you"></i>';
  let selected=0, message='', expires=0, stamp='';
  const say=text=>{ message=text; expires=performance.now()+2800; };
  function handle(e,b) {
    const panel={Tab:'details',KeyI:'inventory',KeyM:'atlas',KeyH:'inn'}[e.code];
    if (panel || e.code==='Escape') {
      for (const name of ['details','inventory','atlas','inn'])
        $(name).hidden=panel===name?!$(name).hidden:true;
      return true;
    }
    if (!$('inn').hidden && ['KeyJ','KeyK','KeyC','KeyP'].includes(e.code)) {
      const practice=e.code==='KeyP';
      const count=e.code==='KeyC'?0:e.code==='KeyJ'?1:10;
      const result=game.recruit(count,practice);
      $('result').textContent=result.error || (count===0?'ได้รับตำราฝึก 1 เล่ม':
        (practice?'ทดลอง · ไม่บันทึก　':'ได้รับ　')+result.items.map(itemName).join('　'));
      return true;
    }
    if (e.code==='KeyF') {
      const ok=game.button(11);
      const lines=['','พักฟื้นแล้ว','หญิงชรา · หลานข้าไปส่งข้าวที่ยุ้งฉาง ช่วยตามเขากลับมาที',
        'หลานปลอดภัยแล้ว · ร้านซาลาเปาเปิดในหมู่บ้าน','เชือกขาดแล้ว · กองหนุนจะไม่มาที่สะพาน',
        'เตียวก๊กล่าถอย · ได้รับรางวัลบทแรก','พบเหรียญ แร่ ตำรา และตั๋ว 8 ใบ','ได้รับซาลาเปา'];
      say(ok?lines[b.interaction]:b.interaction===7?'เหรียญไม่พอ':b.interaction===8?hints[8]:'เข้าใกล้เป้าหมายแล้วกด F เมื่อปลอดภัย');
      return true;
    }
    if (e.code==='KeyB') {say(game.button(12)?'ใช้ซาลาเปาแล้ว':'พลังชีวิตเต็มหรือซาลาเปาหมด');return true}
    if ($('inventory').hidden) return false;
    if (e.code==='ArrowUp' || e.code==='ArrowDown') {
      selected=(selected+(e.code==='ArrowUp'?7:1))%8;
      return true;
    }
    if (e.code==='Enter' || e.code==='KeyU') {
      const train=selected>=5;
      const ok=game.manage(train?2:e.code==='KeyU'?1:0,train?selected-5:selected);
      say(ok?'ปรับปรุงสำเร็จ':'ตรวจประเภทอาวุธ ระดับสูงสุด และทรัพยากร');
      return true;
    }
    return false;
  }
  function render(b) {
    const s=b.story, m=s.events;
    const boss=b.enemies[10];
    $('place').textContent=b.x<11?'สวนท้อหลังหมู่บ้าน':b.x<21?'หมู่บ้านริมน้ำ':b.x<41?'สองฝั่งลำน้ำ':
      b.x<56?'สะพานธงขาด':b.x<68?'จุดพักเชิงเขา':'แท่นพิธีบนเขา';
    $('task').textContent=m&16?'เมื่อฟ้าสาง':m&8?'หยุดพิธีธงเหลือง':m&6?'ฝ่าสะพานธงขาด':m&1?'สองฝั่งลำน้ำ':'สามใจหนึ่งคำสัตย์';
    if(m&1) $('goal').textContent=m&16?(!(m&2)?flags[1]:!(m&4)?flags[2]:'สำเร็จบทแรก · สำรวจต่อได้'):
      m&8?(boss.hp?'ปราบเตียวก๊กที่ปลายทาง':'กด F ที่แท่นเพื่อยุติพิธี'):
      m&6?'ปราบทหารบนสะพานทั้งหมด':'ช่วยหลานฝั่งซ้าย หรือตัดเชือกฝั่งขวา';
    $('guide').textContent=m&1?'M แผนที่　·　I สัมภาระ　·　H โรงเตี๊ยม':'กด F คุยกับหญิงชราที่ประตูสวน';
    $('notice').textContent=b.saveError || (performance.now()<expires ? message :
      b.interaction ? (b.interaction===8?'':'F　')+hints[b.interaction]:'');
    $('level').textContent='Lv. '+b.level+'　·　ซาลาเปา '+s.buns;
    if (!$('inn').hidden) {
      $('purse').textContent='ตั๋ว '+s.tickets+' ใบ　·　อีก '+(30-s.pity)+' ครั้งถึงการันตี　·　ตราฝึก '+s.stamps+'　·　ตำรา '+s.books;
      $('history').textContent=s.history.map((id,i)=>(i+1)+'. '+itemName(id)).reverse().join('　') || 'ยังไม่เคยสุ่ม';
    }
    if (!$('atlas').hidden) {
      $('you').style.cssText=coords(b.x,b.y);
      $('progress').textContent=['รับคำขอ','ช่วยหลาน','ตัดเชือก','ชนะที่สะพาน','จบบท','เปิดหีบ']
        .map((text,i)=>(m&(1<<i)?'✓ ':'○ ')+text).join('　');
    }
    if ($('inventory').hidden) return;
    const id=b.team[b.active].id;
    const now=JSON.stringify([id,s,selected]);
    if(stamp===now) return;
    stamp=now;
    $('resources').textContent=names[id]+'　Lv. '+b.level+'　EXP '+s.xp+'　เหรียญ '+s.coins+'　แร่ '+s.ore+
      '　ตำรา '+s.books+'　ตั๋ว '+s.tickets;
    $('gear').innerHTML=equipment.concat(skillKeys).map((label,i)=>{
      const item=i<5, n=item?s.ranks[i]:s.lessons[id*3+i];
      const max=item?3:2;
      const who=item && s.owners[i]>=0?names[s.owners[i]]:item?'กระเป๋า':names[id];
      const rarity=s.history.includes(i+5)?10:s.history.includes(i)?3:0;
      const title=item?label+(rarity===10?' ★':rarity?' ◆':'')+' +'+n:'สกิล '+label+' ขั้น '+(n+1);
      const effect=item?i===4?'ฟื้นฟูเพิ่ม':i===3?'ลดความเสียหาย':'โจมตีเพิ่ม':i===6?'ความเร็วฟื้น Q':'ความเสียหายเพิ่ม';
      const value=item?(i===4?15:10)+5*n+rarity:15*n;
      const cost=item?25*(n+1)+' เหรียญ / '+(n+1)+' แร่':'1 ตำรา';
      const next=n===max?'สูงสุด':'→ '+(value+(item?5:15))+'%　'+cost;
      return '<div class="'+(selected===i?'picked':'')+'"><b>'+title+'</b><span>'+who+'</span><span>'+effect+
        ' '+value+'% '+next+'</span></div>';
    }).join('');
    $('bagHint').textContent=m&1?'↑ ↓ เลือก　·　Enter สวม ย้าย ถอด หรือฝึก　·　U ตีบวก　·　1 2 3 เปลี่ยนคน':'รับคำขอจากหญิงชราที่ประตูเพื่อรับอุปกรณ์เริ่มต้น';
    $('gear').hidden=!(m&1);
  }
  return {handle,render};
}
