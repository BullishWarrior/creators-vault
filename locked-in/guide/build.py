"""Build the sellable kit: guide.md -> PDF + all-prompts.txt"""
import re, markdown, html, os, subprocess
src = open('guide.md').read(); here = os.path.abspath('.'); P = []
def pr(m):
    P.append((m[1].strip(), m[2].strip())); return f'\n<div class="pr"><div class="pt">Prompt {len(P)}: {m[1].strip().capitalize()}</div><pre>{html.escape(m[2].strip())}</pre></div>\n'
H = re.sub(r'```prompt (.+?)\n(.*?)```', pr, src, flags=re.S)
secs = re.findall(r'^# (\d+)\. (.+)$', src, flags=re.M)
H = re.sub(r'^!\[(.*?)\]\((.*?)\)$', lambda m: f'<figure><img src="file://{here}/{m[2]}"><figcaption>{m[1]}</figcaption></figure>', H, flags=re.M)
body = markdown.markdown(H, extensions=['tables', 'sane_lists', 'md_in_html'])
body = re.sub(r'<h1>(\d+)\. (.+?)</h1>', r'<h1 id="s\1"><span>\1</span>\2</h1>', body)
body = re.sub(r'<code>(#[0-9A-F]{6})</code>', r'<i class="sw" style="background:\1"></i><code>\1</code>', body)
body = re.sub(r'<p>(<strong>[^<]*</strong>)</p>', r'<p class="sub">\1</p>', body)
toc = ''.join(f'<li><a href="#s{n}"><b>{n}</b>{t}</a></li>' for n, t in secs)
css = '''@page{size:6in 9in;margin:.52in .52in .6in;background:#f6efdc;@bottom-center{content:counter(page);font:600 8.5pt Inter;color:#7a6a52}}@page:first{margin:0;background:#17131a;@bottom-center{content:""}}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact}body{margin:0;font:400 9.6pt/1.5 Inter;color:#231a22}
.cover{height:9in;background:#17131a;color:#f7ecc8;position:relative;overflow:hidden;break-after:page}.cover img{position:absolute;left:0;top:0;width:6in;height:5.7in;object-fit:cover;object-position:50% 30%}.cover div{position:absolute;left:.58in;right:.58in;top:5.95in}.cover h2{font:900 31pt/1.04 Inter;margin:0 0 12pt;color:#f7ecc8;letter-spacing:-.02em;text-wrap:balance}.cover p{font-size:11.5pt;line-height:1.45;margin:0;color:#d9cfb4}
.toc{break-after:page}.toc h2{font:900 21pt Inter;margin:0 0 12pt}.toc ol{list-style:none;padding:0;margin:0}.toc a{display:flex;color:#231a22;text-decoration:none;padding:1.5pt 0;border-bottom:.6pt solid #d8cba9;font-size:9.2pt;line-height:1.3}.toc b{width:28pt;color:#8f2f33}
h1{font:900 21pt/1.12 Inter;margin:30pt 0 11pt;letter-spacing:-.015em;text-wrap:balance;break-after:avoid}#s1{margin-top:0}.sub{break-after:avoid}h1 span{display:inline-block;min-width:30pt;color:#8f2f33;padding-right:8pt}
p{margin:0 0 8.5pt;orphans:3;widows:3}ul,ol{margin:0 0 10pt;padding-left:17pt}li{margin:0 0 4pt}a{color:#2c5557}
table{width:100%;border-collapse:collapse;margin:3pt 0 11pt;font-size:8.5pt;line-height:1.38}th{text-align:left;background:#2c5557;color:#f7ecc8;padding:5pt 7pt;font-weight:700}td{padding:4pt 7pt;border-bottom:.6pt solid #d3c5a0;vertical-align:top}tr{break-inside:avoid}thead{display:table-header-group}
.pr{margin:8pt 0 14pt;border:1.4pt solid #130f11;background:#fffaf0;box-decoration-break:clone}.pt{background:#130f11;color:#ffcd3c;font:700 9pt Inter;padding:5pt 9pt;break-after:avoid}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:400 7.9pt/1.45 "DejaVu Sans Mono",monospace;margin:0;padding:9pt}
code{font:600 8.6pt "DejaVu Sans Mono",monospace}.sw{display:inline-block;width:11pt;height:11pt;border:.8pt solid #130f11;vertical-align:-2pt;margin-right:5pt}
figure{margin:8pt 0 13pt;break-inside:avoid}figure img{width:100%;max-height:2.45in;object-fit:cover;display:block;border:1.4pt solid #130f11}figcaption{font-size:8.5pt;color:#5d4f3c;margin-top:4pt}'''
open('guide.html', 'w').write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Ink &amp; Beat: make 3D animated shorts with AI</title><style>{css}</style><section class="cover"><img src="file://{here}/img/cover.jpg"><div><h2>Make 3D animated shorts in the ink style</h2><p>The full method and {len(P)} copy-and-paste prompts, from a blank folder to a finished video. No drawing. No animation experience.</p></div></section><section class="toc"><h2>Contents</h2><ol>{toc}</ol></section><main class="first">{body}</main></html>')
open('all-prompts.txt', 'w').write('ALL PROMPTS\nReplace anything in [square brackets] before you paste. The one exception is the VOICE DIRECTION prompt, where the brackets are acting directions.\n\n' + '\n\n'.join(f'{"=" * 60}\nPROMPT {i + 1}: {t}\n{"=" * 60}\n\n{b}' for i, (t, b) in enumerate(P)) + '\n')
open('p.js', 'w').write("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://" + here + "/guide.html');await p.evaluate(()=>document.fonts.ready);await p.pdf({path:'ink-style-guide.pdf',preferCSSPageSize:true,printBackground:true,outline:true,tagged:true});await b.close()})()")
subprocess.run(['node', 'p.js'], check=True); os.remove('p.js'); os.remove('guide.html'); print(len(P), 'prompts', len(secs), 'sections')
