import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';

const server = spawn('python3', ['-u', '-m', 'http.server', '0', '--bind', '127.0.0.1', '--directory', 'Saved/Preview']);
let browser;
try {
  const [line] = await once(server.stdout, 'data');
  const port = line.toString().match(/port (\d+)/)[1];
  browser = await chromium.launch({args: ['--enable-unsafe-swiftshader']});
  const page = await browser.newPage({viewport: {width: 1100, height: 680}});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', req => errors.push(req.url()));
  page.on('response', res => { if (!res.ok()) errors.push(res.url()) });
  await page.goto('http://127.0.0.1:'+port+'/');
  const wait = (selector,text) => page.waitForFunction(([s,t])=>document.querySelector(s)?.innerText.includes(t),[selector,text]);
  const shot = name => page.screenshot({path:'Saved/Checks/'+name+'.png'});
  const press = code => page.keyboard.press(code);
  await mkdir('Saved/Checks', {recursive:true});
  await wait('#armor','200 / 200');
  await shot('garden');
  assert.equal(await page.locator('#energy').evaluate(m => m.value), 0);
  await page.mouse.click(550,365,{button:'middle'});
  await page.locator('#reticle').waitFor({state:'visible'});
  await press('e');
  await wait('#armor','190 / 200');
  await press('3');
  await wait('#general','เตียวหุย');
  await press('e');
  await wait('#armor','174 / 200');
  await wait('#effect','เตียวหุย');
  await shot('two-petals');
  await press('2');
  await wait('#general','กวนอู');
  await press('e');
  await wait('#armor','51.5 / 200');
  await wait('#goal','สำเร็จ 1 ครั้ง');
  await page.locator('#reticle').waitFor({state:'visible'});
  await shot('dragon');
  await wait('#effect','กวนอู');
  await press('1');
  await wait('#general','เล่าปี่');
  assert.ok(await page.locator('#energy').evaluate(m=>m.value===15));
  assert.equal(await page.locator('#armor').innerText(), 'เกราะ 51.5 / 200');
  for (const [order, reward] of [[[3,2,1], 'โล่ทีม'], [[1,2,3], 'วงไฟ']]) {
    await press('t');
    await wait('#armor','200 / 200');
    await page.mouse.click(550,365,{button:'middle'});
    await page.locator('#reticle').waitFor({state:'visible'});
    for (const slot of order) {
      await press(String(slot));
      await page.locator('.member:nth-child('+slot+').active').waitFor();
      await press('e');
      if (slot!==order[2]) {
        await wait('.member.active em', 'โดนแล้ว');
        await wait('#effect', 'ปิดด้วย');
      }
    }
    await wait('#goal','สำเร็จ 1 ครั้ง');
    await wait('#effect',reward);
    if (order[2]===1) assert.match(await page.locator('#hp').innerText(), /[+]20/);
    await shot(order[2]===1?'shield':'fire');
  }
  await press('t');
  await wait('#armor','200 / 200');
  await page.mouse.click(550,365);
  await wait('#armor','194 / 200');
  await press('Shift');
  await page.waitForFunction(()=>document.getElementById('roll').innerText!=='หลบ');
  await wait('#roll','หลบ');
  const before=await page.locator('#foe').evaluate(node=>node.style.top);
  await page.keyboard.down('s');
  await page.waitForFunction(y=>document.getElementById('foe').style.top!==y, before);
  await page.keyboard.up('s');
  await shot('movement');
  await press('t');
  await press('Tab');
  await wait('#bonds','สองพยัคฆ์');
  assert.equal(await page.locator('#bonds article').count(),4);
  await shot('bonds');
  await press('Tab');
  await press('r');
  assert.equal(await page.locator('#energy').evaluate(m=>m.value),0);
  await press('q');
  await wait('#fieldStatus','เขตฟื้นฟู');
  await press('2');
  await wait('#general','กวนอู');
  await page.mouse.down({button:'right'});
  await wait('#special','%');
  await wait('#armor','160 / 200');
  await page.mouse.up({button:'right'});
  await wait('#charge','10 / 100');
  await shot('sanctuary');
  assert.deepEqual(errors,[]);
  console.log('PASS offline GLBs, idle, mouse lock, E → 3 E → 2 E, guard 51.5, swap back, shield, fire, reset, slash, dodge, movement input, Tab, Q and charged strike');
} finally {
  if (browser) await browser.close();
  server.kill();
}
