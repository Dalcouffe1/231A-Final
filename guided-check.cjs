const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const os=require('node:os');
const path=require('node:path');
const {spawn,execFileSync}=require('node:child_process');
const python=process.env.STUDY_PYTHON;
const base='http://127.0.0.1:18765';
const output='data/guided-review';
async function ready(url){for(let n=0;n<50;n++){try{if((await fetch(url)).ok)return;}catch{}await new Promise(r=>setTimeout(r,150));}throw Error('Study server did not start');}
async function verify(){
  const folder=await fs.mkdtemp(path.join(os.tmpdir(),'controls-guided-'));
  execFileSync(python,['-c',"from study import Library; from pathlib import Path; import sys; l=Library(Path(sys.argv[1])/'course.sqlite'); l.import_file('Euler notes.txt',b'Euler discretization and sampling stability')",folder]);
  const fixture=spawn(python,['server.py','--port','18769','--data-dir',folder],{windowsHide:true,stdio:'ignore'});
  const browser=await chromium.launch({executablePath:process.env.STUDY_BROWSER,headless:true});
  try{
    await ready('http://127.0.0.1:18769/api/state');
    await fs.mkdir(output,{recursive:true});
    const page=await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];page.on('pageerror',e=>errors.push(e.stack || e.message));
    await page.goto(base+'/#home');
    await page.getByRole('heading',{name:'Your next study session'}).waitFor();
    await page.evaluate(()=>document.fonts.ready);
    await page.screenshot({path:output+'/today-desktop.png',fullPage:true});
    const headings={curriculum:'Curriculum',midterm:'Midterm Mastery',practice:'Practice Bank',planner:'Study Planner',intelligence:'Exam Intelligence',exams:'Practice Exams',sheet:'Four-page Cheat Sheet',lab:'Control Lab',videos:'Video Library',sources:'Course Updates',journey:'Your study journey'};
    for(const [route,title] of Object.entries(headings)){
      await page.goto(base+'/#'+route);
      await page.getByRole('heading',{name:title,exact:true}).waitFor();
      assert.ok(await page.locator('.workspace-bar').isVisible());
      assert.ok(await page.locator('.rail nav a[aria-current="page"]').count() || route==='journey');
    }
    for(const route of ['home','curriculum','lesson/euler','q/1','journey','practice','lab']){
      await page.goto(base+'/#'+route);
      await page.locator('#main h1').waitFor();
      await page.evaluate(()=>{const e=document.createElement('div');e.hidden=true;document.body.prepend(e)});
      for(const width of [1440,1024,741,740,390,320]){
        await page.setViewportSize({width,height:1000});
        const bounds=await page.evaluate(()=>({w:innerWidth,scroll:document.documentElement.scrollWidth,rail:document.querySelector('.rail').getBoundingClientRect().toJSON(),main:document.querySelector('main').getBoundingClientRect().toJSON()}));
        assert.ok(bounds.scroll<=bounds.w,`${route} overflows at ${width}: ${bounds.scroll}`);
        if(width>740)assert.ok(bounds.main.x>=bounds.rail.right-1,'Main must remain beside rail');
        else assert.ok(bounds.main.y>=bounds.rail.bottom-1,'Main must follow mobile navigation');
      }
    }
    await page.setViewportSize({width:390,height:900});
    await page.goto(base+'/#home');await page.getByRole('heading',{name:'Your next study session'}).waitFor();
    await page.screenshot({path:output+'/today-mobile.png',fullPage:true});
    await page.setViewportSize({width:1440,height:1000});
    await page.getByRole('button',{name:'Switch theme'}).click();
    await page.screenshot({path:output+'/today-dark.png',fullPage:true});
    await page.getByRole('button',{name:'Switch theme'}).click();
    await page.goto(base+'/#lesson/euler');await page.locator('#lesson-notes').waitFor();
    await page.screenshot({path:output+'/lesson-desktop.png',fullPage:true});
    await page.goto(base+'/#journey');await page.getByRole('heading',{name:'Your study journey'}).waitFor();
    await page.screenshot({path:output+'/journey-desktop.png',fullPage:true});
    // Mutating checks use a separate temporary database, never the user's study records.
    await page.goto('http://127.0.0.1:18769/#lesson/euler');
    await page.getByLabel('Notes and questions').fill('Check each discretized eigenvalue inside the unit circle.');
    await page.getByLabel('I have reviewed this lesson').check();
    await page.getByRole('button',{name:'Save lesson review'}).click();
    await page.locator('#xp-chip').filter({hasText:'25 XP'}).waitFor();
    await page.locator('#reward-toast').filter({hasText:'+25 XP'}).waitFor();
    await page.getByRole('button',{name:'Save lesson review'}).click();
    await page.getByText('Saved your notes and current source review.').waitFor();
    assert.match(await page.locator('#xp-chip').innerText(),/25 XP/);
    await page.goto('http://127.0.0.1:18769/#practice/lqr-gain');
    await page.getByLabel('Your answer',{exact:true}).fill('3/5');
    await page.getByRole('button',{name:'Submit for review'}).click();
    await page.getByRole('heading',{name:'Correct',exact:true}).waitFor();
    await page.locator('#xp-chip').filter({hasText:'45 XP'}).waitFor();
    await page.evaluate(async()=>{
      const post=async(url,data)=>{const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});if(!r.ok)throw Error(await r.text());return r.json()};
      const attempt=await post('/api/attempt',{question:1,mode:'independent',answer:'An independent written derivation'});
      await post('/api/assess',{id:attempt.id,result:'correct'});
    });
    await page.goto('http://127.0.0.1:18769/#home');
    await page.reload();
    await page.getByText('3 / 3 complete',{exact:true}).waitFor();
    await page.locator('#xp-chip').filter({hasText:'115 XP'}).waitFor();
    await page.goto('http://127.0.0.1:18769/#journey');
    await page.getByRole('heading',{name:'Your study journey'}).waitFor();
    assert.equal(await page.locator('.badge.earned').count(),1);
    await page.reload();
    await page.locator('#xp-chip').filter({hasText:'115 XP'}).waitFor();
    const sheet=await page.evaluate(async()=>{
      const response=await fetch('/api/sheet',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pages:['Euler stability','KKT conditions','LQR recursion','MPC feasibility']})});
      if(!response.ok)throw Error(await response.text());return response.json();
    });
    await page.goto(`http://127.0.0.1:18769/#sheet-print/${sheet.id}`);
    await page.getByText('All content fits exactly four printable pages.',{exact:true}).waitFor();
    await page.emulateMedia({media:'print'});
    assert.equal(await page.locator('.print-page').count(),4);
    assert.equal(await page.locator('.workspace-bar').isVisible(),false);
    assert.equal(await page.locator('.rail').isVisible(),false);
    await page.pdf({path:output+'/print-check.pdf',preferCSSPageSize:true,printBackground:true});
    await page.emulateMedia({media:'screen'});
    assert.deepEqual(errors,[]);
    console.log('Guided study verified: all destinations, six widths, both themes, saved rewards, daily quests, duplicate-save cap, reload persistence and four-page print layout.');
  }finally{
    await browser.close();fixture.kill();
    await new Promise(resolve=>fixture.exitCode!==null?resolve():fixture.once('exit',resolve));
    const resolved=path.resolve(folder), temporaryRoot=path.resolve(os.tmpdir());
    if(path.dirname(resolved)!==temporaryRoot || !path.basename(resolved).startsWith('controls-guided-'))throw Error('Unexpected temporary fixture directory');
    await fs.rm(resolved,{recursive:true,force:true});
  }
}
verify().catch(e=>{console.error(e);process.exitCode=1});
