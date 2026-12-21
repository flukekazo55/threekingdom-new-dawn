import * as T from 'three';

const tau = 2 * Math.PI;
let seed = 7;
const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const geometry = {
  cube: new T.BoxGeometry(), ball: new T.IcosahedronGeometry(.5, 1),
  rock: new T.IcosahedronGeometry(.5), pole: new T.CylinderGeometry(.45, .5, 1, 10),
  cone: new T.ConeGeometry(.5, 1, 8), roof: new T.CylinderGeometry(.17, .7, 1, 4).rotateY(Math.PI/4),
  drum: new T.CylinderGeometry(.5, .5, 1, 72),
};

export function landscape(scene) {
  scene.background = new T.Color(0xffebc3);
  scene.fog = new T.FogExp2(0xffebce, .029);
  scene.add(new T.HemisphereLight(0xfff9ef, 0xfff3e5, 2.12));
  const sun = new T.DirectionalLight(0xfff1de, 1.76);
  sun.position.set(-6, 19, 5);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, {left:-18, right:18, top:18, bottom:-18, near:.5, far:60});
  sun.shadow.normalBias = .025;
  sun.shadow.bias = -.00025;
  scene.add(sun);
  scene.add(sun.target);

  // Batch static scenery by shape, including grass and fallen blossoms.
  const batches = {};
  const shape = (kind, color, x, y, z, w, h, d, tilt=0, yaw=0) => {
    const node = new T.Object3D();
    node.position.set(x, y, z);
    node.scale.set(w, h, d);
    node.rotation.set(0, yaw, tilt, 'YXZ');
    node.updateMatrix();
    (batches[kind] ??= []).push([node.matrix, new T.Color(color)]);
  };
  shape('cube', 0x88b656, 0, -.16, -38, 120, .28, 135);
  shape('drum', 0xb98248, 0, -.04, -1, 11.5, .1, 11.5);
  shape('drum', 0xffde92, 0, -.037, -1, 11.15, .1, 11.15);
  shape('drum', 0xe6bd7f, 0, -.035, -1, 10.95, .1, 10.95);
  for (let i=0; i<64; i++) {
    const a = i * tau / 64, r = 5.32;
    shape('cube', 0xffdfa2, Math.sin(a)*r, .018, Math.cos(a)*r-1, .17, .009, .17, 0, a+.785);
  }
  for (let i=0; i<54; ++i) {
    const a = i*tau/54, x = Math.sin(a), z = Math.cos(a), r = 32 + rand()*22;
    if (z<0 && Math.abs(x)<.76) continue;
    shape('rock', i%2 ? 0x63968d : 0x528980, x*r, 0, z*r, 13+rand()*14, 17+rand()*36, 19, rand()*.5);
    shape('ball', 0x668959, x*26, 0, z*26, 14, 2+rand()*5, 12);
  }
  for (let i=0; i<40; ++i) {
    const a = tau * i/40;
    const x = Math.sin(a), z = Math.cos(a);
    if (Math.abs(x) > .23) {
      shape('pole', 0x884732, x*12, .58, z*12, .21, 1.18, .21);
      shape('cone', 0xeaba66, x*12, 1.25, z*12, .31, .26, .31);
      for (const h of [.35,.85])
        shape('cube', 0xae6037, x*12, h, z*12, 2.1, .13, .13, 0, a);
    }
    if (i%2 === 0 && Math.abs(x)>.12) tree(14*x, 14*z, .85 + .55*rand());
    if (i%3 === 1 && (z>0 || Math.abs(x)>.75)) tree(20*x, 20*z, 1.5);
  }
  function tree(x,z,s) {
    const bark = 0x743b2b;
    shape('pole',bark,x,s*1.5,z,.63*s,3.5*s,.7*s, .18);
    for (const side of [-1,1]) {
      shape('pole',bark,x+side*.67*s,s*2.5,z,.32*s,2.6*s,.37*s,-side*.92);
      for (let i=0; i<11; ++i) {
        const offset = side*rand()*2.6;
        const color = [0xff97ac,0xec7496,0xffbebd,0xffc3ce,0xf989ab][i%5];
        shape('ball',color,x+offset*s,s*(4.1+rand()*1.45-Math.abs(offset)*.38),z+(rand()-.5)*s*3,
          (1.5+rand())*s,1.45*s,2.2*s,rand()*.45);
      }
    }
  }
  tree(-6.6,-4.6,1.23);
  tree(7.1,-1.7,1.04);
  tree(-6.2,4.1,1.07);
  for (const side of [-1,1]) {
    const x = side*2.2;
    shape('pole',0xaf362b,x,2.15,-11,.41,4.3,.41);
    shape('pole',0xe1a340,x,.29,-11,.54,.17,.54);
    shape('cube',0x883732, x,3.72,-11,1.54,.22,.6);
    shape('ball',0xe24628,x,3.15,-10.53,.69,.88,.69);
    shape('pole',0xecab3b,x,2.65,-10.53,.08,.39,.08);
    for (const z of [-6.5,-5.4,-4.3]) {
      shape('pole',0x713a25,side*3.66,1.53,z,.084,3.1,.084);
      shape('cube',0xb52e2d,side*3.66,2.19,z,.64,1.42,.055);
      shape('cube',0xffca59,side*3.66,2.28,z+.04,.29,.29,.025,.785);
      shape('cone',0xe6ae51,side*3.66,3.16,z,.18,.37,.18);
    }
  }
  shape('cube',0x883732,0,3.95,-11,6.4,.35,.53);
  shape('roof',0x294851,0,4.66,-11,8,1.2,3.7);
  shape('cube',0x173543,0,5.27,-11,5.8,.13,.16);
  for (const side of [-1,1]) {
    shape('cube',0x224049,3.66*side,4.24,-11,.94,.18,3.57,.32*side);
    shape('cube',0xdab07a,side*7,2,-19,7,4,5);
    shape('roof',0x375460,side*7,4.7,-19,9,2.3,7);
    for (let i=0;i<7;++i) shape('cube',0x9d4333,side*7+i-3,1.8,-16.45,.22,3.7,.24);
  }
  for (let i=0; i<3800; ++i) {
    const x=rand()*28-14, z=rand()*28-14;
    if (Math.hypot(x,z+1)<5.76) continue;
    const h=.09+rand()*.28;
    shape('cone',i%2 ? 0x629743 : 0xb2ca58,x,h/2-.05,z,.11,h,.1,rand()-.5);
    if (i%8===0) shape('rock', i%3 ? 0xffe399 : 0xff9fb6,x,h*.74,z,.16,.13,.16);
  }
  for (let i=0;i<540;++i) {
    const x=rand()*14-7, z=rand()*14-7;
    if (Math.abs(x)<2 && i%5) continue;
    shape('rock',i%2 ? 0xffbbbe : 0xff9299,x,.026,z,.135,.012,.075,0,rand()*tau);
  }
  for (const [kind, parts] of Object.entries(batches)) {
    const mesh = new T.InstancedMesh(geometry[kind],new T.MeshLambertMaterial(),parts.length);
    parts.forEach(([matrix,color],i) => {mesh.setMatrixAt(i,matrix); mesh.setColorAt(i,color)});
    mesh.castShadow = mesh.receiveShadow = true;
    scene.add(mesh);
  }
  const blossoms = new T.InstancedMesh(geometry.rock, new T.MeshBasicMaterial({color:0xffc4ce}), 115);
  scene.add(blossoms);
  const node = new T.Object3D();
  return (t,b) => {
    sun.position.set(b.y-6,19,-b.x+5);
    sun.target.position.set(b.y,0,-b.x);
    for(let i=0;i<blossoms.count;i++) {
      node.position.set(((i*8.7+t*.48)%19)-9.5,8-((i*.87+t*.55)%8), (i*7.8%17)-10+Math.sin(i+t));
      node.scale.set(.1,.022,.06);
      node.rotation.set(t+i,t*.6,t*1.6+i);
      node.updateMatrix();
      blossoms.setMatrixAt(i,node.matrix);
    }
    blossoms.instanceMatrix.needsUpdate = true;
  };
}

export function trainingTarget(kind) {
  const actor = new T.Group();
  const add = (kind,color,x,y,z,w,h,d,tilt=0) => {
    const part = new T.Mesh(geometry[kind],new T.MeshLambertMaterial({color}));
    part.position.set(x,y,z);
    part.scale.set(w,h,d);
    part.rotation.z=tilt;
    part.castShadow=true;
    actor.add(part);
    return part;
  };
  if (!kind) {
    add('pole',0x754429,0,.09,0,1.05,.18,1.05);
    add('pole',0x9c552a,0,.82,0,.19,1.6,.19);
    add('pole',0x925025,0,1.07,0,.15,1.89,.15,Math.PI/2);
    add('pole',0xe8a34a,0,.96,0,.63,.84,.63);
    add('ball',0xf3c770,0,1.6,0,.65,.6,.65);
    for (const side of [-1,1]) {
      add('pole',0xd4923b,side*.7,1.07,0,.3,.36,.3,Math.PI/2);
      add('cube',0x402d23,side*.1,1.61,.278,.13,.05,.04,side*.3);
    }
    for(const h of [.61,.7,1.25,1.32,1.72]) add('pole',0x983127,0,h,0,.685,.066,.685);
    for(let i=0;i<4;++i) add('drum',i%2 ? 0xC23A2B:0xffe8a6,0,.99,.34+i*.018,
      .58-i*.143,.07,.58-i*.143).rotation.x=Math.PI/2;
    return actor;
  }
  for(const s of [-1,1]) {
    add('ball',0x362724,s*.15,.15,0,.29,.3,.4);
    add('ball',0x723f29,s*.36,.68,.05,.29,.54,.31,s*.27);
    add('ball',0xffba82,s*.42,.56,.2,.23,.24,.23);
    add('ball',0x302420,s*.14,1.21,.385,.063,.099,.05);
    add('cube',0x302420,s*.14,1.28,.384,.17,.052,.05,s*.35);
  }
  add('pole',0x784329,0,.56,0,.67,.7,.6);
  add('pole',0xf9ad20,0,.44,0,.7,.14,.65);
  add('ball',0xffb574,0,1.22,0,.91,.91,.84);
  add('ball',0x38211c,0,1.42,-.08,.97,.71,.94);
  add('ball',0x39211a,0,1.81,-.12,.37,.39,.37);
  add('pole',0xffcf21,0,1.46,0,.99,.23,.97);
  add('cube',0x4d2921,0,1.07,.375,.17,.04,.04);
  if (kind===2) {
    for (const side of [-1,1]) {
      const bow=add('pole',0x683219,.43,.88+side*.37,.49,.07,.87,.075);
      bow.rotation.x=-side*.57;
    }
    add('pole',0xfad6ac,.43,.88,.25,.013,1.46,.014);
    add('pole',0x392919,-.34,1,-.31,.22,1,.2,.22);
    add('cone',0xf9d759,-.45,1.58,-.31,.12,.26,.12,.22);
    return actor;
  }
  if (kind===3) {
    add('cube',0x465465,-.34,.76,.53,1.01,1.28,.23);
    add('cube',0xdda750,-.34,.76,.67,.84,1.13,.07);
    add('cube',0x812d24,-.34,.76,.72,.73,1,.05);
    add('cube',0xffca5e,-.34,.76,.77,.39,.39,.06,Math.PI/4);
    add('cube',0xffedbf,.45,.91,.5,.16,.93,.1,-.2);
    add('pole',0x506475,0,1.63,0,1.05,.2,.99);
    actor.scale.setScalar(1.16);
    return actor;
  }
  add('pole',0x482e21,.45,.68,.57,.068,2.4,.068).rotation.x=1.4;
  add('cone',0xe5ebd8,.45,.91,1.9,.21,.45,.2).rotation.x=1.4;
  return actor;
}
