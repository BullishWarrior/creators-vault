import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import t from './timings.json' with {type:'json'};
const browserExecutable='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl=await bundle({entryPoint:'src/index.jsx'});
const composition=await selectComposition({serveUrl,id:'video',browserExecutable, chromiumOptions:{gl:'swangle'}});
let at=0; const shots=[];
for (const s of t){ for (const [k,p] of [[1,0.35],[2,0.68],[3,0.97]]) shots.push([`${s.id}-${k}`, at+Math.floor(s.dur*p*30)]); at+=Math.ceil((s.dur+0.5)*30); }
for (const [n,frame] of shots) await renderStill({serveUrl,composition,frame,output:`out/stills/${n}.jpg`,imageFormat:'jpeg',scale:0.33,browserExecutable,chromiumOptions:{gl:'swangle'}});
console.log(shots.length);
