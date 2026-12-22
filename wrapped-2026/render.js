// Screenshots _sNN.html -> out/wrapped_NN.png at 1080x1350.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [dir, n] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (let i = 1; i <= Number(n); i++) {
    const id = String(i).padStart(2, '0');
    await page.goto('file://' + path.join(dir, `_s${id}.html`), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(dir, 'out', `wrapped_${id}.png`) });
  }
  await browser.close();
})();
