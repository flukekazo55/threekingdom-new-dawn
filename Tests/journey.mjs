// Exercise the actual offline module and save adapter. Only send normal controls,
// with no collision bypasses, state edits, debug commands or additional resources.
import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const directory=new URL('../Saved/Preview/',import.meta.url);
globalThis.fetch=async file=>new Response(await readFile(new URL(file,directory)));
const code=await readFile(new URL('simulation.js',directory),'utf8');
const {simulation}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));

async function play(rescue) {
  const files=new Map();
  globalThis.localStorage={getItem:k=>files.get(k)??null,setItem:(k,v)=>files.set(k,v)};
  let game=await simulation(), state, elapsed=0;
  function step(dt=.05,x=0,y=0) {
    elapsed+=dt;
    state=game.step(dt,x,y);
    assert.equal(state.saveError,'');
    assert.equal(state.resets,0,'party down');
  }
  function key(k) {game.button(k);step()}
  function walk(x,y) {
    if(state.lock!==-1) key(0);
    for(let n=0;n<500;n++) {
      const dx=x-state.x,dy=y-state.y;
      if(Math.hypot(dx,dy)<.23) {step();return}
      step(.05,dx,dy);
    }
    assert.fail('Blocked at '+[state.x,state.y]+' going to '+[x,y]);
  }
  function interact(x,y,flag) {
    walk(x,y);
    key(11);
    if(flag) assert.ok(state.story.events&flag);
  }
  function fight(ids) {
    for(let n=0;n<1600;n++){
      const foes=ids.map(i=>state.enemies[i]).filter(e=>e.hp>0);
      if(!foes.length) {
        while(state.action) step();
        if(state.lock!==-1) key(0);
        return;
      }
      const dist=e=>Math.hypot(state.x-e.x,state.y-e.y);
      const target=foes.sort((a,b)=>dist(a)-dist(b))[0];
      if(state.action) {step();continue}
      if(dist(target)>2.35) {
        step(.05,target.x-state.x,target.y-state.y);
        continue;
      }
      if(state.lock===-1) key(0);
      const m=state.team[state.active];
      if(m.hp<m.max*.67 && state.story.buns) key(12);
      else if(!m.q && m.id===0 && m.hp<m.max*.8) key(8);
      else if(m.energy===100) key(9);
      else if(!m.cd) key(5);
      else key(4);
    }
    assert.fail('Could not clear '+ids);
  }
  step();
  interact(10,0,1);
  interact(23,4,32);
  assert.ok(game.manage(0,0));
  assert.ok(game.manage(1,0));
  step();
  if(rescue) {
    fight([4]); interact(31,-9,2);
  } else interact(31,9,4);
  game=await simulation();
  step();
  assert.equal(!!state.enemies[9].hp,rescue);
  walk(39,0);
  fight([6,7,8,9]);
  assert.ok(state.story.events&8);
  interact(59,0);
  game=await simulation();
  step();
  assert.equal(state.x,59);
  if(rescue) await writeFile(new URL('../Saved/HillTest.json',import.meta.url),files.get('NewDawn.Act1'));
  fight([10]);
  interact(79,0,16);
  assert.equal(state.story.draws,0);
  const earned=state.story.tickets;
  key(11);
  assert.equal(state.story.tickets,earned);
  game=await simulation();
  step();
  assert.equal(state.story.tickets,earned);
  assert.ok(!state.enemies[10].hp);
  walk(39,0);
  if(rescue) interact(31,9,4);
  else {fight([4]);interact(31,-9,2)}
  interact(15,-3);
  assert.equal(state.story.events,63);
  assert.equal(state.story.tickets,40);
  assert.equal(state.story.draws,0);
  const full=state.story;
  const temp=game.recruit(10,true);
  assert.deepEqual(game.recruit(10,true),temp);
  step();
  assert.deepEqual(state.story,full);
  for(let i=0;i<4;i++) assert.equal(game.recruit(10).items.length,10);
  step();
  assert.ok(state.story.history.slice(0,30).some(id=>id>=10));
  assert.ok(game.recruit(1).error);
  const end=state.story;
  game=await simulation();
  step();
  assert.deepEqual(state.story,end);
  console.log('PASS '+(rescue?'granary':'drum')+' first, walking, bridge, boss, chapter, post-game, inn and reload ('+elapsed.toFixed(1)+' simulated seconds)');
}
await play(true);
await play(false);
