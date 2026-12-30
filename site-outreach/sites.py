"""Render demo sites. Each template is four files, so copy and design can be worked on separately:

  templates/<niche>/content.json   words
  templates/<niche>/style.css      look
  templates/<niche>/art.svg        hero artwork
  templates/<niche>/font.txt       Google Fonts stylesheet URL

custom/<slug>/ may hold any of the same files to override them for one business.
"""
import hashlib
import json
import re
import urllib.parse
from html import escape
from pathlib import Path

from store import ROOT

TEMPLATES = ROOT / "templates"
CUSTOM = ROOT / "custom"
OUT = ROOT / "out"

SHOWCASE = {
    "barber": ("Halyard Barbers", "214 Mercer St", "Mo-Fr 09:00-19:00; Sa 08:00-16:00"),
    "salon": ("Oleander Hair Studio", "58 Linden Ave", "Tu-Sa 10:00-19:00"),
    "tattoo": ("Night Heron Tattoo", "907 Dock St", "Tu-Su 12:00-20:00"),
    "restaurant": ("Casa Tamarindo", "31 Orchard Rd", "We-Su 17:00-22:00"),
    "auto": ("Ridgeline Auto Repair", "4400 Foundry Rd", "Mo-Fr 07:30-17:30"),
    "trades": ("Bright & Sons Plumbing", "12 Quarry Ln", "Mo-Sa 07:00-18:00"),
}
DAYS = {"Mo": "Mon", "Tu": "Tue", "We": "Wed", "Th": "Thu", "Fr": "Fri", "Sa": "Sat", "Su": "Sun"}


def make_slug(lead):
    base = re.sub(r"[^a-z0-9]+", "-", lead["name"].lower()).strip("-")[:40] or "site"
    return f"{base}-{hashlib.sha256(lead['source_id'].encode()).hexdigest()[:6]}"


def _file(slug, niche, name):
    custom = CUSTOM / slug / name
    return (custom if slug and custom.exists() else TEMPLATES / niche / name).read_text(encoding="utf-8")


def closed_or_times(value):
    return "closed" if value == "off" else re.sub(r"(\d\d):(\d\d)", _clock, value.replace("-", " to "))


def _clock(match):
    hour, minute = int(match[1]) % 24, match[2]
    return f"{hour % 12 or 12}{'' if minute == '00' else ':' + minute} {'am' if hour < 12 else 'pm'}"


def without_calls(text):
    """Drop sentences that ask people to phone, for a business with no number listed."""
    kept = [x for x in re.split(r"(?<=[.?!]) ", text) if not re.search(r"\b(call|phone)\b", x, re.I)]
    return " ".join(kept) or re.sub(r"\bCall to\b", "Stop by to", text)


def format_hours(raw):
    """Lines for simple OSM opening_hours; [] when the syntax is not simple."""
    lines = []
    for part in filter(None, (p.strip() for p in raw.split(";"))):
        m = re.fullmatch(r"((?:Mo|Tu|We|Th|Fr|Sa|Su)(?:[-,](?:Mo|Tu|We|Th|Fr|Sa|Su))*) (\d\d:\d\d-\d\d:\d\d|off)", part)
        if not m:
            return []
        days = re.sub("|".join(DAYS), lambda d: DAYS[d[0]], m[1]).replace(",", ", ").replace("-", " to ")
        lines.append(f"{days}: {closed_or_times(m[2])}")
    return lines


def render(lead, showcase=False):
    niche, slug = lead["niche"], lead.get("slug") or ""
    c = json.loads(_file(slug, niche, "content.json"))
    name, city = lead["name"], lead.get("city") or ""

    tel = re.sub(r"[^\d+]", "", lead.get("phone") or "")

    def t(value):
        if not tel:
            value = without_calls(value)
        return escape(value.replace("{name}", name).replace("{city}", city or "town"))

    address = ", ".join(x for x in (lead.get("street"), city) if x)
    map_url = "https://www.openstreetmap.org/search?query=" + urllib.parse.quote(address)
    cta = f'<a class="btn" href="tel:{tel}">{t(c["cta"])}</a>' if tel else f'<a class="btn" href="#visit">{t(c["visit_title"])}</a>'
    services = "".join(f'<li><h3>{t(s["name"])}</h3><p>{t(s["text"])}</p></li>' for s in c["services"])
    hours = format_hours(lead.get("hours") or "")
    facts = ""
    if address:
        where = escape(address) if showcase else f'<a href="{escape(map_url)}">{escape(address)}</a>'
        facts += f"<div><dt>Address</dt><dd>{where}</dd></div>"
    if hours:
        facts += "<div><dt>Hours</dt><dd>" + "<br>".join(map(escape, hours)) + "</dd></div>"
    if tel:
        facts += f'<div><dt>Phone</dt><dd><a href="tel:{tel}">{escape(lead["phone"])}</a></dd></div>'
    note = (
        "Sample site for a made-up business."
        if showcase
        else f"Unofficial draft made to show {escape(name)} what a website could look like. "
        "Services and wording are placeholders."
    )
    fonts = _file(slug, niche, "font.txt").strip()
    font_tag = f'<link rel="stylesheet" href="{escape(fonts)}">' if fonts.startswith("https://fonts.googleapis.com/") else ""
    size = "long" if len(name) > 22 else "short"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{escape(name)}{" | " + escape(city) if city else ""}</title>
<meta name="description" content="{t(c["lede"])}">
{font_tag}
<style>
*,*::before,*::after{{box-sizing:border-box}}body{{margin:0}}ul{{list-style:none;margin:0;padding:0}}
dl,dd{{margin:0}}svg{{display:block;max-width:100%}}html{{scroll-behavior:smooth}}
.draft-note{{font:14px/1.4 system-ui,sans-serif;background:#fff6c9;color:#2b2600;padding:.6rem 1rem;text-align:center}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important;scroll-behavior:auto!important}}}}
{_file(slug, niche, "style.css")}
</style></head>
<body class="name-{size}">
<div class="draft-note">{note}</div>
<header class="top"><a class="brand" href="#top">{escape(name)}</a>
<nav aria-label="Main"><a href="#services">{t(c["services_title"])}</a><a href="#about">About</a><a href="#visit">Visit</a></nav></header>
<main id="top">
<section class="hero"><div class="hero-text"><h1>{t(c["headline"])}</h1><p class="lede">{t(c["lede"])}</p>
<div class="actions">{cta}<a class="link" href="#services">{t(c["services_title"])}</a></div></div>
<div class="hero-art" aria-hidden="true">{_file(slug, niche, "art.svg")}</div></section>
<section class="services" id="services"><h2>{t(c["services_title"])}</h2><ul>{services}</ul></section>
<section class="about" id="about"><h2>{t(c["about_title"])}</h2><p>{t(c["about"])}</p></section>
<section class="visit" id="visit"><h2>{t(c["visit_title"])}</h2><dl>{facts}</dl>{cta if tel else ""}</section>
</main>
<footer class="foot"><span>{escape(name)}</span><span>{escape(address)}</span></footer>
</body></html>
"""


def write(slug, html):
    folder = OUT / "demo" / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(html, encoding="utf-8")


def showcase_lead(niche):
    name, street, hours = SHOWCASE[niche]
    return {"name": name, "niche": niche, "street": street, "city": "Fairhaven", "hours": hours, "phone": "(555) 010-0142"}


def build_showcase(config):
    """Write one sample per niche plus the portfolio page that links them."""
    from gallery import page

    for niche in SHOWCASE:
        folder = OUT / "samples" / niche
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render(showcase_lead(niche), showcase=True), encoding="utf-8")
    (OUT / "index.html").write_text(page(config), encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /demo/\n")
