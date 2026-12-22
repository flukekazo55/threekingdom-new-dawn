import * as T from 'three';

export function effects(scene, initial) {
  function mesh(geometry, color, opacity=.84) {
    const part=new T.Mesh(geometry,new T.MeshBasicMaterial({
      color,transparent:true,opacity,side:T.DoubleSide,depthWrite:false,
    }));
    scene.add(part);
    return part;
  }
  function ring(inner,outer,color,arc=Math.PI*2,opacity=.84) {
    const part=mesh(new T.RingGeometry(inner,outer,72,1,Math.PI/2-arc/2,arc),color,opacity);
    part.rotation.order='YXZ';
    part.rotation.x=-Math.PI/2;
    return part;
  }
  function at(obj,point,h) { obj.position.set(point.y,h,-point.x); }
  function field(r,color,fill) {
    const edge=ring(r-.07,r,color), disc=ring(0,r-.07,fill,Math.PI*2,.19);
    return (point,h,active=true)=>{
      edge.visible=disc.visible=active;
      at(edge,point,h);
      at(disc,point,h);
    };
  }
  const lantern=mesh(new T.OctahedronGeometry(.33),0xffce68);
  const stem=mesh(new T.CylinderGeometry(.08,.12,1.2),0x754432,1);
  at(stem,initial.rest,.6);
  field(1.6,0xffd983,0xfaba43)(initial.rest,.045);
  field(initial.curse.radius,0xb58de6,0x542189)(initial.curse,.052);
  const light=field(initial.curse.radius,0xafffe6,0x46f8cd);
  const curse=field(initial.curse.radius,0xbb83ff,0x5a21af);
  const warnings=initial.enemies.map(e=>{
    if(e.kind!==2) return ring(.06,e.reach,0xf43c24,e.kind===1?1.72:2.84);
    const lane=mesh(new T.PlaneGeometry(.96,e.reach).translate(0,e.reach/2,0),0xf14223);
    lane.rotation.order='YXZ';
    lane.rotation.x=-Math.PI/2;
    return lane;
  });
  const blast=ring(.88,1,0x85fff1,2.3), quake=ring(.89,1,0xff8a34);
  const fire=ring(2.84,3,0xff7624), ward=ring(.67,.71,0x91fbff);
  const guard=mesh(new T.SphereGeometry(.84,24,18),0x57e3ff,.26);
  const crescent=ring(.92,1,0x9effed,4.3);
  const crossed=[-1,1].map(sign=>{
    const line=mesh(new T.BoxGeometry(.09,2.7,.09),0xfff2a4);
    line.rotation.order='YXZ';
    line.rotation.z=sign*Math.PI/4;
    return line;
  });
  const dance=Array.from({length:32},()=>mesh(new T.ConeGeometry(.16,1,6),0xffaf30));
  return (b,t)=>{
    const member=b.team[b.active], id=member.id;
    const yaw=-Math.atan2(b.fy,b.fx);
    const colors=[0xfff4a2,0x62ffd0,0xff7334];
    at(lantern,b.rest,1.49+.07*Math.sin(3*t));
    lantern.material.color.set(b.rest.active?0x85ffcd:0xffce68);
    lantern.rotation.y=t;
    curse(b.dark,.06,b.dark.time>0);
    light(b.sanctuary,.071,b.sanctuary.time>0);
    warnings.forEach((part,i)=>{
      const e=b.enemies[i];
      part.visible=!!e.warning;
      at(part,e,.09);
      part.rotation.y=-Math.atan2(e.aimY,e.aimX);
      part.material.opacity=.53+.17*Math.sin(19*t);
    });
    ward.visible=member.shield+b.shared>0;
    at(ward,b,.21+.1*Math.sin(t*6));
    guard.visible=(id===2 && b.action===4) || (id===1 && b.action===5) || !!b.parry;
    at(guard,b,.78);
    guard.material.color.set(b.parry?0xfff8ac:0x57e3ff);
    const phase=b.duration?b.time/b.duration:0;
    const ult=b.action===6;
    const wave=ult ? ((b.time+.055)%.31)/.31 : phase;
    const thrust=b.action===4 && id===0;
    blast.visible=([1,2,8].includes(b.action) || (ult && id!==2)) && wave>.13 && wave<.94;
    if(blast.visible) {
      at(blast,b,.77+.36*Math.sin(wave*Math.PI));
      blast.material.color.set(colors[id]);
      blast.rotation.y=yaw+(wave-.45)*(b.chain===2?-1.6:1.6);
      blast.scale.setScalar(.7+wave*(ult?6:b.action===1?2.5:4.8));
      blast.material.opacity=1-wave;
    }
    crossed.forEach(line=>{
      line.visible=thrust || (ult && id===0) || (b.action===1 && id===0 && b.chain===3);
      const offset=wave*(b.action===1?2.7:7);
      line.position.set(b.y+b.fy*offset,.96,-b.x-b.fx*offset);
      line.material.opacity=1-wave;
      line.rotation.y=yaw;
    });
    crescent.visible=b.action===7 || (id===1 && b.action===4);
    at(crescent,b,b.action===7?.11:.85);
    crescent.rotation.y=yaw;
    crescent.scale.setScalar(2.7+2*(b.action===7?phase:b.power));
    quake.visible=id===2 && (ult || b.action===5 || (b.action===1 && b.chain===3));
    at(quake,b,.16);
    quake.scale.setScalar(.35+wave*(b.pulse===3?5:3.8));
    quake.material.opacity=1-wave;
    fire.visible=b.oath.fire>0;
    at(fire,b.oath,.065);
    dance.forEach((flame,i)=>{
      flame.visible=fire.visible;
      if(!flame.visible) return;
      flame.position.set(b.oath.y+Math.sin(i*Math.PI/16)*2.95,.18,-b.oath.x+Math.cos(i*Math.PI/16)*2.95);
      flame.scale.y=.58+.31*Math.sin(i*9+12*t);
    });
  };
}
