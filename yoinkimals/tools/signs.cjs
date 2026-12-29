// Renders the poster atlas with a headless browser.
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:2048,height:1024}});await p.goto('file://'+__dirname+'/signs.html');await p.screenshot({path:__dirname+'/../assets/gen/signs.png'});await b.close()})()
