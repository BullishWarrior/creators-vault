// node render.js              -> out/forgotten-full.mp4 (safe to stop and run again: finished frames are kept)
// node render.js 1 8.5 16.9   -> preview stills at those seconds
// node render.js shots [a b]  -> one still from the middle of every shot, as contact sheets
// The sets must exist first: python sets.py <town|market|cafe|theatre|house> 22, and room.* copied from ../frozen-time/sets
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), http = require('http');

const FPS = 30, WORKERS = 4;
const out = path.join(__dirname, 'out'), frames = path.join(out, 'frames');
fs.mkdirSync(frames, { recursive: true });
require('../frozen-time/node_modules/esbuild').buildSync({ entryPoints: [path.join(__dirname, 'scene.js')], bundle: true, minify: true, outfile: path.join(out, 'bundle.js') });
const server = http.createServer((q, r) => {
  const f = path.join(__dirname, path.normalize(decodeURIComponent(q.url.split('?')[0])));
  if (!f.startsWith(__dirname) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg' }[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});

async function open() {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', (e) => { console.error(e.stack || e.message); process.exit(1); });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
  await page.waitForFunction(() => window.ready, null, { timeout: 120000 });
  return { browser, page };
}
const shoot = async (page, t, file) => { await page.evaluate((t) => window.renderAt(t), t); await page.screenshot({ path: file + '.tmp', type: 'jpeg', quality: 95 }); fs.renameSync(file + '.tmp', file); };
async function each(list, name) { // list of seconds, shared between browsers
  let i = 0; await Promise.all([...Array(Math.min(WORKERS, list.length))].map(async () => {
    let b = await open(), n = 0, fails = 0; const fresh = async () => { await b.browser.close().catch(() => {}); b = await open(); n = 0; };
    while (i < list.length) { const j = i++; for (;;) { try { if (n++ > 500) await fresh(); await shoot(b.page, list[j][0], name(list[j][1])); break; } catch (e) { if (++fails > 5) throw e; console.error('browser lost, starting another:', e.message.split('\n')[0]); await fresh(); } } } // memory creeps up, so browsers are replaced now and then
    await b.browser.close();
  }));
}

(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const args = process.argv.slice(2);
  if (args[0] === 'shots') {
    const { browser, page } = await open(); const all = await page.evaluate(() => window.shots.map((s) => [s.start, s.end])); await browser.close();
    const [a = 0, b = all.length] = args.slice(1).map(Number), u = +(process.env.AT || 0.6), dir = path.join(out, 'shots'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
    const only = process.env.ONLY?.split(',').map(Number); // ONLY=80,95 draws just those shots
    await each(only ? only.map((q, i) => [all[q][0] + (all[q][1] - all[q][0]) * u, i]) : all.slice(a, b).map(([s, e], i) => [s + (e - s) * u, i]), (i) => path.join(dir, `s${String(i).padStart(3, '0')}.jpg`));
    all.slice(a, b).forEach(([s, e], i) => console.log(a + i, s.toFixed(2), (e - s).toFixed(2)));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(dir, 's%03d.jpg'), '-vf', 'scale=800:-1,tile=2x4:padding=4', path.join(dir, 'sheet%d.jpg')]);
  } else if (args.length) {
    await each(args.map((t, i) => [Number(t), i]), (i) => path.join(out, `still${String(i).padStart(2, '0')}.jpg`));
  } else {
    const { DURATION } = await import('./timeline.mjs'), total = Math.round(DURATION * FPS), file = (f) => path.join(frames, `f${String(f).padStart(5, '0')}.jpg`);
    await each([...Array(total).keys()].filter((f) => !fs.existsSync(file(f))).map((f) => [f / FPS, f]), file);
    await (await import('./sound.mjs')).default(path.join(out, 'mix.wav'));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, 'f%05d.jpg'), '-i', path.join(out, 'mix.wav'), '-map', '0:v', '-map', '1:a',
      '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '256k', '-t', String(DURATION), '-movflags', '+faststart', path.join(out, 'forgotten-full.mp4')], { stdio: 'inherit' });
  }
  server.close();
})();
