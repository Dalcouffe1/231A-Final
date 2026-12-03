const assert=require("node:assert/strict");
const {chromium}=require("playwright");
const {mkdir}=require("node:fs/promises");

async function verify(){
  const browser=await chromium.launch({executablePath:process.env.STUDY_BROWSER,headless:true});
  try{
    await mkdir("design-preview/previews",{recursive:true});
    const page=await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];
    page.on("pageerror",error=>errors.push(error.message));
    await page.goto("http://127.0.0.1:18768/#a/overview");
    await page.getByRole("heading",{name:"Your next study session"}).waitFor();
    await page.evaluate(()=>document.fonts.ready);
    for(const id of ["a","b","c"]){
      await page.goto("http://127.0.0.1:18768/#"+id+"/overview");
      await page.locator(".version-"+id).waitFor();
      await page.evaluate(()=>document.fonts.ready);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
      await page.screenshot({path:"design-preview/previews/"+id+".png"});
      await page.setViewportSize({width:390,height:900});
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
      await page.screenshot({path:"design-research/preview-mobile-"+id+".png"});
      await page.setViewportSize({width:1440,height:1000});
    }
    await page.goto("http://127.0.0.1:18768/#a/curriculum");
    await page.getByRole("heading",{name:"Learn the course",exact:true}).waitFor();
    assert.equal(await page.locator(".module-details").count(),4);
    await page.getByRole("link",{name:"Euler discretization and sampling stability Open lesson"}).click();
    await page.getByRole("button",{name:"Worked example"}).click();
    await page.getByRole("heading",{name:"Find the admissible sampling times"}).waitFor();
    await page.goto("http://127.0.0.1:18768/#a/practice");
    await page.getByLabel("Answer and reasoning").fill("Apply both strict eigenvalue bounds.");
    await page.getByRole("button",{name:"Reveal a hint"}).click();
    await page.getByText("Form the Euler matrix A_d = I + TₛA_c.",{exact:true}).waitFor();
    await page.getByRole("button",{name:"Review my attempt"}).click();
    await page.getByText(/The expected interval is 0 < Tₛ < 4/).waitFor();
    await page.goto("http://127.0.0.1:18768/#b/practice/2");
    await page.waitForFunction(()=>document.querySelector(".question-images img")?.naturalWidth>0);
    await page.goto("http://127.0.0.1:18768/#c/overview");
    await page.getByRole("button",{name:/KKT conditions/}).click();
    await page.locator(".context-pane").getByRole("heading",{name:"Optimality conditions and KKT"}).waitFor();
    await page.goto("http://127.0.0.1:18768/#research");
    await page.getByRole("heading",{name:"What 50 learning websites suggest."}).waitFor();
    assert.equal(await page.locator(".research-item").count(),50);
    await page.getByLabel("Search the website comparison").fill("Desmos");
    assert.equal(await page.locator(".research-item").count(),1);
    await page.goto("http://127.0.0.1:18768/#compare");
    await page.getByRole("heading",{name:"Three ways to make this your study space."}).waitFor();
    await page.screenshot({path:"design-research/comparison-gallery.png"});
    assert.deepEqual(errors,[]);
    console.log("Three previews verified at desktop and mobile widths. Curriculum, hints, drafts, map selection and 50-site research work.");
  }finally{await browser.close();}
}

verify().catch(error=>{console.error(error);process.exitCode=1;});
