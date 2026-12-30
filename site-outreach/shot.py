"""Screenshot a template: python3 shot.py <niche or custom slug> <output folder> [--stress]
Needs Node with Playwright. --stress uses a long name and no phone, hours or street."""
import subprocess
import sys
from pathlib import Path

import sites
from store import connect

JS = """
const {chromium}=require('playwright');(async()=>{const [src,out]=process.argv.slice(1);
const b=await chromium.launch();for(const w of [1280,768,390]){const p=await b.newPage({viewport:{width:w,height:850}});
await p.goto('file://'+src,{waitUntil:'load'});await p.waitForTimeout(400);
const d=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
await p.screenshot({path:`${out}-${w}.png`,fullPage:true});console.log(`${out}-${w}.png`,d>0?`SIDEWAYS SCROLL ${d}px`:'ok')}await b.close()})()
"""


def main():
    args = [a for a in sys.argv[1:] if a != "--stress"]
    stress = "--stress" in sys.argv
    if len(args) != 2:
        raise SystemExit(__doc__)
    target, out = args[0], Path(args[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if target in sites.SHOWCASE:
        lead = sites.showcase_lead(target)
    else:
        row = connect().execute("SELECT * FROM leads WHERE slug=?", (target,)).fetchone()
        if not row:
            raise SystemExit(f"No template or built lead called {target}.")
        lead = dict(row)
    if stress:
        lead.update(name="Montgomery & Featherstonehaugh Brothers Company", phone="", hours="", street="")
    name = target + ("-stress" if stress else "")
    html = out / f"{name}.html"
    html.write_text(sites.render(lead, showcase=target in sites.SHOWCASE), encoding="utf-8")
    subprocess.run(["node", "-e", JS, str(html), str(out / name)], check=True)


if __name__ == "__main__":
    main()
