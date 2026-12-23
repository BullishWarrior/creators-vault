// Usage: node render.js                 -> out/frozen-time-opening.mp4
//        node render.js 1 8.5 16.9      -> preview stills at those seconds
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const FPS = 30, DURATION = 27.4, WORKERS = 4;
const out = path.join(__dirname, 'out');
const frames = path.join(out, 'frames');
fs.mkdirSync(frames, { recursive: true });
require('esbuild').buildSync({ entryPoints: [path.join(__dirname, 'scene.js')], bundle: true, minify: true, outfile: path.join(out, 'bundle.js') });

async function open() {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', (e) => { console.error(e.message); process.exit(1); });
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.waitForFunction(() => window.ready);
  return { browser, page };
}
const shoot = async (page, t, file) => {
  await page.evaluate((t) => window.renderAt(t), t);
  await page.screenshot({ path: file, type: 'jpeg', quality: 93 });
};

(async () => {
  const stills = process.argv.slice(2).map(Number);
  if (stills.length) {
    const { browser, page } = await open();
    for (const [i, t] of stills.entries()) await shoot(page, t, path.join(out, `still${String(i).padStart(2, '0')}.jpg`));
    return browser.close();
  }
  const total = Math.round(DURATION * FPS);
  await Promise.all([...Array(WORKERS).keys()].map(async (w) => {
    const { browser, page } = await open();
    for (let f = w; f < total; f += WORKERS) await shoot(page, f / FPS, path.join(frames, `f${String(f).padStart(5, '0')}.jpg`));
    await browser.close();
  }));
  // voiceover plus synthesized clock ticks (13.2s) and a low hit when time stops (16.72s)
  const tick = 'sine=f=2200:d=0.04,afade=t=out:d=0.04,volume=0.5,adelay=13200|13200';
  const hit = 'sine=f=70:d=0.7,afade=t=out:d=0.7,volume=1.6,adelay=16720|16720';
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, 'f%05d.jpg'),
    '-i', path.join(__dirname, 'voiceover.mp3'),
    '-filter_complex', `${tick}[a];${hit}[b];[1:a]apad[v];[v][a][b]amix=inputs=3:duration=first:normalize=0,atrim=0:${DURATION},alimiter=limit=0.95[m]`,
    '-map', '0:v', '-map', '[m]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(DURATION), '-movflags', '+faststart', path.join(out, 'frozen-time-opening.mp4')], { stdio: 'inherit' });
})();
