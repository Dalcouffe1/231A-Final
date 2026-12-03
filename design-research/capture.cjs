const {chromium} = require("playwright");
const {mkdir, writeFile, readFile} = require("node:fs/promises");
const path = require("node:path");

async function capture() {
  const sites = JSON.parse(await readFile(process.argv[2], "utf8"));
  const output = path.resolve("design-research/screenshots");
  await mkdir(output, {recursive: true});
  const browser = await chromium.launch({
    executablePath: process.env.STUDY_BROWSER,
    headless: true
  });
  const results = [];
  let next = 0;
  async function worker() {
    const page = await browser.newPage({viewport: {width: 1360, height: 900}});
    while (next < sites.length) {
      const site = sites[next++];
      let status = "loaded";
      try {
        await page.goto(site.url, {waitUntil: "domcontentloaded", timeout: 18000});
      } catch (error) {
        status = error.message.split("\n")[0];
      }
      try {
        await page.evaluate(() => Promise.race([
          document.fonts.ready,
          new Promise(resolve => setTimeout(resolve, 1500))
        ]));
        const title = await page.title();
        const text = (await page.locator("body").innerText({timeout: 3000})).slice(0, 4000);
        const filename = String(site.id).padStart(2,"0") + ".jpg";
        await page.screenshot({path: path.join(output, filename), type: "jpeg", quality: 75, timeout: 6000});
        results.push({id: site.id, name: site.name, url: page.url(), title, status, text, screenshot: filename});
        console.log(site.id + " · " + site.name + " · " + status);
      } catch (error) {
        results.push({id: site.id, name: site.name, url: site.url, status: error.message});
      }
    }
    await page.close();
  }
  try {
    await Promise.all([worker(), worker(), worker()]);
    await writeFile("design-research/visual-review.json", JSON.stringify(results.sort((a,b)=>a.id-b.id), null, 2));
  } finally {
    await browser.close();
  }
}

capture().catch(error => {console.error(error); process.exitCode=1;});
