export async function simulation() {
  const [wasm, data] = await Promise.all([
    fetch('game.wasm').then(r => r.arrayBuffer()),
    fetch('heroes.json').then(r => r.json()),
  ]);
  const { instance: { exports: api } } = await WebAssembly.instantiate(wasm);
  api._initialize();
  data.forEach((row, i) => api.hero(i, ...row));
  api.restart();

  const slot = 'NewDawn.Act1';
  let previous, saveError = '';
  try {
    previous = localStorage.getItem(slot);
    if (previous !== null) {
      const words = JSON.parse(previous);
      if (!Array.isArray(words) || words.length!==(words[0]===1?30:72) ||
          !words.every(n=>Number.isInteger(n) && n===(n|0))) throw Error('invalid layout');
      new Int32Array(api.memory.buffer,api.save(),72).set(words);
      if (!api.restore()) throw Error('invalid data');
    }
  } catch {
    saveError = 'อ่านเซฟไม่ได้ · งดบันทึกทับ';
  }

  function step(dt, x, y) {
    const address = api.step(dt, x, y);
    const size = new Float32Array(api.memory.buffer, address, 1)[0];
    const values = new Float32Array(api.memory.buffer, address, size);
    let offset = 1;
    const read = keys => Object.fromEntries(keys.split(' ').map(k => [k, values[offset++]]));
    const state = read('x y fx fy active lock action time duration chain swap dodge perfect hurt resets');
    state.oath = read('petals window cooldown shield fire x y flash last count');
    Object.assign(state, read('pulse parry grief cursed rally shared power nearest'));
    state.sanctuary = read('time x y');
    state.curse = read('x y radius');
    state.rest = read('x y active flash');
    state.missing = Array.from({length:4}, () => values[offset++]);
    state.team = Array.from({length: 3}, () => read('id hp max energy cd shield q charged'));
    state.enemies = Array.from({length: values[offset++]}, () =>
      read('x y hp max guard armor mark burn break flash kind warning aimX aimY reach golden right'));
    Object.assign(state, read('interaction level'));
    state.dark = read('time x y');
    const start = offset;
    state.story = read('version events defeated xp coins ore tickets books buns camp');
    const take = count => Array.from(values.subarray(offset,offset+=count));
    state.story.owners=take(5);
    state.story.ranks=take(5);
    state.story.lessons=take(9);
    Object.assign(state.story,read('draws stamps pity'));
    state.story.history=take(40).slice(0,state.story.draws);
    const snapshot=JSON.stringify(Array.from(values.subarray(start,offset)));
    if (!saveError && previous!==snapshot) {
      try {
        if(localStorage.getItem(slot)!==previous) throw Error('stale');
        localStorage.setItem(slot,snapshot);
        previous=snapshot;
      } catch { saveError='บันทึกไม่ได้ · ตรวจพื้นที่เก็บข้อมูล' }
    }
    state.saveError=saveError;
    if (offset !== size) throw Error('Battle snapshot layout mismatch');
    return state;
  }
  function recruit(count,practice=false) {
    if (saveError && !practice) return {error:saveError};
    const seed=practice?731:Math.floor(1+Math.random()*2147483645);
    const ptr=api.propose(count,seed,Number(practice));
    if(!ptr) return {error:count?'ตั๋วไม่พอ · ไม่หักตั๋ว':'ต้องใช้ตราฝึก 10 ชิ้น'};
    const words=Array.from(new Int32Array(api.memory.buffer,ptr,72));
    const items=words.slice(32+words[29]-count,32+words[29]);
    if(!practice) {
      const snapshot=JSON.stringify(words);
      try {
        if(localStorage.getItem(slot)!==previous) throw Error('stale');
        localStorage.setItem(slot,snapshot);
      } catch {
        saveError='บันทึกไม่ได้ · ยกเลิกรายการ กรุณาเปิดเกมใหม่';
        return {error:saveError};
      }
      if(!api.commit()) throw Error('Invalid recruitment snapshot');
      previous=snapshot;
    }
    return {items};
  }
  return { step, recruit, button: api.button, restart: api.restart, manage: api.manage };
}
