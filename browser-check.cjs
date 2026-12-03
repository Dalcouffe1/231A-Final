const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const { mkdtemp, mkdir, rm } = require("node:fs/promises");
const { tmpdir } = require("node:os");
const { resolve } = require("node:path");
const { spawn } = require("node:child_process");

async function verify() {
  const data = await mkdtemp(resolve(tmpdir(), "controls-check-"));
  const port = 0;
  let baseURL;
  const server = spawn(process.env.STUDY_PYTHON || "python",
    ["server.py", "--data-dir", data, "--port", String(port), "--import", process.argv[2]]);
  let browser;
  try {
    await new Promise((yes, no) => {
      server.on("error", no);
      server.on("exit", code => no(Error("Test server exited: " + code)));
      server.stderr.on("data", () => {});
      server.stdout.on("data", chunk => {
        const match=String(chunk).match(/workspace: (http:\/\/127\.0\.0\.1:\d+)\//);
        if(match){baseURL=match[1];yes();}
      });
    });
    browser = await chromium.launch({executablePath:process.env.STUDY_BROWSER, headless:true});
    await mkdir("data", {recursive:true});
    const page = await browser.newPage({baseURL, viewport:{width:1440,height:950}});
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.goto("/");
    await page.getByRole("heading", {name:"Final exam preparation"}).waitFor();
    await page.screenshot({path:"data/desktop.png"});
    await page.getByRole("link", {name:"Midterm Mastery", exact:true}).click();
    assert.equal(await page.locator(".row").count(), 10);
    for (const id of [3, 8]) {
      await page.goto("/#q/" + id);
      await page.locator("img.prompt").first().waitFor();
      await page.waitForFunction(() => [...document.querySelectorAll(".prompt")].every(img => img.naturalWidth > 0));
    }
    await page.getByRole("link", {name:"Guided practice"}).click();
    await page.getByRole("button", {name:"Reveal next hint"}).click();
    await page.locator("#hints li").waitFor();
    await page.getByRole("link", {name:"Independent attempt"}).click();
    assert.equal(await page.getByText("Open official solution PDF").count(), 0);
    await page.getByLabel("Your answer").fill("Browser test solution");
    await page.getByRole("button", {name:"Submit and unlock solution"}).click();
    await page.getByRole("link", {name:"Open official solution PDF"}).waitFor();
    assert.equal((await page.request.get("/solution/8")).headers()["content-type"], "application/pdf");
    await page.getByLabel("How did your answer compare?").selectOption("correct");
    await page.getByRole("button", {name:"Save assessment"}).click();
    await page.getByText("Attempt history · 1").waitFor();
    await page.reload();
    await page.getByText("Attempt history · 1").waitFor();
    await page.goto("/#variation");
    await page.getByLabel("Upper endpoint").fill("2");
    await page.getByRole("button", {name:"Check answer"}).click();
    await page.getByText(/Correct\. The open stability interval/).waitFor();
    await page.getByRole("link", {name:"Course Updates"}).click();
    await page.getByLabel("Choose or drop").setInputFiles({
      name:"Test update.txt", mimeType:"text/plain", buffer:Buffer.from("Recursive feasibility browser check.")
    });
    await page.getByText("Test update.txt · 1 new sources").waitFor();
    await page.getByLabel("Topic or source name").fill("feasibility browser check");
    await page.getByRole("button", {name:"Search", exact:true}).click();
    await page.locator("#search-results").getByText("Test update.txt").waitFor();
    await page.getByRole("link", {name:"Curriculum",exact:true}).click();
    await page.getByRole("link", {name:/Euler discretization and sampling stability/}).click();
    await page.locator(".katex").waitFor();
    assert.equal(await page.locator(".katex-error").count(),0);
    await page.getByLabel("Notes and questions").fill("Review both eigenvalues.");
    await page.getByLabel("I have reviewed this lesson").check();
    await page.getByRole("button",{name:"Save lesson review"}).click();
    await page.getByText("Saved your notes and current source review.").waitFor();
    await page.reload();
    await page.getByLabel("Notes and questions").waitFor();
    assert.equal(await page.getByLabel("Notes and questions").inputValue(),"Review both eigenvalues.");
    await page.getByRole("link",{name:"Exam Intelligence",exact:true}).click();
    await page.getByLabel("Announcement text").fill("Questions 2, 4, 7, and 10 will return.");
    await page.getByLabel("Source or announcement title").fill("Browser test announcement");
    await page.getByLabel("Repeat question numbers, if explicitly identified").fill("2,4,7,10");
    await page.getByRole("button",{name:"Save for review"}).click();
    await page.getByRole("button",{name:"Apply study implications"}).click();
    await page.getByText("Confirmed question numbers in your approved announcement: 2, 4, 7, 10.").waitFor();
    await page.getByRole("link",{name:"Study Planner",exact:true}).click();
    await page.getByRole("heading",{name:"Through the final"}).waitFor();
    await page.screenshot({path:"data/planner-desktop.png"});
    await page.getByRole("link",{name:"Practice Exams",exact:true}).click();
    await page.getByLabel("Time limit in minutes").fill("180");
    await page.getByRole("button",{name:"Start timed exam"}).click();
    await page.getByLabel("Your exam answer").fill("An exam answer that survives reload.");
    await page.getByText("Answers saved.",{exact:true}).waitFor();
    await page.reload();
    await page.getByLabel("Your exam answer").waitFor();
    assert.equal(await page.getByLabel("Your exam answer").inputValue(),"An exam answer that survives reload.");
    const answerBeforeLeaving="Last edit before leaving the exam.";
    await page.getByLabel("Your exam answer").fill(answerBeforeLeaving);
    await page.getByRole("link",{name:"Study Planner",exact:true}).click();
    await page.getByRole("heading",{name:"Through the final"}).waitFor();
    await page.getByRole("link",{name:"Practice Exams",exact:true}).click();
    await page.getByRole("link",{name:"Resume active exam"}).click();
    await page.getByLabel("Your exam answer").waitFor();
    assert.equal(await page.getByLabel("Your exam answer").inputValue(),answerBeforeLeaving);
    assert.equal(await page.getByRole("link",{name:"Open official solution PDF"}).count(),0);
    await page.getByRole("button",{name:"Finish and submit exam"}).click();
    await page.getByRole("button",{name:"Confirm submission and lock answers"}).click();
    await page.getByRole("heading",{name:"Exam review"}).waitFor();
    await page.getByRole("link",{name:"Open official solution PDF"}).waitFor();
    await page.getByRole("link",{name:"Cheat Sheet",exact:true}).click();
    await page.getByLabel("Editable page 1",{exact:true}).fill("Euler stability\n$$A_d=I+hA_c$$\nRequire every eigenvalue inside the unit disk.");
    await page.getByLabel("Editable page 2",{exact:true}).fill("KKT\n$$\\lambda_i g_i(x)=0$$");
    await page.getByRole("button",{name:"Save and preview PDF"}).click();
    await page.getByText("All content fits exactly four printable pages.").waitFor();
    assert.equal(await page.locator(".print-page").count(),4);
    await page.pdf({path:"data/cheat-sheet-check.pdf",preferCSSPageSize:true,printBackground:true});
    await page.screenshot({path:"data/sheet-preview.png"});
    const overflowId=await page.evaluate(async()=>{
      const response=await fetch("/api/sheet",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({pages:["$$"+"x+".repeat(21)+"y$$\n"+"Short text\n".repeat(75),"","",""]})});
      return (await response.json()).id;
    });
    await page.goto("/#sheet-print/"+overflowId);
    await page.waitForFunction(()=>document.querySelector("#print-content-0")?.textContent.includes("Short text"));
    await page.getByText("Content exceeds a page. Return to the editor and shorten it or move it to another page.").waitFor();
    assert.equal(await page.getByRole("button",{name:"Print or save PDF"}).isDisabled(),true);
    for(const kind of ["modeling","optimization","lqr","dp","mpc","sets"]) {
      await page.goto("/#lab/"+kind);
      await page.getByText("Computed from the stated model.").waitFor();
      assert.ok(await page.locator("canvas").count()>0);
      const posted=page.waitForResponse(response=>response.url().endsWith("/api/simulate")&&response.request().method()==="POST");
      await page.getByRole("button",{name:"Run simulation"}).click();
      assert.equal((await posted).ok(),true);
    }
    await page.screenshot({path:"data/lab-desktop.png"});
    await page.setViewportSize({width:390,height:850});
    await page.goto("/#lab/mpc");
    await page.getByText("Computed from the stated model.").waitFor();
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),true);
    await page.screenshot({path:"data/lab-mobile.png"});
    await page.setViewportSize({width:1440,height:950});
    await page.goto("/#practice/lqr-gain");
    await page.getByLabel("Your answer",{exact:true}).fill("3/5");
    await page.getByRole("button",{name:"Submit for review"}).click();
    await page.getByRole("heading",{name:"Correct",exact:true}).waitFor();
    await page.getByRole("link",{name:"Try the next variation"}).click();
    await page.getByRole("button",{name:"Submit for review"}).waitFor();
    assert.equal(await page.getByLabel("Your answer",{exact:true}).isDisabled(),false);
    await page.goto("/#lesson/lqr");
    await page.locator(".katex").waitFor();
    await page.screenshot({path:"data/lesson-desktop.png"});
    await page.setViewportSize({width:390,height:850});
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),true);
    await page.screenshot({path:"data/lesson-mobile.png"});
    await page.goto("/#intelligence");
    await page.getByLabel("Announcement text").waitFor();
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),true);
    await page.setViewportSize({width:1440,height:950});
    await page.setViewportSize({width:390,height:850});
    await page.goto("/#q/3");
    await page.getByRole("heading", {name:"3. Euler and ZOH trajectories"}).waitFor();
    await page.waitForFunction(() => document.querySelector(".prompt")?.naturalWidth > 0);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    await page.getByRole("button", {name:"Switch theme"}).click();
    assert.equal(await page.locator("html").getAttribute("data-theme"), "light");
    await page.screenshot({path:"data/mobile.png"});
    assert.deepEqual(errors, []);
    console.log("Browser checks passed at 1440 and 390 pixels.");
  } finally {
    await browser?.close();
    if (server.exitCode === null) {
      server.kill();
      await new Promise(yes => server.once("exit", yes));
    }
    await rm(data, {recursive:true, force:true});
  }
}

verify().catch(error => { console.error(error); process.exitCode = 1; });
