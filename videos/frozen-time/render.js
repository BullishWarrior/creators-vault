// Usage: node render.js                 -> out/frozen-time-opening.mp4
//        node render.js 1 8.5 16.9      -> preview stills at those seconds
// The sets must exist first: python sets.py home; python sets.py street; python sets.py store
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), http = require('http');

const FPS = 30, DURATION = 27.4, WORKERS = 4, STOP = 16.72;
const out = path.join(__dirname, 'out'), frames = path.join(out, 'frames');
fs.mkdirSync(frames, { recursive: true });
require('esbuild').buildSync({ entryPoints: [path.join(__dirname, 'scene.js')], bundle: true, minify: true, outfile: path.join(out, 'bundle.js') });
const server = http.createServer((q, r) => {
  const f = path.join(__dirname, path.normalize(decodeURIComponent(q.url.split('?')[0])));
  if (!f.startsWith(__dirname) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg' }[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});

async function open() {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', (e) => { console.error(e.message); process.exit(1); });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
  await page.waitForFunction(() => window.ready, null, { timeout: 60000 });
  return { browser, page };
}
const shoot = async (page, t, file) => { await page.evaluate((t) => window.renderAt(t), t); await page.screenshot({ path: file, type: 'jpeg', quality: 96 }); };

(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const stills = process.argv.slice(2).map(Number);
  if (stills.length) {
    const { browser, page } = await open();
    for (const [i, t] of stills.entries()) await shoot(page, t, path.join(out, `still${String(i).padStart(2, '0')}.jpg`));
    await browser.close();
  } else {
    const total = Math.round(DURATION * FPS);
    await Promise.all([...Array(WORKERS).keys()].map(async (w) => {
      const { browser, page } = await open();
      for (let f = w; f < total; f += WORKERS) await shoot(page, f / FPS, path.join(frames, `f${String(f).padStart(5, '0')}.jpg`));
      await browser.close();
    }));
    require('./sound.js')(path.join(out, 'bed.wav'), DURATION, STOP);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, 'f%05d.jpg'), '-i', path.join(__dirname, 'voiceover.mp3'), '-i', path.join(out, 'bed.wav'),
      '-filter_complex', `[1:a]aresample=48000,apad[v];[v][2:a]amix=inputs=2:duration=shortest:normalize=0,atrim=0:${DURATION},afade=t=out:st=${DURATION - 0.3}:d=0.3,loudnorm=I=-15:TP=-1.5,aresample=48000[m]`,
      '-map', '0:v', '-map', '[m]', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-c:a', 'aac', '-b:a', '256k', '-t', String(DURATION), '-movflags', '+faststart', path.join(out, 'frozen-time-opening.mp4')], { stdio: 'inherit' });
  }
  server.close();
})();
