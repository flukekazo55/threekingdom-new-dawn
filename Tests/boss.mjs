import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { chromium } from 'playwright';
import { readFile, mkdir } from 'node:fs/promises';

const server=spawn('python3',['-u','-m','http.server','0','--bind','127.0.0.1','--directory','Saved/Preview']);
let browser;
try {
  const [line]=await once(server.stdout,'data');
  const url='http://127.0.0.1:'+line.toString().match(/port (\d+)/)[1]+'/';
  browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
  const page=await browser.newPage({viewport:{width:1100,height:680}});
  await mkdir('Saved/Checks',{recursive:true});
  page.setDefaultTimeout(90000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.addInitScript(snapshot=>localStorage.setItem('NewDawn.Act1',snapshot),await readFile('Saved/HillTest.json','utf8'));
  await page.goto(url);
  await page.locator('#hud').waitFor({state:'visible'});
  await page.keyboard.press('m');
  await page.keyboard.down('w');
  await page.waitForFunction(()=>parseFloat(document.getElementById('you').style.left)*.96-11>=72.7);
  await page.keyboard.up('w');
  await page.keyboard.press('m');
  await page.mouse.click(500,350,{button:'middle'});
  await page.locator('#reticle').waitFor({state:'visible'});
  await page.screenshot({path:'Saved/Checks/ritual.png'});
  await page.keyboard.press('q');
  let golden=false;
  for(let i=0;i<70;i++){
    const before=await page.locator('#enemyLife').evaluate(m=>m.value);
    if(!before) break;
    await page.mouse.click(550,340);
    await page.waitForTimeout(500);
    if(!golden && (await page.locator('#enemyName').innerText()).includes('ร่างทอง')){
      golden=true;
      await page.screenshot({path:'Saved/Checks/gold.png'});
      break;
    }
  }
  assert.ok(golden,'Boss must transform after taking damage');
  assert.deepEqual(errors,[]);
  console.log('PASS load hill checkpoint, approach and lock boss, damage into golden phase');
} finally {
  if(browser) await browser.close();
  server.kill();
}
