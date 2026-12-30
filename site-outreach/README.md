# Site outreach

Finds local businesses with no website listed, builds each one a demo site, lets you review everything, then emails the ones you approve.

    find  ->  build  ->  review (you)  ->  publish demos  ->  send

Needs Python 3.10 or newer. Nothing to install. Run the commands from this folder.

## Set up once

1. Copy `config.example.json` to `config.json` and fill it in. Use a real postal address (a PO box is fine): US law requires one in every commercial email.
2. Buy a separate domain for outreach and make a mailbox on it. If people mark you as spam, your main address is not affected. Set up SPF, DKIM and DMARC as your email provider describes, or most messages will land in spam.
3. Put your SMTP login in `config.json` and the password in the `SMTP_PASSWORD` environment variable.

## Each time

    python3 outreach.py find --place "Austin, TX" --niche restaurant --limit 20
    python3 outreach.py build
    python3 outreach.py review
    python3 outreach.py send            # shows the emails, sends nothing
    python3 outreach.py send --live     # sends the approved ones

Niches: barber, salon, tattoo, restaurant, auto, trades.

Before `send --live`, upload the `out/` folder to a static host (Netlify, Cloudflare Pages or Vercel) and set `demo_base_url` to its address. A lead whose demo is not online is skipped. `out/index.html` is your portfolio of samples.

On the review page, search for each business first. OpenStreetMap is often out of date, and telling someone with a website that they have none ends the conversation.

When people answer, mark them on the review page. "Said no" blocks that address for good. Check your inbox before `send --followups`, which sends one reminder to anyone still marked as sent.

If a send fails, that lead is marked `failed` and is never retried automatically, because the email may have gone out.

## Most leads have no email

Few small businesses list one. For the rest, look at their Facebook page and paste the address into the review page, or run `python3 outreach.py calls calls.csv` for a phone list with each demo's path. Call by hand; US rules restrict automated calls and texts.

You can also bring your own list: `python3 outreach.py import leads.csv`, with the columns name, niche, email, phone, street, city, country (such as `us`) and hours.

## The live page

`live/index.html` is the hosted Outreach desk. It keeps its own database, separate from `data/leads.db`:

- `python3 outreach.py live-export out/live` writes one file per lead, to load into the page's `leads` collection.
- `python3 outreach.py live-import results.jsonl` copies back who was contacted, replied or said no. **Always do this before `send --live`**, or the mailer could email someone you already contacted or who asked you to stop.

Ask Claude to do either one; it can read and write the page's database. The page never sends anything itself. It opens the message in your own phone or mail app and records what you say you sent.

## Several Sonnet agents on one website

Open this repository in Claude Code and ask, for a lead that is worth extra work:

> Make a custom site for `<slug>`. Run site-copywriter and site-designer in parallel, then site-reviewer.

The slug is the folder name in `out/demo/`. The agents live in `.claude/agents/` and save to `custom/<slug>/`, which overrides the template. Then run `python3 outreach.py build --rebuild`. Save this for businesses that answered or look promising; the templates cost nothing per lead.

## Rules it enforces

- Only leads you approved, only countries in `allowed_countries`, at most `daily_limit` emails in 24 hours.
- One email and one reminder per address. Opt-outs are permanent.
- Every demo says it is an unofficial draft and asks search engines not to list it.

`allowed_countries` starts as US only. Canada, the UK and the EU have stricter rules on emailing without consent, so check them before adding a country.

Business data is from OpenStreetMap contributors, under the ODbL. Leads, demos and your config stay out of git.

Tests: `python3 -m unittest discover tests`. `shot.py` also needs Node with Playwright.
