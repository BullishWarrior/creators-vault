// Capture the Locked In scene as a numbered PNG sequence at 1080x1920, then join it with FFmpeg.
// Usage: node capture.js <start_s> <end_s> <fps> <outdir>
// Needs: npm i playwright three@0.128.0   and ffmpeg on the PATH.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execSync } = require('child_process');
const [start = 0, end = 20, fps = 30, out = 'frames'] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const lib = fs.readFileSync(path.join(__dirname, 'node_modules/three/build/three.min.js'), 'utf8'); // local copy, no CDN needed
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.route('**/three.min.js', r => r.fulfill({ contentType: 'application/javascript', body: lib }));
  await p.goto('file://' + path.join(__dirname, 'index.html') + '#cap');
  await p.waitForFunction('window.__ready === true');
  const n = Math.round((end - start) * fps);
  for (let i = 0; i < n; i++) {
    const d = await p.evaluate(t => window.__frame(t), +start + i / fps);
    fs.writeFileSync(path.join(out, 'f' + String(i).padStart(5, '0') + '.png'), Buffer.from(d.split(',')[1], 'base64'));
  }
  await b.close();
  execSync(`ffmpeg -y -framerate ${fps} -i ${out}/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 18 ${out}.mp4`, { stdio: 'inherit' });
  console.log('wrote ' + out + '.mp4');
})();
