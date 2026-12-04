// Renders each _vNN.html frame by frame (deterministic: window.setT(t)) into frames/fNNNNN.jpg.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [dir, fps, ...jobs] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  let k = 0;
  for (const job of jobs) {
    const [id, dur] = job.split(':');
    await page.goto('file://' + path.join(dir, `_v${id.padStart(2, '0')}.html`), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const n = Math.round(Number(dur) * Number(fps));
    for (let i = 0; i < n; i++) {
      await page.evaluate(([t, d]) => window.setT(t, d), [i / Number(fps), Number(dur)]);
      await page.screenshot({ path: path.join(dir, 'frames', `f${String(k++).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92 });
    }
    process.stdout.write(`slide ${id}: ${n} frames\n`);
  }
  await browser.close();
})();
