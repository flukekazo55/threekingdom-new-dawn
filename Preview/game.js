import * as T from 'three';
import { GLTFLoader } from './loaders/GLTFLoader.js';
import { landscape, trainingTarget } from './garden.js';
import { valley } from './chapter.js';
import { journal } from './journal.js';
import { effects } from './effects.js';
import { simulation } from './simulation.js';

const $ = id => document.getElementById(id);
const names = ['เล่าปี่','กวนอู','เตียวหุย'];
const skills = ['ตราเมตตา','มังกรผ่านทัพ','อสรพิษลากทัพ'];
const ends = ['มอบโล่ทีม','ผ่าเกราะ','สร้างวงไฟ'];
const heroes = ['liu-bei','guan-yu','zhang-fei'];
const specials = ['หงส์ย้อนคืน','จันทร์เสี้ยว','ยันเท้ารับศึก'];
const secondary = ['ร่มเงาสวนท้อ','ตั้งง้าวพิทักษ์','ตะโกนท้ารบ'];
const ultimates = ['หงส์คู่คืนวสันต์','มังกรเขียวผ่าฟ้า','อสรพิษเพลิงคำราม'];
const enemyNames = ['หุ่นฝึก','พลหอก','พลธนู','นายกองโล่เหล็ก','เตียวก๊ก'];
const warnings = ['', 'ระวังหอก!', 'หลบแนวธนู!', 'ระวังโล่กระแทก!','หลบแนวยันต์!'];
const bondNames = ['คุณธรรมคู่คม','ร่วมทุกข์','สองพยัคฆ์','สาบานสวนท้อ'];
const bondEffects = [
  'ง้าวลบตรา คืนพลังให้เล่าปี่ 10 หน่วยต่อการประทับตราหนึ่งครั้ง',
  'เตียวหุยสวนสำเร็จ ฟื้น 5% ให้คนที่เหลือเลือดน้อยสุดตามสัดส่วน',
  'กวนอูตีเป้าที่ติดไฟจากเตียวหุย ลดเกราะเพิ่ม 25%',
  'ใช้ E โดนครบสามคนภายใน 8 วินาที คนจบกำหนดผลประสาน',
];
const pairNames = ['เล่าปี่ + กวนอู','เล่าปี่ + เตียวหุย','กวนอู + เตียวหุย','ครบสามพี่น้อง'];
const toYaw = (x,y) => Math.atan2(y,x);
const place = (obj, point, h=0) => obj.position.set(point.y,h,-point.x);
const seconds = s => s > 0 ? s.toFixed(1)+' วิ' : 'พร้อม';
const meter = (node,value,max) => {node.max=max; node.value=value};
const loader = new GLTFLoader();

async function general(name) {
  const {scene: body, animations} = await loader.loadAsync('char-'+name+'.glb');
  body.traverse(m => {
    if (m.isMesh) {
      m.castShadow=true;
      m.frustumCulled=false;
    }
  });
  const mixer = new T.AnimationMixer(body);
  const clips = Object.fromEntries(animations.map(clip => [clip.name,mixer.clipAction(clip)]));
  clips.Attack.setLoop(T.LoopOnce,1);
  clips.Attack.clampWhenFinished=true;
  let previous, lastTime=0;
  function pose(dt,state,walking,jump) {
    const attacking = [1,2,4,5,6,7,8].includes(state.action);
    const current = attacking ? clips.Attack : walking ? clips.Run : clips.Idle;
    if (current!==previous || (attacking && state.time<lastTime)) {
      previous?.fadeOut(.07);
      current.reset().fadeIn(.06).play();
      previous=current;
    }
    if (attacking) {
      current.paused=true;
      const phase=state.time/state.duration;
      const progress=state.action===7 ? phase*.24 : state.action===6 ? (state.time%.31)/.31 : phase;
      current.time=current.getClip().duration * progress;
    }
    lastTime=state.time;
    mixer.update(dt);
    place(body,state,jump);
    const lean = state.action===3 ? .55*Math.sin(Math.PI*state.time/state.duration) : 0;
    body.rotation.set(lean,Math.PI-toYaw(state.fx,state.fy),0,'YXZ');
  }
  return {body,pose};
}

async function ritualLeader() {
  const root=new T.Group();
  const forms=await Promise.all(['','-gold'].map(async suffix=>{
    const {scene,animations}=await loader.loadAsync('boss-zhang-jiao'+suffix+'.glb');
    scene.scale.setScalar(1.27);
    scene.traverse(m=>{if(m.isMesh) m.frustumCulled=false});
    root.add(scene);
    const mixer=new T.AnimationMixer(scene);
    const clips=Object.fromEntries(animations.map(c=>[c.name,mixer.clipAction(c)]));
    let previous;
    return (dt,foe,active)=>{
      scene.visible=active;
      if(!active) return;
      const clip=foe.warning?(foe.right?clips.ThrowRight:clips.ThrowLeft):clips.Idle;
      if (clip!==previous) {previous?.fadeOut(.06);clip.reset().fadeIn(.05).play();previous=clip}
      if (foe.warning) clip.timeScale=clip.getClip().duration/(foe.right?.58:1.15);
      mixer.update(dt);
    };
  }));
  root.userData.pose=(dt,e)=>forms.forEach((pose,i)=>pose(dt,e,i===e.golden));
  return root;
}

function interfaceFor(camera) {
  $('team').innerHTML=heroes.map((hero,i)=>
    '<div class="member"><div class="portrait"><img alt="" src="'+hero+'-front.png"></div>'+
    '<span class="slot">'+(i+1)+'</span><div class="stats"><em></em><b>'+names[i]+
    '</b><meter></meter><small></small></div></div>').join('');
  const rows=Array.from($('team').children);
  $('roster').innerHTML=heroes.map((hero,id)=>
    '<article><div class="portrait"><img src="'+hero+'-front.png" alt=""></div><div><b>'+names[id]+
    '　·　จ๊ก　·　'+['แสง','ลม','ไฟ'][id]+'</b><small></small><p>คลิกขวา　'+specials[id]+
    '<br>E　'+skills[id]+'<br>Q　'+secondary[id]+'<br>R　'+ultimates[id]+'</p></div></article>').join('');
  $('bonds').innerHTML=bondNames.map((name,i)=>'<article><div><b>'+name+'</b>　'+pairNames[i]+
    '<p>'+bondEffects[i]+'</p></div><small></small></article>').join('');
  const point = new T.Vector3();
  function anchor(element,enemy,h) {
    point.set(enemy.y,h,-enemy.x).project(camera);
    element.hidden=point.z>1 || point.z< -1 || Math.abs(point.x)>1;
    element.style.left=50*(1+point.x)+'%';
    element.style.top=Math.max(10,50*(1-point.y))+'%';
  }
  return b => {
    const o=b.oath, member=b.team[b.active];
    if (!$('details').hidden) {
      for(const m of b.team) {
        const card=$('roster').children[m.id];
        card.querySelector('small').textContent='HP '+Math.ceil(m.hp)+' / '+m.max+'　พลัง '+m.energy;
      }
      b.missing.forEach((missing,i)=>{
        const remaining=[0,b.grief,0,o.cooldown][i];
        $('bonds').children[i].querySelector('small').textContent=missing?
          'ขาด '+names.filter((_,n)=>missing&(1<<n)).join(' · ') : remaining? seconds(remaining):'พร้อม';
      });
    }
    rows.forEach((row,i)=>{
      const m=b.team[i], lit=(o.petals & (1<<m.id))!==0;
      row.classList.toggle('active',i===b.active);
      row.querySelector('em').textContent=lit ? 'โดนแล้ว' : '';
      row.querySelector('small').textContent=m.hp ? 'E '+seconds(m.cd)+'　Q '+seconds(m.q)+'　'+ends[m.id] : 'ล้ม';
      meter(row.querySelector('meter'),m.hp,m.max);
      $('petals').children[i].classList.toggle('lit',lit || o.flash>0);
    });
    const foe=b.enemies[b.lock>=0 ? b.lock : b.nearest];
    if(foe) {
      anchor($('foe'),foe,foe.kind>=3?2.65:2.05);
      $('enemyName').textContent=enemyNames[foe.kind]+(foe.golden?' · ร่างทอง':'');
      $('status').textContent=(foe.break?'เกราะแตก ': '')+(foe.mark?'ตรา ': '')+(foe.burn?'ไฟ':'');
      meter($('enemyLife'),foe.hp,foe.max);
      meter($('guard'),foe.guard,foe.armor);
      $('armor').textContent='เกราะ '+Number(foe.guard.toFixed(1))+' / '+foe.armor;
    } else $('foe').hidden=true;
    if (b.lock>=0) anchor($('reticle'),foe,foe.kind ? 1.56 : 1.64);
    else $('reticle').hidden=true;
    const threat=b.enemies.find(e=>e.warning);
    const atRest=Math.hypot(b.x-b.rest.x,b.y-b.rest.y)<=1.6;
    $('alert').textContent=b.perfect?'หลบสมบูรณ์แบบ  +10':b.parry?'ป้องกันสำเร็จ':
      threat?warnings[threat.kind]:o.flash?'สามใจหนึ่งคำสัตย์  ·  '+ends[o.last]:
      b.rest.flash?'บันทึกจุดพักแล้ว':atRest?'F　พักและฟื้นฟูทีม':b.hurt?'ถูกโจมตี':
      b.action===6?ultimates[member.id]:b.cursed?'เขตคำสาป  ·  ฟื้นฟูลดลงครึ่งหนึ่ง':'';
    const shield=member.shield+b.shared;
    $('general').textContent=names[member.id];
    $('hp').textContent=Math.ceil(member.hp)+' / '+member.max+(shield?'  +'+Math.round(shield):'');
    $('charge').textContent='พลังอัลติ  '+member.energy+' / 100';
    meter($('life'),member.hp,member.max);
    meter($('energy'),member.energy,100);
    $('goal').textContent=o.count ? 'สำเร็จ '+o.count+' ครั้ง  ·  ลองเปลี่ยนคนปิดท่า' : 'ใช้ E ให้โดนครบสามคนภายใน 8 วินาที';
    $('oath').textContent=o.cooldown ? 'ประสานอีกครั้งใน '+seconds(o.cooldown) :
      o.window ? 'กลีบท้อ  ·  เหลือ '+seconds(o.window) : 'สาบานสวนท้อ';
    $('effect').textContent=b.swap ? 'สลับได้ใน '+seconds(b.swap) :
      o.shield ? 'โล่ทีม '+seconds(o.shield) : o.fire ? 'วงไฟ '+seconds(o.fire) : 'ปิดด้วย'+names[member.id]+' · '+ends[member.id];
    $('roll').textContent=b.dodge ? b.dodge.toFixed(1):'หลบ';
    $('skill').textContent=member.cd ? member.cd.toFixed(1):'E';
    $('skill').classList.toggle('waiting',!!member.cd);
    $('attack').textContent=b.action===1 ? 'ฟัน '+b.chain:'ฟัน';
    $('skillName').textContent=skills[member.id];
    $('secondary').textContent=member.q ? member.q.toFixed(1):'Q';
    $('secondary').classList.toggle('waiting',!!member.q);
    $('secondaryName').textContent=secondary[member.id];
    $('ultimate').classList.toggle('ready',member.energy>=100);
    $('ultimate').textContent=member.energy>=100?'R':'R '+member.energy+'%';
    $('special').textContent=b.action===7 ? Math.round(b.time*100)+'%' : member.charged?'เต็ม':specials[member.id];
    $('fieldStatus').textContent=b.sanctuary.time?'เขตฟื้นฟู '+seconds(b.sanctuary.time):
      b.rally?'โล่ท้ารบ '+seconds(b.rally):b.resets?'กลับจุดพัก '+b.resets+' ครั้ง':'';
  };
}

async function run() {
  const scene=new T.Scene(), camera=new T.PerspectiveCamera(50,1,.08,120);
  const canvas=$('world');
  const renderer=new T.WebGLRenderer({canvas,antialias:true});
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  const resize=()=>{
    renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
    renderer.setSize(innerWidth,innerHeight);
    camera.aspect=innerWidth/innerHeight;
    camera.updateProjectionMatrix();
  };
  resize();
  addEventListener('resize',resize);
  const game=await simulation();
  const cast=await Promise.all(heroes.map(general));
  cast.forEach(c=>scene.add(c.body));
  let state=game.step(0,0,0);
  const falling=landscape(scene), fx=effects(scene,state), ui=interfaceFor(camera);
  const world=valley(scene), book=journal(game), leader=await ritualLeader();
  const targets=state.enemies.map(e=>e.kind===4?leader:trainingTarget(e.kind));
  scene.add(...targets);
  const keys=new Set();
  const commands={Digit1:1,Digit2:2,Digit3:3,KeyE:5,ShiftLeft:6,ShiftRight:6,KeyQ:8,KeyR:9};
  let yaw=0, pitch=.255, airborne=0, audio;
  function sound(freq) {
    if (!audio || audio.state!=='running') return;
    const osc=audio.createOscillator(), gain=audio.createGain(), now=audio.currentTime;
    osc.frequency.value=freq;
    gain.gain.setValueAtTime(.08,now);
    gain.gain.exponentialRampToValueAtTime(.0001,now+.34);
    osc.connect(gain).connect(audio.destination);
    osc.start();
    osc.stop(now+.36);
  }
  function enableAudio() {
    audio ??= new AudioContext();
    if (audio.state==='suspended') audio.resume();
  }
  addEventListener('keydown',e=>{
    if (e.code==='Tab') e.preventDefault();
    if (e.repeat) return;
    if (book.handle(e,state)) {
      keys.clear();
      return;
    }
    enableAudio();
    keys.add(e.code);
    if (e.code==='KeyT') {game.restart(); yaw=0; pitch=.255; airborne=0}
    if (e.code==='Space' && !airborne) airborne=.59;
    if (commands[e.code]) {
      if (commands[e.code]===6) updateMovement(0);
      game.button(commands[e.code]);
    }
  });
  addEventListener('keyup',e=>keys.delete(e.code));
  addEventListener('blur',()=>{ keys.clear(); game.button(10); });
  addEventListener('mouseup',e=>{if (e.button===2) game.button(10)});
  canvas.addEventListener('mousedown',e=>{
    e.preventDefault();
    enableAudio();
    if (e.button===1) game.button(0);
    if (e.button===0) game.button(4);
    if (e.button===2) game.button(7);
    if (!document.pointerLockElement) canvas.requestPointerLock?.()?.catch(()=>{});
  });
  canvas.addEventListener('contextmenu',e=>e.preventDefault());
  addEventListener('mousemove',e=>{
    if (document.pointerLockElement!==canvas && !e.buttons) return;
    if (state.lock<0) yaw+=e.movementX*.004;
    pitch=T.MathUtils.clamp(pitch+e.movementY*.003,.08,1);
  });
  let previous=performance.now(), time=0;
  const down=key=>Number(keys.has('Key'+key));
  function updateMovement(dt) {
    const forward=down('W')-down('S'), side=down('D')-down('A');
    return game.step(dt,forward*Math.cos(yaw)-side*Math.sin(yaw),forward*Math.sin(yaw)+side*Math.cos(yaw));
  }
  function frame(now) {
    const dt=Math.min(.1,Math.max(0,(now-previous)/1000));
    previous=now;
    time+=dt;
    const forward=down('W')-down('S'), side=down('D')-down('A');
    const next=updateMovement(dt);
    if (next.perfect && !state.perfect) sound(1175);
    else if (next.parry && !state.parry) sound(660);
    else if (next.oath.count>state.oath.count) sound(880);
    else if (next.enemies.some((e,i)=>e.flash && !state.enemies[i].flash)) sound(195);
    state=next;
    if (state.lock>=0) {
      const turn=toYaw(state.fx,state.fy)-yaw;
      yaw+=Math.atan2(Math.sin(turn), Math.cos(turn))*(1-Math.exp(-13*dt));
    }
    airborne=Math.max(0,airborne-dt);
    cast.forEach(({body,pose},i)=>{
      body.visible=i===state.team[state.active].id;
      if (body.visible) pose(dt,state,!!(forward||side),.78*Math.sin(airborne/.59*Math.PI));
    });
    targets.forEach((actor,i)=>{
      const foe=state.enemies[i];
      actor.visible=!!foe.hp && Math.hypot(foe.x-state.x,foe.y-state.y)<38;
      if (!actor.visible) return;
      actor.userData.pose?.(dt,foe);
      place(actor,foe);
      const windup=foe.warning;
      const turn=windup ? toYaw(foe.aimX,foe.aimY) : toYaw(state.x-foe.x,state.y-foe.y);
      actor.rotation.set(foe.flash ? -.14 : windup ? -.27:0,Math.PI-turn,0,'YXZ');
    });
    world(state,time);
    falling(time,state);
    fx(state,time);
    const d=4.7*Math.cos(pitch), height=1.17;
    camera.position.set(state.y-d*Math.sin(yaw),height+4.7*Math.sin(pitch),-state.x+d*Math.cos(yaw));
    camera.lookAt(state.y,height,-state.x);
    camera.translateX(.42);
    camera.updateMatrixWorld();
    ui(state);
    book.render(state);
    renderer.render(scene,camera);
    requestAnimationFrame(frame);
  }
  $('loading').remove();
  $('hud').hidden=false;
  requestAnimationFrame(frame);
}

run().catch(error=>{
  console.error(error);
  $('loading').textContent='เปิดสนามฝึกไม่สำเร็จ · '+error.message;
});
