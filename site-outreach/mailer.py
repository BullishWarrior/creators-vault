"""Draft and send outreach email. Nothing is sent unless a lead was approved and --live is given."""
import os
import smtplib
import ssl
import time
import urllib.request
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid

from store import clean_email

REQUIRED = ("sender_name", "business_name", "postal_address", "from_email", "smtp_host", "smtp_user", "demo_base_url")


def demo_url(config, slug):
    return f"{config['demo_base_url'].rstrip('/')}/demo/{slug}/"


def draft(lead):
    """Subject and body the user can edit. {demo_url}, {offer} and {sender} are filled in when sending."""
    subject = f"A website draft for {' '.join(lead['name'].split())}"
    body = (
        f"Hi {lead['name']},\n\n"
        "I looked for your website and couldn't find one, so I made a draft:\n{demo_url}\n\n"
        "It uses the details from your public listing. The services and wording are placeholders, "
        "and I'd swap in your own photos and text.\n\n"
        "If you want it, the price is {offer}. If you don't, tell me and I'll take the draft down.\n\n"
        "{sender}"
    )
    return subject, body


def footer(config):
    return (
        f"\n\n--\n{config['business_name']}\n{config['postal_address']}\n"
        "This is a business offer. Reply \"no\" and I won't email you again."
    )


def fill(text, config, lead):
    for key, value in {
        "{demo_url}": demo_url(config, lead["slug"]),
        "{offer}": config["offer"],
        "{sender}": config["sender_name"],
    }.items():
        text = text.replace(key, value)
    return text


def compose(config, lead, followup=False):
    msg = EmailMessage()
    msg["From"] = formataddr((config["sender_name"], config["from_email"]))
    msg["To"] = lead["email"]
    msg["Subject"] = ("Re: " if followup else "") + lead["subject"]
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=config["from_email"].split("@")[-1])
    msg["List-Unsubscribe"] = f"<mailto:{config['from_email']}?subject=unsubscribe>"
    if followup:
        body = fill("Hi again,\n\nDid you get a chance to look at the draft?\n{demo_url}\n\n"
                    "This is my last email about it. If you're not interested, no reply needed.\n\n{sender}", config, lead)
    else:
        body = fill(lead["body"], config, lead)
    msg.set_content(body + footer(config))
    return msg


def check_config(config):
    missing = [k for k in REQUIRED if not str(config.get(k, "")).strip()]
    if missing:
        raise SystemExit("Fill these in config.json before sending: " + ", ".join(missing))
    if not clean_email(config["from_email"]):
        raise SystemExit("from_email in config.json is not a valid address.")
    if not config["demo_base_url"].startswith("https://"):
        raise SystemExit("demo_base_url must start with https://")
    if not os.environ.get("SMTP_PASSWORD"):
        raise SystemExit("Set the SMTP_PASSWORD environment variable (never put it in config.json).")


def queue(db, config, followup=False, now=None):
    """Leads that may be emailed right now, oldest first, within the daily limit."""
    now = now or time.time()
    used = db.execute(
        "SELECT COUNT(*) FROM (SELECT sent_at t FROM leads UNION ALL SELECT followup_at FROM leads) WHERE t > ?",
        (now - 86400,),
    ).fetchone()[0]
    room = max(0, int(config["daily_limit"]) - used)
    where, args = "status='approved'", []
    if followup:
        where = "status='sent' AND sent_at < ?"
        args = [now - float(config["followup_after_days"]) * 86400]
    rows = db.execute(
        f"SELECT * FROM leads WHERE {where} AND email != '' "
        "AND email NOT IN (SELECT email FROM suppressed) ORDER BY id", args,
    ).fetchall()
    seen, out = set(), []
    for r in rows:
        contacted = not followup and db.execute(
            "SELECT 1 FROM leads WHERE email=? AND sent_at IS NOT NULL", (r["email"],)).fetchone()
        if r["country"] in config["allowed_countries"] and r["email"] not in seen and not contacted:
            seen.add(r["email"])
            out.append(r)
    return out[:room]


def demo_is_live(config, lead):
    try:
        req = urllib.request.Request(demo_url(config, lead["slug"]), headers={"User-Agent": "site-outreach/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200 and b'class="draft-note"' in r.read()
    except OSError:
        return False


def send(db, config, followup=False, log=print, sleep=time.sleep):
    check_config(config)
    rows = queue(db, config, followup)
    if not rows:
        log("Nothing to send.")
        return 0
    sent = 0
    column, done = ("followup_at", "followed_up") if followup else ("sent_at", "sent")
    for r in rows:
        if not demo_is_live(config, r):
            log(f"Skipped {r['name']}: its demo is not online at {demo_url(config, r['slug'])}. Publish out/ first.")
            continue
        msg = compose(config, r, followup)
        if sent:
            sleep(config["seconds_between_emails"])
        # The user may have changed or opted out this lead while we waited. Claim it before
        # sending, so a crash can never cause the same email to go out twice.
        claimed = db.execute(
            f"UPDATE leads SET status='sending', {column}=? WHERE id=? AND status=? "
            "AND email NOT IN (SELECT email FROM suppressed)",
            (time.time(), r["id"], r["status"])).rowcount
        db.commit()
        if not claimed:
            continue
        try:
            with smtplib.SMTP(config["smtp_host"], int(config["smtp_port"]), timeout=60) as smtp:
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(config["smtp_user"], os.environ["SMTP_PASSWORD"])
                smtp.send_message(msg)
        except (smtplib.SMTPException, OSError) as e:
            db.execute("UPDATE leads SET status='failed' WHERE id=? AND status='sending'", (r["id"],))
            db.commit()
            raise SystemExit(f"Stopped after {sent} sent. {r['name']} failed: {e}")
        db.execute("UPDATE leads SET status=? WHERE id=? AND status='sending'", (done, r["id"]))
        db.commit()
        sent += 1
        log(f"Sent to {r['name']} <{r['email']}>")
    return sent
