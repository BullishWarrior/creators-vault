"""The portfolio page a business owner sees if they look you up."""
from html import escape

LABELS = {
    "barber": "Barbers", "salon": "Hair and beauty", "tattoo": "Tattoo studios",
    "restaurant": "Restaurants and cafes", "auto": "Garages", "trades": "Plumbers and trades",
}


def page(config):
    from sites import SHOWCASE

    who = escape(config.get("business_name") or "Sample websites")
    email = escape(config.get("from_email") or "")
    contact = f'<a class="cta" href="mailto:{email}">Email me about yours</a>' if email else ""
    items = "".join(
        f'<li><a href="samples/{n}/index.html"><span class="frame"><iframe src="samples/{n}/index.html" '
        f'title="{escape(SHOWCASE[n][0])} sample" tabindex="-1" loading="lazy" scrolling="no"></iframe></span>'
        f"<strong>{escape(label)}</strong><span>See the sample</span></a></li>"
        for n, label in LABELS.items()
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{who}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#e9edf0;color:#16202a;font:17px/1.5 system-ui,sans-serif}}
header{{padding:clamp(2rem,6vw,5rem) clamp(1rem,5vw,4rem) 2rem;max-width:60rem}}
h1{{font-size:clamp(2rem,5vw,3.6rem);line-height:1.05;letter-spacing:-.03em;margin:.4rem 0 1rem;text-wrap:balance}}
p{{max-width:36rem;margin:0 0 1.5rem}}.cta{{display:inline-block;background:#16202a;color:#fff;padding:.8rem 1.2rem;text-decoration:none}}
ul{{list-style:none;margin:0;padding:1rem clamp(1rem,5vw,4rem) 4rem;display:grid;gap:2.5rem 1.5rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr))}}
li a{{display:grid;grid-template-columns:1fr auto;gap:.7rem;color:inherit;text-decoration:none}}li a span:last-child{{text-decoration:underline}}
.frame{{grid-column:1/-1;aspect-ratio:4/3;overflow:hidden;background:#fff;border:1px solid #b9c3cb;container-type:inline-size}}
iframe{{border:0;width:1280px;height:960px;transform-origin:0 0;transform:scale(calc(100cqw / 1280px));pointer-events:none}}
a:focus-visible{{outline:3px solid #0b62d6;outline-offset:4px}}</style></head><body>
<header><strong>{who}</strong><h1>Websites for local businesses</h1>
<p>These are samples for made-up businesses. Yours gets your own name, photos, services and hours.</p>{contact}</header>
<main><ul>{items}</ul></main></body></html>"""
