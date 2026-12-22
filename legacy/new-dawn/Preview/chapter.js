import * as T from 'three';

// X in the simulation is distance along the valley; scene -Z points up the road.
export function valley(scene) {
  const box=new T.BoxGeometry(), ball=new T.IcosahedronGeometry(.5,1);
  const roof=new T.CylinderGeometry(.17,.7,1,4).rotateY(Math.PI/4);
  const staticParts=new Map();
  function shape(g,c,x,y,z,w,h,d,rot=0) {
    const n=new T.Object3D();
    n.position.set(y,z,-x);
    n.scale.set(w,h,d);
    n.rotation.y=rot;
    n.updateMatrix();
    if(!staticParts.has(g)) staticParts.set(g,[]);
    staticParts.get(g).push([n.matrix,new T.Color(c)]);
  }
  function moving(g,color,x,y,z,w,h,d) {
    const n=new T.Mesh(g,new T.MeshLambertMaterial({color}));
    n.position.set(y,z,-x);
    n.scale.set(w,h,d);
    scene.add(n);
    return n;
  }
  const wood=0x83422c, red=0xac3726, gold=0xffc65a, tile=0x305064;
  const house=(x,y)=>{
    shape(box,0xffdb99,x,y,1.42,5.8,2.8,4.2);
    shape(roof,tile,x,y,3.38,7.6,1.6,5.8);
    for(const side of [-1,1]){
      shape(box,wood,x-2.16,y+side*2.7,1.52,.22,3,.24);
      shape(box,red,x-2.18,y+side*.64,1.1,1.24,2.2,.19);
      shape(ball,0xf95520,x-2.55,y+side*1.97,2.28,.54,.77,.54);
    }
    shape(box,wood,x-2.32,y,2.55,2.14,.5,.08);
  };
  for(let i=0;i<38;i++) {
    const x=14+i*2;
    for (const side of [-1,1]) {
      shape(ball,i%2?0x618d72:0x669c86,x,side*(20+Math.sin(i)*2),0,9,11+6*Math.sin(i*.62),10);
      shape(ball,0x477e74,x,side*28,0,16,26+14*Math.sin(i*1.31),13);
      if (i%3!==0 || x>41 && x<56) continue;
      shape(box,wood,x,side*13,1.6,.5,3.3,.5);
      for (let j=0;j<4;j++)
        shape(ball,j%2?0x85ae48:0x659345,x+.7*Math.sin(j*2),side*13+Math.cos(j*2),3.2+j*.43,3,2.1,2.8);
    }
  }
  shape(box,0xe0b575,27,0,.004,4,.02,30);
  shape(box,0xe0b575,29,0,.008,21,.024,3);
  house(35,-9);
  house(36,10);
  house(27,-13);
  for(const y of [-1,1]) {
    for(let i=0;i<5;i++) {
      shape(box,0x739835,24,y*(7+i*.94),.06,.68,.16,5);
      shape(box,0xc4c45c,24,y*(7+i*.94),.2,.28,.24,4.8);
    }
  }
  for(let i=0;i<6;i++) shape(box,0xd9a14b,31+i%2,-12+i%3,.47+Math.floor(i/3)*.89,.92,.89,1.2);
  shape(box,0x469fa9,48.5,0,.015,46,.025,13);
  for(let i=0;i<29;i++) shape(box,i%2?0x995535:0xb8713e,41.5+i*.5,0,.028,5.8,.063,.48);
  for(const side of [-1,1]){
    shape(box,red,48.5,side*2.92,.95,.18,.16,14.5);
    for(let i=0;i<8;i++) {
      shape(box,red,41.5+i*2,side*2.92,.55,.26,1.1,.26);
      shape(ball,gold,41.5+i*2,side*2.92,1.16,.37,.23,.37);
    }
    for(let i=0;i<6;i++) shape(ball,0x78969a,47+i*1.3,side*(5+i%2*2),0,1.6,1.35,1.3);
  }
  shape(box,0xc69b73,66,0,0,4,.05,21);
  for(let i=0;i<16;i++) shape(box,0x929695,61+i*.66,0,.035,3.3,.05,.43);
  shape(box,0x8f8881,76,0,.034,15,.063,13);
  for(const side of [-1,1]) for(let i=0;i<4;i++){
    shape(box,0x61514c,71+i*3,side*6,2,.62,4,.62);
    shape(ball,0xff9f34,71+i*3,side*6,4.3,.72,1.31,.72);
  }
  // Close the far horizon with ridges and a shrine behind the ritual platform.
  for(let i=-6; i<=6; i++){
    const h=10+Math.cos(i*1.57)*3;
    shape(ball,0x4d817a,99+Math.sin(i)*4,i*5,0,15,h*2.6,14);
    shape(ball,0x588c72,88+Math.sin(i)*2,i*4,0,12,h,9);
  }
  for(const side of [-1,1]){
    shape(box,red,84,3.3*side,3,.5,6,.5);
    shape(box,gold,84,3.3*side,4.65,.62,.23,.62);
    shape(ball,0xe65a23,83.55,3.3*side,4,.82,1.1,.82);
    for(let i=0;i<5;i++) shape(box,0x715953,82,side*(3+i),.8,.22,1.6,.22);
    shape(box,0x563c35,82,side*5,1.44,5,.18,.26);
  }
  shape(box,red,84,0,5,9.2,.35,.53);
  shape(roof,tile,84,0,5.94,11,1.54,4);
  shape(box,gold,84,0,6.71,6.3,.13,.16);
  for(let i=0;i<32;++i){
    const a=i*Math.PI/16;
    shape(box,0xdaba87,75+4.3*Math.cos(a),4.3*Math.sin(a),.076,.7,.015,.13,-a);
  }
  const altar=[moving(box,red,80,0,.72,3.6,1.45,1.8), moving(box,gold,80,0,1.53,4,.21,2)];
  const banners=[];
  for (const x of [31,43,54,72,79]) for(const side of [-1,1]) {
    const y=side*(x===31?10:x<60?3.3:4);
    shape(box,wood,x,y,2,.13,4,.13);
    banners.push(moving(box,gold,x,y,2.92,1,1.9,.11));
  }
  const elder=[];
  for (const side of [-1,1]) {
    elder.push(moving(ball,0x724580,10,-.85+.41*side,.85,.31,.66,.29));
    elder.push(moving(ball,0xffc18d,9.93,-.85+.41*side,.56,.21,.23,.22));
    elder.push(moving(ball,0x4f3535,9.98,-.85+.17*side,.12,.26,.25,.4));
    elder.push(moving(box,0xeae5ce,9.61,-.85+.13*side,1.49,.15,.035,.06));
  }
  elder.push(moving(box,0x9d503c,9.59,-.85,1.26,.13,.036,.06));
  elder.push(moving(box,wood,9.92,-1.26,.48,.06,.95,.06));
  elder.push(moving(ball,0x664278,10,-.85,.56,.95,1.1,.8));
  elder.push(moving(ball,0xffc08c,10,-.85,1.38,.88,.93,.86));
  elder.push(moving(ball,0xe3e5e3,10.07,-.85,1.62,.98,.65,.94));
  for(const y of [-.97,-.73]) elder.push(moving(ball,0x402921,9.61,y,1.4,.07,.08,.05));
  const shop=[moving(box,red,15,-4,1,3,1.18,1),moving(box,0xfb9e45,15,-4,2.65,4,.3,2)];
  for(let i=0;i<6;i++) shop.push(moving(ball,0xfff2d9,15,-5+.38*i,1.71,.45,.36,.45));
  const chest=moving(box,0xeaa82e,23,4,.39,1.24,.78,.78);
  const drum=moving(ball,red,31,9,1.55,1.7,1.7,1.2);
  shape(box,wood,31,9,.49,.69,.95,.55);
  const light=moving(new T.OctahedronGeometry(.52),gold,59,0,1.55,1,1,1);
  const smoke=Array.from({length:14},(_,i)=>moving(ball,0x807b78,33,i<7?-9:9,3,1,1,1));
  const pin=moving(new T.OctahedronGeometry(.29),gold,10,-.84,2.4,1,1.5,1);
  for(const [g,parts] of staticParts) {
    const group=new T.InstancedMesh(g,new T.MeshLambertMaterial(),parts.length);
    parts.forEach(([matrix,c],i)=>{group.setMatrixAt(i,matrix);group.setColorAt(i,c)});
    scene.add(group);
  }
  return (b,t)=>{
    const mask=b.story.events;
    pin.visible=!(mask&1);
    pin.position.y=2.35+.13*Math.sin(t*3);
    shop.forEach(o=>o.visible=!!(mask&2));
    chest.visible=!(mask&32);
    drum.visible=!(mask&4);
    altar.forEach(o=>o.visible=!(mask&16));
    banners.forEach(o=>o.visible=!(mask&16));
    light.visible=!!(mask&8);
    light.rotation.y=t;
    smoke.forEach((o,i)=>{
      const h=(i%7+t*1.2)%7;
      o.visible=!(mask&(i<7?2:4));
      o.position.y=3+h;
      o.position.x=(i<7?-9:9)+.62*Math.sin(h+t*.25);
      o.scale.setScalar(.74+h*.16);
    });
  };
}
