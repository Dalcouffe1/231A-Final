const assert = require("node:assert/strict");
const {mkdir} = require("node:fs/promises");
const {chromium} = require("playwright");

async function checkLayout() {
  const browser = await chromium.launch({
    executablePath: process.env.STUDY_BROWSER,
    headless: true
  });
  try {
    const page = await browser.newPage({viewport: {width: 1593, height: 900}});
    await page.goto("http://127.0.0.1:18765/#curriculum");
    await page.getByRole("heading", {name: "Curriculum", exact: true}).waitFor();

    // Extensions can insert ordinary elements directly into the page body.
    await page.evaluate(() => {
      const element = document.createElement("div");
      element.setAttribute("aria-hidden", "true");
      element.dataset.layoutProbe = "extension-host";
      document.body.prepend(element);
    });
    await page.getByRole("link", {name: "Today", exact: true}).click();
    await page.getByRole("link", {name: "Learn", exact: true}).click();
    await page.getByRole("heading", {name: "Curriculum", exact: true}).waitFor();
    await mkdir("data", {recursive: true});

    for (const width of [1593, 1440, 1024, 741, 740, 390]) {
      await page.setViewportSize({width, height: 900});
      const bounds = await page.evaluate(() => {
        const rail = document.querySelector(".rail").getBoundingClientRect();
        const main = document.querySelector("main").getBoundingClientRect();
        const heading = document.querySelector("h1").getBoundingClientRect();
        return {
          rail: {left: rail.left, right: rail.right, bottom: rail.bottom, width: rail.width},
          main: {left: main.left, top: main.top, width: main.width},
          heading: {left: heading.left, right: heading.right},
          scrollWidth: document.documentElement.scrollWidth,
          viewport: innerWidth
        };
      });
      if (width > 740) {
        assert.ok(Math.abs(bounds.rail.left) < 1, "Navigation must remain in the left column.");
        assert.ok(Math.abs(bounds.rail.width - 214) < 1, "Navigation must retain its intended width.");
        assert.ok(bounds.main.left >= bounds.rail.right - 1, "Content must sit beside the navigation.");
      } else {
        assert.ok(bounds.main.top >= bounds.rail.bottom - 1, "Mobile content must follow the navigation.");
      }
      assert.ok(bounds.main.width > 300, "The curriculum must retain a readable width.");
      assert.ok(bounds.heading.left >= bounds.main.left, "The heading must stay within the content column.");
      assert.ok(bounds.scrollWidth <= bounds.viewport, "The page must fit the viewport.");
      if (width === 1593 || width === 390) {
        await page.screenshot({path: "data/layout-" + width + ".png"});
      }
    }
    console.log("Layout checks passed at six viewport widths with an injected body element.");
  } finally {
    await browser.close();
  }
}

checkLayout().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
