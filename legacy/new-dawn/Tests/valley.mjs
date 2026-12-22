import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';

const server=spawn('python3',['-u','-m','http.server','0','--bind','127.0.0.1','--directory','Saved/Preview']);
let browser;
try {
  const [line]=await once(server.stdout,'data');
  const url='http://127.0.0.1:'+line.toString().match(/port (\d+)/)[1]+'/';
  browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
  const context=await browser.newContext({viewport:{width:1100,height:680}});
  await mkdir('Saved/Checks',{recursive:true});
  const errors=[];
  async function openGame() {
    const page=await context.newPage();
    page.setDefaultTimeout(75000);
    page.on('pageerror',e=>errors.push(e.message));
    page.on('response',r=>{
      if(r.status()===304) return; // A reload may revalidate a cached file.
      if(!r.ok()) errors.push([r.status(),r.url()]);
    });
    page.on('requestfailed',r=>errors.push([r.failure()?.errorText,r.url()]));
    await page.goto(url);
    await page.locator('#hud').waitFor({state:'visible'});
    return page;
  }
  let page=await openGame();
  const press=key=>page.keyboard.press(key);
  const wait=(id,text)=>page.waitForFunction(([id,text])=>document.getElementById(id).innerText.includes(text),[id,text]);
  const shot=name=>page.screenshot({path:'Saved/Checks/'+name+'.png'});
  const saved=()=>page.evaluate(()=>JSON.parse(localStorage.getItem('NewDawn.Act1')));
  async function walk(key,axis,to) {
    await page.keyboard.down(key);
    await page.waitForFunction(([axis,to])=>{
      const p=document.getElementById('you').style;
      const value=axis==='x'?parseFloat(p.left)*.96-11:parseFloat(p.top)*.32-16;
      return value>=to;
    }, [axis,to]);
    await page.keyboard.up(key);
  }
  await press('m');
  await walk('w','x',8.6);
  await press('m');
  await wait('notice','หญิงชรา');
  await shot('elder');
  await press('f');
  await wait('task','สองฝั่งลำน้ำ');
  await press('m');
  await walk('w','x',22.2);
  await walk('d','y',3.6);
  await shot('map');
  await press('m');
  await press('f');
  await wait('notice','ตั๋ว 8 ใบ');
  await press('i');
  await wait('resources','ตั๋ว 8');
  await press('Enter');
  await page.waitForFunction(()=>document.querySelector('#gear .picked span')?.innerText==='เล่าปี่');
  await shot('gear');
  await press('i');
  await press('m');
  await walk('w','x',30);
  await walk('d','y',8.2);
  await press('m');
  await shot('drum');
  await press('f');
  await wait('task','ฝ่าสะพาน');
  const first=await saved();
  assert.equal(first[1],37);
  assert.equal(first[10],0);
  await page.close();
  page=await openGame();
  await wait('task','ฝ่าสะพาน');
  assert.deepEqual(await saved(),first);
  await press('m');
  await wait('progress','✓ ตัดเชือก');
  await shot('reload');
  await press('h');
  await wait('purse','ตั๋ว 12 ใบ');
  await press('p');
  await wait('result','ทดลอง');
  assert.deepEqual(await saved(),first);
  await press('k');
  await wait('purse','ตั๋ว 2 ใบ');
  const ten=await saved();
  assert.equal(ten[29],10);
  await shot('inn');
  await press('k');
  await wait('result','ตั๋วไม่พอ');
  assert.deepEqual(await saved(),ten);
  await page.reload();
  await wait('task','ฝ่าสะพาน');
  assert.deepEqual(await saved(),ten);
  assert.deepEqual(errors,[]);
  console.log('PASS walk from garden, elder, chest, equip, cut rope, close/reopen, saved events and gear, practice, ten pulls, insufficient tickets and reload');
} finally {
  if(browser) await browser.close();
  server.kill();
}
